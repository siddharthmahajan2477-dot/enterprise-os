from __future__ import annotations

from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import Agent, Attendance, Candidate, Finance, Job, Leave, Payroll, Report, Task, User
from backend.finance.services import finance_summary, list_company_payroll
from backend.roles.services import get_workspace_routing
from backend.utils.schemas import ReportGenerate


BUSINESS_REPORT_TYPES = {
    "company_performance",
    "finance",
    "hr",
    "task_productivity",
    "department",
    "personal",
    "agent_insights",
    "revenue",
    "expense",
    "payroll",
    "profit_loss",
    "cash_flow",
}
EXPORT_FORMATS = {"json", "pdf", "csv", "excel"}
FINANCE_REPORTS = {"finance", "revenue", "expense", "payroll", "profit_loss", "cash_flow"}
HR_REPORTS = {"hr", "attendance", "leave", "hiring", "attrition"}
TASK_REPORTS = {"task_productivity", "tasks", "team"}


def _amount(value: Any) -> float:
    if value is None:
        return 0.0
    if isinstance(value, Decimal):
        return float(value)
    return float(value)


def _day(value: Any) -> str:
    if not value:
        return "unscheduled"
    return str(value)[:10]


def _within_dates(value: Any, start_date: str | None, end_date: str | None) -> bool:
    day = _day(value)
    if day == "unscheduled":
        return True
    if start_date and day < start_date:
        return False
    if end_date and day > end_date:
        return False
    return True


def _counter(items: list[Any], attr: str) -> dict[str, int]:
    return dict(Counter(str(getattr(item, attr, "unknown") or "unknown") for item in items))


def _trend(rows: list[dict[str, Any]], value_key: str = "value") -> list[dict[str, Any]]:
    bucket: dict[str, float] = defaultdict(float)
    for row in rows:
        bucket[row["date"]] += float(row.get(value_key, 0))
    return [{"date": date, "value": round(value, 2)} for date, value in sorted(bucket.items())]


def _export_path(report_id: int, export_format: str) -> str | None:
    if export_format == "json":
        return None
    extension = "xlsx" if export_format == "excel" else export_format
    return f"exports/reports/report-{report_id}.{extension}"


def normalize_report_type(report_type: str) -> str:
    normalized = report_type.lower()
    if normalized.startswith("finance:"):
        return normalized.split(":", 1)[1]
    return normalized


def _company_users(db: Session, company_id: int) -> list[User]:
    return list(db.scalars(select(User).where(User.company_id == company_id)))


def _company_user_ids(db: Session, company_id: int) -> list[int]:
    return [user.user_id for user in _company_users(db, company_id)]


