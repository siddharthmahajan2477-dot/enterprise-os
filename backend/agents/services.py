from __future__ import annotations

import json
from datetime import date, datetime
from typing import Callable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database.models import Agent, AuditLog, Attendance, Finance, Leave, Notification, Payroll, Report, Role, Task, User
from backend.finance.services import finance_summary
from backend.notifications.services import create_notification
from backend.utils.schemas import AgentRunRequest, AgentStatusUpdate


AGENT_STATUSES = {"active", "idle", "warning", "failed", "error", "complete", "running"}
TRIGGER_TYPES = {"event", "scheduled", "manual"}

DEFAULT_AGENTS = [
    {
        "agent_name": "Classification Agent",
        "agent_type": "classification",
        "description": "Classifies incoming enterprise documents, proofs, and feedback into business categories.",
    },
    {
        "agent_name": "Task Agent",
        "agent_type": "task",
        "description": "Monitors overdue tasks, delayed approvals, and blocked work.",
    },
    {
        "agent_name": "HR Agent",
        "agent_type": "hr",
        "description": "Monitors attendance, leave flow, hiring queues, and workforce risks.",
    },
    {
        "agent_name": "Finance Agent",
        "agent_type": "finance",
        "description": "Monitors revenue, expenses, overspending, payroll, and profit decline.",
    },
    {
        "agent_name": "Risk Agent",
        "agent_type": "risk",
        "description": "Validates business, compliance, finance, productivity, and performance risks.",
    },
    {
        "agent_name": "Security Agent",
        "agent_type": "security",
        "description": "Monitors suspicious access, permission misuse, and security audit events.",
    },
    {
        "agent_name": "Reporting Agent",
        "agent_type": "report",
        "description": "Automates finance, employee, and productivity report generation.",
    },
    {
        "agent_name": "Notification Agent",
        "agent_type": "notification",
        "description": "Routes alerts to the correct role-based recipients.",
    },
    {
        "agent_name": "Assistant Agent",
        "agent_type": "assistant",
        "description": "Answers business questions, explains reports, and summarizes insights.",
    },
]

EVENT_AGENT_MAP = {
    "task_overdue": "task",
    "task_bottleneck": "task",
    "expense_spike": "finance",
    "revenue_drop": "finance",
    "payroll_pending": "finance",
    "leave_surge": "hr",
    "attendance_drop": "hr",
    "attrition_risk": "hr",
    "security_risk": "risk",
    "operational_risk": "risk",
    "report_requested": "report",
    "notification_requested": "notification",
    "business_query": "assistant",
}


def _now() -> str:
    return datetime.utcnow().isoformat(timespec="seconds")


def _today() -> str:
    return date.today().isoformat()


def _normalize_status(status: str) -> str:
    normalized = status.strip().lower()
    aliases = {"active": "running", "running": "running", "error": "failed", "complete": "idle", "completed": "idle"}
    normalized = aliases.get(normalized, normalized)
    if normalized not in AGENT_STATUSES:
        raise ValueError("Invalid agent status")
    return normalized


def _write_audit(db: Session, company_id: int, action: str, metadata: dict, user_id: int | None = None) -> AuditLog:
    audit = AuditLog(company_id=company_id, user_id=user_id, action=action, metadata_json=json.dumps(metadata))
    db.add(audit)
    return audit


def _company_users(db: Session, company_id: int) -> list[User]:
    return list(db.scalars(select(User).where(User.company_id == company_id, User.status == "active")))


def _users_with_roles(db: Session, company_id: int, role_keywords: tuple[str, ...]) -> list[User]:
    rows = db.execute(
        select(User, Role)
        .join(Role, User.role_id == Role.role_id)
        .where(User.company_id == company_id, User.status == "active")
    ).all()
    recipients = []
    for user, role in rows:
        role_name = role.role_name.lower()
        if any(keyword.lower() in role_name for keyword in role_keywords):
            recipients.append(user)
    return recipients


