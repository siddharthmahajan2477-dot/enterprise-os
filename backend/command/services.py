from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.agents.services import list_agents, monitoring_dashboard, run_agent
from backend.database.models import Agent, Finance, Task, User
from backend.finance.services import finance_summary
from backend.reports.services import analytics_dashboard, generate_report, hr_report, task_productivity_report
from backend.roles.services import get_workspace_routing
from backend.security.services import security_overview
from backend.utils.schemas import AgentRunRequest, CommandQueryRequest, CommandWorkflowRun, ReportGenerate


SUGGESTED_PROMPTS = {
    "ceo": ["Show top risks", "Generate weekly summary", "Analyze productivity", "Check finance health", "Forecast next month revenue"],
    "cfo": ["Check finance health", "Forecast next month revenue", "Show expense risks", "Generate finance report"],
    "hr": ["Analyze workforce attendance", "Show leave risks", "Generate HR summary", "Check hiring pipeline"],
    "manager": ["What tasks are overdue?", "Analyze productivity", "Show blocked work", "Generate team summary"],
    "team_lead": ["What tasks are overdue?", "Analyze productivity", "Show blocked work"],
    "employee": ["Show my tasks", "Show my alerts", "Summarize my workspace"],
    "intern": ["Show my tasks", "Show my alerts"],
    "custom": ["Show top risks", "Analyze productivity"],
    "limited": ["Show my alerts"],
}


def command_access(db: Session, user: User) -> dict:
    routing = get_workspace_routing(db, user.user_id)
    dashboard = routing.get("dashboard_type", "limited")
    scopes = {
        "ceo": ["finance", "hr", "tasks", "security", "agents", "reports", "forecast", "recommendations"],
        "cfo": ["finance", "reports", "forecast", "recommendations"],
        "hr": ["hr", "tasks", "reports", "recommendations"],
        "manager": ["tasks", "reports", "recommendations"],
        "team_lead": ["tasks", "recommendations"],
        "employee": ["personal"],
        "intern": ["personal"],
        "custom": ["tasks", "reports"],
        "limited": ["personal"],
    }
    return {"dashboard_type": dashboard, "routing": routing, "scopes": scopes.get(dashboard, scopes["limited"])}


def suggested_prompts(db: Session, user: User) -> list[str]:
    dashboard = command_access(db, user)["dashboard_type"]
    return SUGGESTED_PROMPTS.get(dashboard, SUGGESTED_PROMPTS["limited"])


def _finance_insights(db: Session, company_id: int) -> list[dict[str, Any]]:
    summary = finance_summary(db, company_id)
    insights: list[dict[str, Any]] = []
    if summary["loss"] > 0:
        insights.append({"priority": "critical", "title": "Loss detected", "message": f"Current loss is {summary['loss']:.2f}. Review expenses and costs."})
    elif summary["revenue"] > 0 and (summary["expenses"] + summary["costs"]) / summary["revenue"] > 0.75:
        insights.append({"priority": "warning", "title": "Expense pressure", "message": "Outgoing cash is above 75% of revenue."})
    else:
        insights.append({"priority": "normal", "title": "Finance stable", "message": f"Profit is {summary['profit']:.2f} with cash flow {summary['cash_flow']:.2f}."})
    return insights


def _task_insights(db: Session, company_id: int) -> list[dict[str, Any]]:
    report = task_productivity_report(db, company_id)
    insights: list[dict[str, Any]] = []
    if report["overdue_tasks"]:
        insights.append({"priority": "critical", "title": "Overdue tasks", "message": f"{report['overdue_tasks']} task(s) are overdue."})
    if report["blocked_tasks"]:
        insights.append({"priority": "warning", "title": "Blocked work", "message": f"{report['blocked_tasks']} blocked task(s) need manager attention."})
    if not insights:
        insights.append({"priority": "normal", "title": "Productivity steady", "message": f"Productivity score is {report['productivity_score']}%."})
    return insights


def _hr_insights(db: Session, company_id: int) -> list[dict[str, Any]]:
    report = hr_report(db, company_id)
    insights: list[dict[str, Any]] = []
    if report["attendance"]["rate"] < 80 and report["attendance"]["records"]:
        insights.append({"priority": "warning", "title": "Attendance risk", "message": f"Attendance rate is {report['attendance']['rate']}%."})
    pending_leaves = report["leaves"]["by_status"].get("pending", 0)
    if pending_leaves:
        insights.append({"priority": "normal", "title": "Leave approvals", "message": f"{pending_leaves} leave request(s) are pending."})
    if not insights:
        insights.append({"priority": "normal", "title": "Workforce stable", "message": f"Headcount is {report['headcount']}."})
    return insights