def _company_tasks(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[Task]:
    tasks = list(db.scalars(select(Task).where(Task.company_id == company_id).order_by(Task.created_at.desc())))
    return [task for task in tasks if _within_dates(task.created_at, start_date, end_date)]


def _company_attendance(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[Attendance]:
    user_ids = _company_user_ids(db, company_id)
    if not user_ids:
        return []
    records = list(db.scalars(select(Attendance).where(Attendance.user_id.in_(user_ids)).order_by(Attendance.date.desc())))
    return [record for record in records if _within_dates(record.date, start_date, end_date)]


def _company_leaves(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[Leave]:
    user_ids = _company_user_ids(db, company_id)
    if not user_ids:
        return []
    records = list(db.scalars(select(Leave).where(Leave.user_id.in_(user_ids)).order_by(Leave.created_at.desc())))
    return [record for record in records if _within_dates(record.created_at, start_date, end_date)]


def _company_finance(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[Finance]:
    records = list(db.scalars(select(Finance).where(Finance.company_id == company_id).order_by(Finance.created_at.desc())))
    return [record for record in records if _within_dates(record.transaction_date or record.created_at, start_date, end_date)]


def role_report_scope(db: Session, user_id: int) -> dict:
    routing = get_workspace_routing(db, user_id)
    dashboard = routing.get("dashboard_type", "limited")
    if dashboard == "ceo":
        reports = sorted(BUSINESS_REPORT_TYPES)
    elif dashboard == "cfo":
        reports = sorted(FINANCE_REPORTS)
    elif dashboard == "hr":
        reports = sorted(HR_REPORTS | TASK_REPORTS | {"department", "payroll"})
    elif dashboard in {"manager", "team_lead"}:
        reports = sorted(TASK_REPORTS | {"department"})
    elif dashboard in {"employee", "intern"}:
        reports = ["personal"]
    else:
        reports = ["personal"]
    return {"dashboard_type": dashboard, "allowed_reports": reports, "permissions": routing.get("permissions", [])}


def can_generate_report(db: Session, user: User, report_type: str, target_user_id: int | None = None) -> bool:
    normalized = normalize_report_type(report_type)
    scope = role_report_scope(db, user.user_id)
    if "full_company_access" in scope["permissions"]:
        return True
    if normalized == "personal":
        return target_user_id in {None, user.user_id}
    return normalized in set(scope["allowed_reports"])


def create_report(db: Session, company_id: int, report_type: str, generated_by: int, file_path: str | None = None) -> Report:
    report = Report(company_id=company_id, report_type=report_type, generated_by=generated_by, file_path=file_path)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def get_report(db: Session, report_id: int) -> Report | None:
    return db.get(Report, report_id)


def list_reports(db: Session, company_id: int, report_type: str | None = None) -> list[Report]:
    query = select(Report).where(Report.company_id == company_id)
    if report_type:
        query = query.where(Report.report_type == report_type)
    return list(db.scalars(query.order_by(Report.created_at.desc())))


def delete_report(db: Session, report_id: int) -> bool:
    report = db.get(Report, report_id)
    if not report:
        return False
    db.delete(report)
    db.commit()
    return True


def finance_report(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> dict:
    records = _company_finance(db, company_id, start_date, end_date)
    payroll = list_company_payroll(db, company_id)
    category_totals: dict[str, float] = defaultdict(float)
    for record in records:
        category_totals[record.category] += _amount(record.amount)
    return {
        "summary": finance_summary(db, company_id, start_date, end_date),
        "record_count": len(records),
        "payroll_records": len(payroll),
        "category_totals": dict(sorted(category_totals.items())),
        "revenue_trend": revenue_trend(db, company_id, start_date, end_date),
        "expense_trend": expense_trend(db, company_id, start_date, end_date),
    }


def hr_report(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> dict:
    users = _company_users(db, company_id)
    attendance = _company_attendance(db, company_id, start_date, end_date)
    leaves = _company_leaves(db, company_id, start_date, end_date)
    jobs = list(db.scalars(select(Job).where(Job.company_id == company_id).order_by(Job.created_at.desc())))
    candidates = list(db.scalars(select(Candidate).where(Candidate.company_id == company_id).order_by(Candidate.created_at.desc())))
    present = sum(1 for record in attendance if record.status == "present")
    attendance_rate = round((present / len(attendance)) * 100, 2) if attendance else 0.0
    return {
        "headcount": len(users),
        "employment_status": _counter(users, "employment_status"),
        "attendance": {"records": len(attendance), "rate": attendance_rate, "by_status": _counter(attendance, "status")},
        "leaves": {"records": len(leaves), "by_status": _counter(leaves, "status"), "by_type": _counter(leaves, "leave_type")},
        "hiring": {"open_jobs": len(jobs), "candidates": len(candidates), "pipeline": _counter(candidates, "status")},
        "attendance_trend": attendance_trend(db, company_id, start_date, end_date),
        "hiring_trend": hiring_trend(db, company_id, start_date, end_date),
    }


def task_productivity_report(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> dict:
    tasks = _company_tasks(db, company_id, start_date, end_date)
    completed = sum(1 for task in tasks if task.status in {"completed", "approved"})
    overdue = sum(1 for task in tasks if task.status == "overdue")
    blocked = sum(1 for task in tasks if task.status == "blocked")
    average_progress = round(sum(task.progress or 0 for task in tasks) / len(tasks), 2) if tasks else 0.0
    productivity = round((completed / len(tasks)) * 100, 2) if tasks else 0.0
    return {
        "total_tasks": len(tasks),
        "completed_tasks": completed,
        "overdue_tasks": overdue,
        "blocked_tasks": blocked,
        "average_progress": average_progress,
        "productivity_score": productivity,
        "by_status": _counter(tasks, "status"),
        "by_priority": _counter(tasks, "priority"),
        "productivity_trend": task_trend(db, company_id, start_date, end_date),
    }


def department_report(db: Session, company_id: int, department_id: int | None = None) -> dict:
    users = _company_users(db, company_id)
    if department_id:
        users = [user for user in users if user.department_id == department_id]
    user_ids = {user.user_id for user in users}
    tasks = [task for task in _company_tasks(db, company_id) if task.assigned_to in user_ids or task.department_id == department_id]
    attendance = [record for record in _company_attendance(db, company_id) if record.user_id in user_ids]
    return {
        "department_id": department_id,
        "headcount": len(users),
        "team_members": [{"user_id": user.user_id, "name": user.full_name, "employee_id": user.employee_id} for user in users],
        "tasks": task_productivity_from_records(tasks),
        "attendance": {"records": len(attendance), "by_status": _counter(attendance, "status")},
    }


def task_productivity_from_records(tasks: list[Task]) -> dict:
    completed = sum(1 for task in tasks if task.status in {"completed", "approved"})
    return {
        "total_tasks": len(tasks),
        "completed_tasks": completed,
        "completion_rate": round((completed / len(tasks)) * 100, 2) if tasks else 0.0,
        "by_status": _counter(tasks, "status"),
    }


def personal_report(db: Session, company_id: int, user_id: int) -> dict:
    user = db.get(User, user_id)
    if not user or user.company_id != company_id:
        return {"user": None, "tasks": {}, "attendance": {}, "leaves": {}, "payroll": []}
    tasks = list(db.scalars(select(Task).where(Task.assigned_to == user_id).order_by(Task.created_at.desc())))
    attendance = list(db.scalars(select(Attendance).where(Attendance.user_id == user_id).order_by(Attendance.date.desc())))
    leaves = list(db.scalars(select(Leave).where(Leave.user_id == user_id).order_by(Leave.created_at.desc())))
    payroll = list_company_payroll(db, company_id, user_id)
    return {
        "user": {"user_id": user.user_id, "employee_id": user.employee_id, "name": user.full_name, "email": user.email},
        "tasks": task_productivity_from_records(tasks),
        "attendance": {"records": len(attendance), "by_status": _counter(attendance, "status")},
        "leaves": {"records": len(leaves), "by_status": _counter(leaves, "status")},
        "payroll": [{"payroll_id": item.payroll_id, "final_salary": _amount(item.final_salary), "status": item.payment_status} for item in payroll],
    }


def agent_insights_report(db: Session, company_id: int) -> dict:
    agents = list(db.scalars(select(Agent).where(Agent.company_id == company_id).order_by(Agent.agent_name.asc())))
    return {
        "total_agents": len(agents),
        "active_agents": sum(1 for agent in agents if agent.status in {"active", "running"}),
        "alerts_generated": sum(agent.alerts_generated or 0 for agent in agents),
        "insights": [
            {
                "agent_id": agent.agent_id,
                "agent_name": agent.agent_name,
                "status": agent.status,
                "health": agent.health,
                "last_run": agent.last_run,
                "last_insight": agent.last_insight,
                "alerts_generated": agent.alerts_generated,
            }
            for agent in agents
        ],
    }


def company_performance_report(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> dict:
    finance = finance_report(db, company_id, start_date, end_date)
    hr = hr_report(db, company_id, start_date, end_date)
    tasks = task_productivity_report(db, company_id, start_date, end_date)
    agents = agent_insights_report(db, company_id)
    return {
        "finance": finance,
        "hr": hr,
        "tasks": tasks,
        "agents": agents,
        "executive_summary": {
            "profit": finance["summary"]["profit"],
            "loss": finance["summary"]["loss"],
            "headcount": hr["headcount"],
            "productivity_score": tasks["productivity_score"],
            "agent_alerts": agents["alerts_generated"],
        },
    }


def revenue_trend(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[dict[str, Any]]:
    rows = [
        {"date": _day(record.transaction_date or record.created_at), "value": _amount(record.amount)}
        for record in _company_finance(db, company_id, start_date, end_date)
        if record.type == "revenue"
    ]
    return _trend(rows)


def expense_trend(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[dict[str, Any]]:
    rows = [
        {"date": _day(record.transaction_date or record.created_at), "value": _amount(record.amount)}
        for record in _company_finance(db, company_id, start_date, end_date)
        if record.type in {"expense", "cost", "salary", "reimbursement"}
    ]
    return _trend(rows)


def attendance_trend(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[dict[str, Any]]:
    rows = [{"date": _day(record.date), "value": 1} for record in _company_attendance(db, company_id, start_date, end_date) if record.status == "present"]
    return _trend(rows)


def hiring_trend(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[dict[str, Any]]:
    candidates = list(db.scalars(select(Candidate).where(Candidate.company_id == company_id).order_by(Candidate.created_at.desc())))
    rows = [{"date": _day(candidate.created_at), "value": 1} for candidate in candidates if _within_dates(candidate.created_at, start_date, end_date)]
    return _trend(rows)


def task_trend(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> list[dict[str, Any]]:
    rows = [{"date": _day(task.created_at), "value": 1} for task in _company_tasks(db, company_id, start_date, end_date) if task.status in {"completed", "approved"}]
    return _trend(rows)


def analytics_dashboard(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> dict:
    finance = finance_summary(db, company_id, start_date, end_date)
    hr = hr_report(db, company_id, start_date, end_date)
    tasks = task_productivity_report(db, company_id, start_date, end_date)
    agents = agent_insights_report(db, company_id)
    return {
        "company_id": company_id,
        "metrics": {
            "growth": {"headcount": hr["headcount"], "open_jobs": hr["hiring"]["open_jobs"]},
            "revenue": finance["revenue"],
            "expenses": finance["expenses"],
            "profit": finance["profit"],
            "attendance_rate": hr["attendance"]["rate"],
            "productivity_score": tasks["productivity_score"],
            "agent_alerts": agents["alerts_generated"],
        },
        "dashboards": {
            "growth": hr["hiring_trend"],
            "revenue": revenue_trend(db, company_id, start_date, end_date),
            "expenses": expense_trend(db, company_id, start_date, end_date),
            "attendance": hr["attendance_trend"],
            "productivity": tasks["productivity_trend"],
        },
        "department_reports": {"hr": hr, "finance": finance_report(db, company_id, start_date, end_date), "tasks": tasks},
        "agent_insights": agents["insights"],
    }


def report_content(db: Session, payload: ReportGenerate) -> dict:
    report_type = normalize_report_type(payload.report_type)
    if report_type not in BUSINESS_REPORT_TYPES and report_type not in HR_REPORTS and report_type not in TASK_REPORTS:
        raise ValueError("Invalid report type")
    if report_type in FINANCE_REPORTS:
        content = finance_report(db, payload.company_id, payload.start_date, payload.end_date)
    elif report_type in HR_REPORTS:
        content = hr_report(db, payload.company_id, payload.start_date, payload.end_date)
    elif report_type in TASK_REPORTS:
        content = task_productivity_report(db, payload.company_id, payload.start_date, payload.end_date)
    elif report_type == "department":
        content = department_report(db, payload.company_id, payload.department_id)
    elif report_type == "personal":
        content = personal_report(db, payload.company_id, payload.user_id or payload.generated_by)
    elif report_type == "agent_insights":
        content = agent_insights_report(db, payload.company_id)
    else:
        content = company_performance_report(db, payload.company_id, payload.start_date, payload.end_date)
    return {
        "report_type": report_type,
        "company_id": payload.company_id,
        "period": {"start_date": payload.start_date, "end_date": payload.end_date},
        "content": content,
    }


def generate_report(db: Session, payload: ReportGenerate) -> dict:
    export_format = payload.export_format.lower()
    if export_format not in EXPORT_FORMATS:
        raise ValueError("Invalid export format")
    content = report_content(db, payload)
    report = Report(
        company_id=payload.company_id,
        report_type=normalize_report_type(payload.report_type),
        generated_by=payload.generated_by,
        file_path=None,
    )
    db.add(report)
    db.flush()
    report.file_path = _export_path(report.report_id, export_format)
    db.commit()
    db.refresh(report)
    return {
        "report": report,
        "export": {"format": export_format, "file_path": report.file_path, "available_formats": sorted(EXPORT_FORMATS)},
        "data": content,
    }