def _route_alert(db: Session, company_id: int, title: str, message: str, domain: str, severity: str = "warning") -> int:
    role_map = {
        "finance": ("cfo", "finance", "owner", "ceo"),
        "task": ("manager", "lead", "owner", "ceo"),
        "hr": ("hr", "owner", "ceo"),
        "risk": ("owner", "ceo", "cfo", "manager"),
        "security": ("owner", "ceo", "admin"),
        "report": ("owner", "ceo", "cfo", "hr"),
        "classification": ("manager", "finance", "hr", "owner", "ceo"),
        "notification": ("owner", "ceo", "manager"),
    }
    recipients = _users_with_roles(db, company_id, role_map.get(domain, ("owner", "ceo")))
    if not recipients:
        recipients = _company_users(db, company_id)[:1]
    notification_type = "critical" if severity == "critical" else domain
    for user in recipients:
        create_notification(db, user.user_id, title, message, notification_type)
    return len(recipients)


def seed_default_agents(db: Session, company_id: int) -> list[Agent]:
    legacy_report_agent = db.scalar(select(Agent).where(Agent.company_id == company_id, Agent.agent_name == "Report Agent"))
    if legacy_report_agent:
        existing_reporting_agent = db.scalar(select(Agent).where(Agent.company_id == company_id, Agent.agent_name == "Reporting Agent"))
        if existing_reporting_agent:
            db.delete(legacy_report_agent)
            db.flush()
        else:
            legacy_report_agent.agent_name = "Reporting Agent"
            legacy_report_agent.agent_type = "report"
    existing = {
        agent.agent_name: agent
        for agent in db.scalars(select(Agent).where(Agent.company_id == company_id))
    }
    agents = []
    for template in DEFAULT_AGENTS:
        agent = existing.get(template["agent_name"])
        if not agent:
            agent = Agent(company_id=company_id, status="idle", health=100, **template)
            db.add(agent)
        else:
            if not agent.agent_type or agent.agent_type == "general":
                agent.agent_type = template["agent_type"]
            agent.description = agent.description or template["description"]
        agents.append(agent)
    db.commit()
    for agent in agents:
        db.refresh(agent)
    return agents


def list_agents(db: Session, company_id: int) -> list[Agent]:
    seed_default_agents(db, company_id)
    return list(db.scalars(select(Agent).where(Agent.company_id == company_id).order_by(Agent.agent_name)))


def get_agent(db: Session, agent_id: int) -> Agent | None:
    return db.get(Agent, agent_id)


def update_agent_status(db: Session, payload: AgentStatusUpdate) -> Agent | None:
    agent = db.get(Agent, payload.agent_id)
    if not agent:
        return None
    agent.status = _normalize_status(payload.status)
    if payload.health is not None:
        agent.health = max(min(payload.health, 100), 0)
    if payload.last_insight is not None:
        agent.last_insight = payload.last_insight
    if payload.last_action is not None:
        agent.last_action = payload.last_action
    agent.last_run = _now()
    agent.last_error = None if agent.status != "failed" else (payload.last_insight or "Agent marked as failed.")
    db.commit()
    db.refresh(agent)
    return agent


def _finalize_agent_run(db: Session, agent: Agent, result: dict, triggered_by: int | None) -> dict:
    alerts = int(result.get("alerts_generated", 0))
    processed = int(result.get("tasks_processed", 0))
    agent.alerts_generated += alerts
    agent.tasks_processed += processed
    agent.last_run = _now()
    agent.status = _normalize_status(result.get("status", "idle"))
    agent.health = max(min(int(result.get("health", agent.health)), 100), 0)
    agent.last_insight = result.get("insight")
    agent.last_action = result.get("action")
    _write_audit(
        db,
        agent.company_id,
        "agent_run",
        {
            "agent_id": agent.agent_id,
            "agent_name": agent.agent_name,
            "status": agent.status,
            "alerts_generated": alerts,
            "tasks_processed": processed,
            "trigger": result.get("trigger"),
        },
        triggered_by,
    )
    db.commit()
    db.refresh(agent)
    return {"agent": agent, "result": result}