def _security_insights(db: Session, company_id: int) -> list[dict[str, Any]]:
    security = security_overview(db, company_id)
    score = security["monitoring"]["risk_score"]
    if score >= 70:
        priority = "critical"
    elif score >= 35:
        priority = "warning"
    else:
        priority = "normal"
    return [{"priority": priority, "title": "Security risk score", "message": f"Risk score is {score}; active alerts {security['monitoring']['active_alerts']}."}]


def insights(db: Session, company_id: int, user: User) -> dict:
    access = command_access(db, user)
    scoped: list[dict[str, Any]] = []
    if "finance" in access["scopes"]:
        scoped.extend(_finance_insights(db, company_id))
    if "tasks" in access["scopes"]:
        scoped.extend(_task_insights(db, company_id))
    if "hr" in access["scopes"]:
        scoped.extend(_hr_insights(db, company_id))
    if "security" in access["scopes"]:
        scoped.extend(_security_insights(db, company_id))
    if access["scopes"] == ["personal"]:
        personal_tasks = list(db.scalars(select(Task).where(Task.assigned_to == user.user_id).order_by(Task.created_at.desc())))
        pending = len([task for task in personal_tasks if task.status not in {"completed", "approved"}])
        scoped.append({"priority": "normal" if pending == 0 else "warning", "title": "Personal tasks", "message": f"{pending} assigned task(s) are still open."})
    return {"company_id": company_id, "dashboard_type": access["dashboard_type"], "insights": scoped[:12]}


def _forecast_revenue(db: Session, company_id: int) -> dict:
    today = date.today()
    since = (today - timedelta(days=30)).isoformat()
    records = list(db.scalars(select(Finance).where(Finance.company_id == company_id, Finance.type == "revenue")))
    recent = [record for record in records if (record.transaction_date or str(record.created_at)[:10]) >= since]
    total = sum(float(record.amount) for record in recent)
    forecast = round(total * 1.05, 2)
    return {
        "period": "next_month",
        "basis": "last_30_days_rule_based",
        "last_30_day_revenue": round(total, 2),
        "forecast_revenue": forecast,
        "confidence": "medium" if len(recent) >= 3 else "low",
    }


def _recommendations(db: Session, company_id: int, scopes: list[str]) -> list[str]:
    recommendations: list[str] = []
    finance = finance_summary(db, company_id)
    tasks = task_productivity_report(db, company_id)
    if "finance" in scopes and finance["loss"] > 0:
        recommendations.append("Review expenses and pause non-essential spend until profit returns positive.")
    if "finance" in scopes and finance["revenue"] > 0 and finance["expenses"] / finance["revenue"] > 0.6:
        recommendations.append("Reduce discretionary spend and prioritize higher-margin revenue channels.")
    if "tasks" in scopes and tasks["overdue_tasks"]:
        recommendations.append("Escalate overdue tasks and rebalance assignments for the affected team.")
    if "hr" in scopes:
        hr = hr_report(db, company_id)
        if hr["attendance"]["rate"] < 80 and hr["attendance"]["records"]:
            recommendations.append("Review attendance patterns and schedule manager follow-ups.")
    if not recommendations:
        recommendations.append("Maintain current operating rhythm and keep monitoring finance, tasks, and workforce signals.")
    return recommendations


def _chart_payload(db: Session, company_id: int, scopes: list[str]) -> list[dict[str, Any]]:
    analytics = analytics_dashboard(db, company_id)
    charts: list[dict[str, Any]] = []
    if "finance" in scopes or "forecast" in scopes:
        charts.append({"type": "line", "title": "Revenue Trend", "data": analytics["dashboards"]["revenue"]})
        charts.append({"type": "line", "title": "Expense Trend", "data": analytics["dashboards"]["expenses"]})
    if "tasks" in scopes:
        charts.append({"type": "bar", "title": "Productivity Trend", "data": analytics["dashboards"]["productivity"]})
    if "hr" in scopes:
        charts.append({"type": "bar", "title": "Attendance Trend", "data": analytics["dashboards"]["attendance"]})
    return charts