def _classification_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    incoming = payload or {}
    text = " ".join(str(value).lower() for value in incoming.values())
    document_type = "general"
    department = "Operations"
    priority = "medium"
    category = "enterprise_data"
    if any(word in text for word in ["invoice", "receipt", "payment", "salary", "payroll"]):
        document_type = "finance_document"
        department = "Finance"
        category = "financial"
        priority = "high" if "salary" in text or "payroll" in text else "medium"
    elif any(word in text for word in ["review", "leave", "attendance", "hiring", "employee"]):
        document_type = "hr_document"
        department = "HR"
        category = "workforce"
    elif any(word in text for word in ["feedback", "customer", "complaint"]):
        document_type = "customer_feedback"
        department = "Operations"
        priority = "high" if "complaint" in text else "medium"
    insight = f"Classified input as {document_type} for {department}."
    return {
        "status": "idle",
        "health": 98,
        "tasks_processed": 1 if incoming else 0,
        "alerts_generated": 0,
        "insight": insight,
        "action": "classification_complete",
        "output": {
            "document_type": document_type,
            "category": category,
            "priority": priority,
            "department": department,
        },
    }


def _task_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    today = _today()
    tasks = list(db.scalars(select(Task).where(Task.company_id == agent.company_id)))
    overdue = [
        task for task in tasks
        if task.deadline and task.deadline < today and task.status not in {"completed", "approved"}
    ]
    delayed_approvals = [task for task in tasks if task.status in {"under_review", "delayed", "rejected"}]
    alerts = 0
    if overdue:
        alerts += _route_alert(
            db,
            agent.company_id,
            "Task risk detected",
            f"{len(overdue)} task(s) are overdue or blocked.",
            "task",
            "critical" if len(overdue) > 3 else "warning",
        )
    status = "warning" if overdue or delayed_approvals else "idle"
    health = 70 if overdue else 94
    return {
        "status": status,
        "health": health,
        "tasks_processed": len(tasks),
        "alerts_generated": alerts,
        "insight": f"{len(overdue)} overdue task(s), {len(delayed_approvals)} delayed approval(s).",
        "action": "alerted_managers" if alerts else "no_action_required",
        "handoff": "Notification Agent" if alerts else None,
    }


def _hr_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    absent_count = db.scalar(
        select(func.count())
        .select_from(Attendance)
        .join(User, Attendance.user_id == User.user_id)
        .where(User.company_id == agent.company_id, Attendance.status == "absent")
    ) or 0
    pending_leaves = db.scalar(
        select(func.count())
        .select_from(Leave)
        .join(User, Leave.user_id == User.user_id)
        .where(User.company_id == agent.company_id, Leave.status == "pending")
    ) or 0
    alerts = 0
    if absent_count or pending_leaves > 5:
        alerts = _route_alert(
            db,
            agent.company_id,
            "Workforce issue detected",
            f"{absent_count} absence record(s) and {pending_leaves} pending leave request(s) need HR review.",
            "hr",
        )
    return {
        "status": "warning" if alerts else "idle",
        "health": 82 if alerts else 96,
        "tasks_processed": int(absent_count + pending_leaves),
        "alerts_generated": alerts,
        "insight": f"{absent_count} absences and {pending_leaves} pending leaves detected.",
        "action": "alerted_hr" if alerts else "workforce_stable",
        "handoff": "Notification Agent" if alerts else None,
    }


def _finance_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    summary = finance_summary(db, agent.company_id)
    pending_expenses = db.scalar(
        select(func.count()).select_from(Finance).where(
            Finance.company_id == agent.company_id,
            Finance.type.in_(["expense", "cost", "salary"]),
            Finance.approval_status == "pending",
        )
    ) or 0
    pending_payroll = db.scalar(
        select(func.count()).select_from(Payroll).where(Payroll.payment_status.in_(["pending", "processing"]))
    ) or 0
    revenue = summary["revenue"]
    outgoing = summary["expenses"] + summary["costs"]
    alerts = 0
    risk_detected = summary["loss"] > 0 or (revenue > 0 and outgoing / revenue > 0.75) or pending_expenses > 3 or pending_payroll > 5
    if risk_detected:
        alerts = _route_alert(
            db,
            agent.company_id,
            "Finance risk detected",
            f"Revenue {revenue:.2f}, outgoing {outgoing:.2f}, pending approvals {pending_expenses}.",
            "finance",
            "critical" if summary["loss"] > 0 else "warning",
        )
    return {
        "status": "warning" if risk_detected else "idle",
        "health": 68 if summary["loss"] > 0 else 84 if risk_detected else 97,
        "tasks_processed": int(pending_expenses + pending_payroll),
        "alerts_generated": alerts,
        "insight": f"Profit {summary['profit']:.2f}, loss {summary['loss']:.2f}, pending finance approvals {pending_expenses}, pending payroll {pending_payroll}.",
        "action": "sent_finance_alert_to_cfo" if alerts else "finance_stable",
        "handoff": "Risk Agent" if risk_detected else None,
    }


def _risk_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    task_risks = db.scalar(select(func.count()).select_from(Task).where(Task.company_id == agent.company_id, Task.status.in_(["overdue", "delayed", "rejected"]))) or 0
    finance = finance_summary(db, agent.company_id)
    unread_critical = db.scalar(
        select(func.count())
        .select_from(Notification)
        .join(User, Notification.user_id == User.user_id)
        .where(User.company_id == agent.company_id, Notification.type == "critical", Notification.status == "unread")
    ) or 0
    risk_score = int(task_risks * 12 + finance["loss"] / 1000 + unread_critical * 10)
    alerts = 0
    if risk_score >= 25:
        alerts = _route_alert(
            db,
            agent.company_id,
            "Enterprise risk requires review",
            f"Risk score {risk_score}; task, finance, or critical alert issues detected.",
            "risk",
            "critical",
        )
    return {
        "status": "warning" if risk_score >= 25 else "idle",
        "health": max(100 - risk_score, 45),
        "tasks_processed": int(task_risks + unread_critical),
        "alerts_generated": alerts,
        "insight": f"Risk score {risk_score}; task risks {task_risks}, critical alerts {unread_critical}.",
        "action": "escalated_enterprise_risk" if alerts else "risk_validated",
        "risk_score": risk_score,
    }


def _security_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    suspicious_logs = db.scalar(
        select(func.count()).select_from(AuditLog).where(
            AuditLog.company_id == agent.company_id,
            AuditLog.action.in_(["failed_login", "permission_denied", "access_abuse", "role_changed"]),
        )
    ) or 0
    alerts = 0
    if suspicious_logs:
        alerts = _route_alert(
            db,
            agent.company_id,
            "Security activity detected",
            f"{suspicious_logs} suspicious access or permission event(s) need review.",
            "security",
            "critical" if suspicious_logs > 3 else "warning",
        )
    return {
        "status": "warning" if suspicious_logs else "idle",
        "health": 72 if suspicious_logs else 98,
        "tasks_processed": int(suspicious_logs),
        "alerts_generated": alerts,
        "insight": f"{suspicious_logs} suspicious audit event(s) found.",
        "action": "security_alert_routed" if alerts else "security_clear",
    }


def _report_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    generated_by = (payload or {}).get("generated_by") or (payload or {}).get("triggered_by")
    if not generated_by:
        owner = _users_with_roles(db, agent.company_id, ("owner", "ceo", "cfo", "hr"))
        generated_by = owner[0].user_id if owner else None
    report_count = 0
    if generated_by:
        for report_type in ("Finance Agent Summary", "Employee Agent Summary", "Productivity Agent Summary"):
            db.add(Report(company_id=agent.company_id, report_type=report_type, generated_by=generated_by, file_path=None))
            report_count += 1
    alerts = _route_alert(
        db,
        agent.company_id,
        "Agent reports generated",
        f"{report_count} automated enterprise report(s) are ready for review.",
        "report",
        "success",
    ) if report_count else 0
    return {
        "status": "idle",
        "health": 96 if report_count else 75,
        "tasks_processed": report_count,
        "alerts_generated": alerts,
        "insight": f"Generated {report_count} automated report(s).",
        "action": "reports_generated" if report_count else "missing_report_owner",
        "handoff": "Notification Agent" if alerts else None,
    }