def query_command(db: Session, user: User, payload: CommandQueryRequest) -> dict:
    access = command_access(db, user)
    query = payload.query.lower()
    scopes = access["scopes"]
    agent_result = run_agent(
        db,
        AgentRunRequest(
            company_id=payload.company_id,
            agent_type="assistant",
            trigger_type="manual",
            trigger_event="business_query",
            triggered_by=user.user_id,
            payload={"query": payload.query},
        ),
    )
    summary = finance_summary(db, payload.company_id)
    task_report = task_productivity_report(db, payload.company_id) if "tasks" in scopes or "finance" not in scopes else None

    if "forecast" in query and ("forecast" in scopes or "finance" in scopes):
        answer = f"Next month revenue forecast is {_forecast_revenue(db, payload.company_id)['forecast_revenue']:.2f} using a rule-based 30-day trend."
        focus = "forecast"
    elif ("sales" in query or "revenue" in query or "finance" in query) and "finance" in scopes:
        answer = f"Finance health: revenue {summary['revenue']:.2f}, expenses {summary['expenses']:.2f}, costs {summary['costs']:.2f}, profit {summary['profit']:.2f}, loss {summary['loss']:.2f}."
        focus = "finance"
    elif ("risk" in query or "threat" in query) and ("security" in scopes or "tasks" in scopes or "finance" in scopes):
        risk_items = insights(db, payload.company_id, user)["insights"]
        warnings = "; ".join(item["message"] for item in risk_items if item["priority"] in {"warning", "critical"})
        answer = f"Top risks: {warnings}" if warnings else "No major risks detected."
        focus = "risk"
    elif ("productivity" in query or "task" in query or "overdue" in query) and "tasks" in scopes:
        report = task_report or task_productivity_report(db, payload.company_id)
        answer = f"Productivity score is {report['productivity_score']}%; overdue tasks {report['overdue_tasks']}, blocked tasks {report['blocked_tasks']}."
        focus = "productivity"
    elif ("hr" in query or "workforce" in query or "attendance" in query) and "hr" in scopes:
        report = hr_report(db, payload.company_id)
        answer = f"Workforce snapshot: headcount {report['headcount']}, attendance rate {report['attendance']['rate']}%, candidates {report['hiring']['candidates']}."
        focus = "hr"
    elif scopes == ["personal"]:
        personal_tasks = list(db.scalars(select(Task).where(Task.assigned_to == user.user_id)))
        open_tasks = len([task for task in personal_tasks if task.status not in {"completed", "approved"}])
        answer = f"Your workspace has {open_tasks} open task(s). Access is limited to personal alerts and assigned work."
        focus = "personal"
    else:
        answer = agent_result["result"].get("insight") or "Command center generated a business snapshot."
        focus = "general"

    forecast = _forecast_revenue(db, payload.company_id) if focus == "forecast" or "forecast" in scopes else None
    return {
        "company_id": payload.company_id,
        "assistant": {"answer": answer, "focus": focus, "agent_insight": agent_result["result"].get("insight")},
        "suggested_prompts": suggested_prompts(db, user),
        "insights": insights(db, payload.company_id, user)["insights"],
        "charts": _chart_payload(db, payload.company_id, scopes) if payload.include_charts else [],
        "recommendations": _recommendations(db, payload.company_id, scopes),
        "forecast": forecast,
        "agent_status": monitoring_dashboard(db, payload.company_id),
    }


def run_workflow(db: Session, user: User, payload: CommandWorkflowRun) -> dict:
    access = command_access(db, user)
    workflow = payload.workflow.lower().strip().replace(" ", "_")
    if workflow in {"generate_report", "weekly_summary"}:
        if "reports" not in access["scopes"] and "finance" not in access["scopes"] and "hr" not in access["scopes"]:
            raise PermissionError("Unauthorized access")
        report_type = (payload.payload or {}).get("report_type") or ("company_performance" if access["dashboard_type"] == "ceo" else "finance" if access["dashboard_type"] == "cfo" else "hr" if access["dashboard_type"] == "hr" else "task_productivity")
        result = generate_report(db, ReportGenerate(company_id=payload.company_id, report_type=report_type, generated_by=user.user_id, export_format=(payload.payload or {}).get("export_format", "json")))
        return {"workflow": workflow, "status": "completed", "result": result}
    if workflow in {"run_risk_analysis", "risk_analysis"}:
        if not any(scope in access["scopes"] for scope in ["security", "finance", "tasks"]):
            raise PermissionError("Unauthorized access")
        result = run_agent(db, AgentRunRequest(company_id=payload.company_id, agent_type="risk", trigger_type="manual", trigger_event="operational_risk", triggered_by=user.user_id, payload=payload.payload))
        return {"workflow": workflow, "status": "completed", "result": result}
    if workflow in {"forecast_revenue", "forecast"}:
        if "finance" not in access["scopes"] and "forecast" not in access["scopes"]:
            raise PermissionError("Unauthorized access")
        result = _forecast_revenue(db, payload.company_id)
        return {"workflow": workflow, "status": "completed", "result": result}
    raise ValueError("Unsupported command workflow")


def command_center_home(db: Session, company_id: int, user: User) -> dict:
    access = command_access(db, user)
    return {
        "company_id": company_id,
        "dashboard_type": access["dashboard_type"],
        "scopes": access["scopes"],
        "suggested_prompts": suggested_prompts(db, user),
        "insights": insights(db, company_id, user)["insights"],
        "agent_status": monitoring_dashboard(db, company_id),
        "agents": list_agents(db, company_id),
        "workflow_triggers": ["generate_report", "run_risk_analysis", "forecast_revenue"],
        "decision_support": _recommendations(db, company_id, access["scopes"]),
    }