def _notification_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    unread = db.scalar(
        select(func.count())
        .select_from(Notification)
        .join(User, Notification.user_id == User.user_id)
        .where(User.company_id == agent.company_id, Notification.status == "unread")
    ) or 0
    return {
        "status": "idle",
        "health": 95,
        "tasks_processed": int(unread),
        "alerts_generated": 0,
        "insight": f"{unread} unread notification(s) currently routed.",
        "action": "notification_routes_verified",
    }


def _assistant_agent(db: Session, agent: Agent, payload: dict | None) -> dict:
    query = str((payload or {}).get("query") or (payload or {}).get("question") or "").lower()
    finance = finance_summary(db, agent.company_id)
    task_risks = db.scalar(select(func.count()).select_from(Task).where(Task.company_id == agent.company_id, Task.status.in_(["overdue", "delayed", "rejected"]))) or 0
    absent_count = db.scalar(
        select(func.count())
        .select_from(Attendance)
        .join(User, Attendance.user_id == User.user_id)
        .where(User.company_id == agent.company_id, Attendance.status == "absent")
    ) or 0
    if "sales" in query or "revenue" in query:
        answer = f"Revenue is {finance['revenue']:.2f}; cash flow is {finance['cash_flow']:.2f}. Review revenue sources and recent expense pressure."
    elif "risk" in query:
        answer = f"Top risks: {task_risks} task workflow issue(s), loss {finance['loss']:.2f}, and {absent_count} absence record(s)."
    elif "forecast" in query or "quarter" in query:
        answer = f"Rule-based forecast: current profit is {finance['profit']:.2f}. Maintain costs below revenue growth and watch payroll timing."
    else:
        answer = f"Business snapshot: revenue {finance['revenue']:.2f}, expenses {finance['expenses']:.2f}, costs {finance['costs']:.2f}, task risks {task_risks}."
    return {
        "status": "idle",
        "health": 96,
        "tasks_processed": 1,
        "alerts_generated": 0,
        "insight": answer,
        "action": "assistant_response_generated",
        "output": {"answer": answer, "query": query},
    }


RUNNERS: dict[str, Callable[[Session, Agent, dict | None], dict]] = {
    "classification": _classification_agent,
    "task": _task_agent,
    "hr": _hr_agent,
    "finance": _finance_agent,
    "risk": _risk_agent,
    "security": _security_agent,
    "report": _report_agent,
    "notification": _notification_agent,
    "assistant": _assistant_agent,
}


def _agent_type_for_trigger(request: AgentRunRequest) -> str | None:
    if request.agent_type:
        return request.agent_type
    if request.trigger_event:
        return EVENT_AGENT_MAP.get(request.trigger_event)
    return None


def run_agent(db: Session, request: AgentRunRequest) -> dict:
    seed_default_agents(db, request.company_id)
    query = select(Agent).where(Agent.company_id == request.company_id)
    if request.trigger_type not in TRIGGER_TYPES:
        raise ValueError("Invalid trigger type")
    if request.agent_id:
        query = query.where(Agent.agent_id == request.agent_id)
    elif request.agent_name:
        query = query.where(Agent.agent_name == request.agent_name)
    else:
        selected_type = _agent_type_for_trigger(request)
        if selected_type:
            query = query.where(Agent.agent_type == selected_type)
            if selected_type == "report":
                query = query.order_by(Agent.agent_name.desc())
    agent = db.scalars(query).first()
    if not agent:
        raise ValueError("Agent not found")
    agent.status = "running"
    agent.last_run = _now()
    agent.last_trigger = f"{request.trigger_type}:{request.trigger_event or 'manual'}"
    db.flush()
    runner = RUNNERS.get(agent.agent_type, _notification_agent)
    payload = request.payload or {}
    if request.triggered_by:
        payload["triggered_by"] = request.triggered_by
    payload["trigger_type"] = request.trigger_type
    payload["trigger_event"] = request.trigger_event
    result = runner(db, agent, payload)
    result["trigger"] = agent.last_trigger
    return _finalize_agent_run(db, agent, result, request.triggered_by)


def run_all_agents(db: Session, company_id: int, triggered_by: int | None = None) -> dict:
    agents = seed_default_agents(db, company_id)
    results = []
    for agent in agents:
        result = run_agent(db, AgentRunRequest(company_id=company_id, agent_id=agent.agent_id, triggered_by=triggered_by))
        results.append(result)
    return {
        "company_id": company_id,
        "agents_ran": len(results),
        "alerts_generated": sum(item["result"].get("alerts_generated", 0) for item in results),
        "tasks_processed": sum(item["result"].get("tasks_processed", 0) for item in results),
        "results": results,
    }


def command_center(db: Session, company_id: int) -> dict:
    agents = list_agents(db, company_id)
    total_alerts = sum(agent.alerts_generated for agent in agents)
    total_processed = sum(agent.tasks_processed for agent in agents)
    warning_agents = [agent for agent in agents if agent.status == "warning"]
    failed_agents = [agent for agent in agents if agent.status == "failed"]
    return {
        "company_id": company_id,
        "flow": "Data Input -> Agent Processing -> Analysis -> Decision -> Action / Notification / Insight",
        "agent_count": len(agents),
        "active_agents": len([agent for agent in agents if agent.status in {"active", "running"}]),
        "warning_agents": len(warning_agents),
        "failed_agents": len(failed_agents),
        "average_health": round(sum(agent.health for agent in agents) / len(agents), 2) if agents else 0,
        "tasks_processed": total_processed,
        "alerts_generated": total_alerts,
        "agents": agents,
    }


def monitoring_dashboard(db: Session, company_id: int) -> dict:
    agents = list_agents(db, company_id)
    return {
        "company_id": company_id,
        "statuses": {
            "active": len([agent for agent in agents if agent.status in {"active", "running"}]),
            "running": len([agent for agent in agents if agent.status == "running"]),
            "idle": len([agent for agent in agents if agent.status == "idle"]),
            "warning": len([agent for agent in agents if agent.status == "warning"]),
            "error": len([agent for agent in agents if agent.status in {"failed", "error"}]),
        },
        "triggers": ["event", "scheduled", "manual"],
        "agents": [
            {
                "agent_id": agent.agent_id,
                "agent_name": agent.agent_name,
                "agent_type": agent.agent_type,
                "status": "error" if agent.status == "failed" else agent.status,
                "health": agent.health,
                "last_run": agent.last_run,
                "last_trigger": agent.last_trigger,
                "tasks_processed": agent.tasks_processed,
                "alerts_generated": agent.alerts_generated,
                "last_insight": agent.last_insight,
                "last_action": agent.last_action,
                "last_error": agent.last_error,
            }
            for agent in agents
        ],
    }


def workflow_snapshot(db: Session, company_id: int) -> dict:
    snapshot = command_center(db, company_id)
    snapshot["communications"] = [
        {"from": "Finance Agent", "to": "Risk Agent", "purpose": "Validate overspending, revenue drop, and profit decline."},
        {"from": "Task Agent", "to": "Notification Agent", "purpose": "Route overdue and blocked-work alerts."},
        {"from": "HR Agent", "to": "Notification Agent", "purpose": "Route attendance, leave, and workforce alerts."},
        {"from": "Security Agent", "to": "Risk Agent", "purpose": "Escalate suspicious access and permission misuse."},
        {"from": "Report Agent", "to": "Notification Agent", "purpose": "Notify leaders when automated reports are ready."},
        {"from": "Assistant Agent", "to": "Reporting Agent", "purpose": "Answer business questions using reports, risks, and finance summaries."},
    ]
    return snapshot
