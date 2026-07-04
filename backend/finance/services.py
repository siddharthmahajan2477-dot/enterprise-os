from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database.models import Finance, Payroll, Report, Role, User
from backend.notifications.services import create_notification
from backend.utils.schemas import FinanceApproval, FinanceCreate, FinanceReportGenerate, FinanceUpdate, PayrollCreate, PayrollProcess


FINANCE_TYPES = {"revenue", "expense", "cost", "salary", "reimbursement"}
REPORT_TYPES = {"daily", "weekly", "monthly", "quarterly", "yearly", "revenue", "expense", "payroll", "profit_loss", "cash_flow"}
APPROVAL_STATUSES = {"pending", "manager_approved", "cfo_approved", "ceo_approved", "rejected"}


def _role_name(db: Session, user_id: int) -> str | None:
    user = db.get(User, user_id)
    if not user or not user.role_id:
        return None
    role = db.get(Role, user.role_id)
    return role.role_name if role else None


def finance_access_scope(db: Session, user_id: int) -> dict:
    role_name = _role_name(db, user_id) or "Employee"
    if any(role in role_name for role in ["CEO", "Owner", "Founder"]):
        return {"scope": "all", "permissions": ["view_all_finance", "approve", "reports", "payroll"]}
    if "CFO" in role_name:
        return {"scope": "finance_management", "permissions": ["view_finance", "manage_finance", "approve_payroll", "reports"]}
    if "Finance" in role_name or "Accountant" in role_name:
        return {"scope": "finance_team", "permissions": ["create_entries", "view_reports"]}
    return {"scope": "employee", "permissions": ["view_own_salary", "view_own_payslips"]}


def create_finance_entry(db: Session, payload: FinanceCreate) -> Finance:
    entry_type = payload.type.lower()
    if entry_type not in FINANCE_TYPES:
        raise ValueError("Invalid finance type")
    entry = Finance(**payload.model_dump(exclude={"type"}), type=entry_type)
    db.add(entry)
    if entry_type in {"expense", "cost", "reimbursement"}:
        create_notification(db, payload.created_by, "Finance Entry Submitted", f"{payload.category} is pending approval.", "finance")
    db.commit()
    db.refresh(entry)
    return entry


def list_finance(
    db: Session,
    company_id: int,
    entry_type: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[Finance]:
    query = select(Finance).where(Finance.company_id == company_id)
    if entry_type:
        query = query.where(Finance.type == entry_type.lower())
    if category:
        query = query.where(Finance.category == category)
    if start_date:
        query = query.where(Finance.transaction_date >= start_date)
    if end_date:
        query = query.where(Finance.transaction_date <= end_date)
    return list(db.scalars(query.order_by(Finance.created_at.desc())))


def update_finance_entry(db: Session, finance_id: int, payload: FinanceUpdate) -> Finance | None:
    entry = db.get(Finance, finance_id)
    if not entry:
        return None
    for key, value in payload.model_dump(exclude_unset=True).items():
        if key == "type" and value is not None:
            value = value.lower()
            if value not in FINANCE_TYPES:
                raise ValueError("Invalid finance type")
        if key == "approval_status" and value is not None and value not in APPROVAL_STATUSES:
            raise ValueError("Invalid approval status")
        setattr(entry, key, value)
    db.commit()
    db.refresh(entry)
    return entry


def delete_finance_entry(db: Session, finance_id: int) -> bool:
    entry = db.get(Finance, finance_id)
    if not entry:
        return False
    db.delete(entry)
    db.commit()
    return True


def approve_finance_entry(db: Session, finance_id: int, payload: FinanceApproval) -> Finance | None:
    if payload.approval_status not in APPROVAL_STATUSES:
        raise ValueError("Invalid approval status")
    entry = db.get(Finance, finance_id)
    if not entry:
        return None
    entry.approval_status = payload.approval_status
    entry.approved_by = payload.approved_by
    if payload.approval_status in {"cfo_approved", "ceo_approved"}:
        create_notification(db, entry.created_by, "Finance Entry Approved", f"{entry.category} was approved.", "finance")
    elif payload.approval_status == "rejected":
        create_notification(db, entry.created_by, "Finance Entry Rejected", f"{entry.category} was rejected.", "warning")
    db.commit()
    db.refresh(entry)
    return entry


def finance_summary(db: Session, company_id: int, start_date: str | None = None, end_date: str | None = None) -> dict[str, float]:
    query = select(Finance.type, func.coalesce(func.sum(Finance.amount), 0)).where(Finance.company_id == company_id)
    if start_date:
        query = query.where(Finance.transaction_date >= start_date)
    if end_date:
        query = query.where(Finance.transaction_date <= end_date)
    rows = db.execute(query.group_by(Finance.type)).all()
    totals = {entry_type: float(total) for entry_type, total in rows}
    revenue = totals.get("revenue", 0.0)
    expenses = totals.get("expense", 0.0)
    costs = totals.get("cost", 0.0) + totals.get("salary", 0.0) + totals.get("reimbursement", 0.0)
    profit = revenue - expenses - costs
    return {
        "revenue": revenue,
        "expenses": expenses,
        "costs": costs,
        "profit": max(profit, 0.0),
        "loss": abs(min(profit, 0.0)),
        "cash_flow": revenue - expenses,
        "payroll_cost": totals.get("salary", 0.0),
    }


def profit_loss(db: Session, company_id: int, period: str = "monthly") -> dict:
    today = date.today()
    if period == "daily":
        start = today.isoformat()
    elif period == "yearly":
        start = f"{today.year}-01-01"
    else:
        start = f"{today.year}-{today.month:02d}-01"
    summary = finance_summary(db, company_id, start_date=start)
    return {"period": period, "start_date": start, **summary}


def dashboard_metrics(db: Session, company_id: int) -> dict:
    return {
        "daily": profit_loss(db, company_id, "daily"),
        "monthly": profit_loss(db, company_id, "monthly"),
        "yearly": profit_loss(db, company_id, "yearly"),
        "widgets": finance_summary(db, company_id),
    }


def create_payroll(db: Session, payload: PayrollCreate) -> Payroll:
    final_salary = max(payload.salary + payload.bonus - payload.deductions, 0)
    payroll = Payroll(**payload.model_dump(exclude={"final_salary"}), final_salary=final_salary)
    db.add(payroll)
    db.commit()
    db.refresh(payroll)
    return payroll


def list_payroll(db: Session, user_id: int | None = None) -> list[Payroll]:
    query = select(Payroll)
    if user_id:
        query = query.where(Payroll.user_id == user_id)
    return list(db.scalars(query.order_by(Payroll.created_at.desc())))


def list_company_payroll(db: Session, company_id: int, user_id: int | None = None) -> list[Payroll]:
    query = select(Payroll).join(User, Payroll.user_id == User.user_id).where(User.company_id == company_id)
    if user_id:
        query = query.where(Payroll.user_id == user_id)
    return list(db.scalars(query.order_by(Payroll.created_at.desc())))


def process_payroll(db: Session, payroll_id: int, payload: PayrollProcess) -> Payroll | None:
    payroll = db.get(Payroll, payroll_id)
    if not payroll:
        return None
    payroll.payment_status = payload.payment_status
    if payload.approval_status:
        payroll.approval_status = payload.approval_status
    elif payload.payment_status == "processing":
        payroll.approval_status = "pending_cfo_approval"
    elif payload.payment_status == "paid":
        payroll.approval_status = "cfo_approved"
    if payload.payment_date:
        payroll.payment_date = payload.payment_date
    if payload.proof_file:
        payroll.proof_file = payload.proof_file
    if payload.processed_by:
        payroll.processed_by = payload.processed_by
    if payload.approved_by:
        payroll.approved_by = payload.approved_by
    if payload.payment_status == "paid":
        create_notification(db, payroll.user_id, "Salary Processed", "Your salary payment has been processed.", "finance")
    db.commit()
    db.refresh(payroll)
    return payroll


def list_finance_reports(db: Session, company_id: int, report_type: str | None = None) -> list[Report]:
    query = select(Report).where(Report.company_id == company_id, Report.report_type.like("Finance:%"))
    if report_type:
        query = query.where(Report.report_type == f"Finance:{report_type.lower()}")
    return list(db.scalars(query.order_by(Report.created_at.desc())))


def report_payload(db: Session, company_id: int, report_type: str, start_date: str | None = None, end_date: str | None = None) -> dict:
    normalized_report = report_type.lower()
    if normalized_report == "revenue":
        entries = list_finance(db, company_id, "revenue", start_date=start_date, end_date=end_date)
    elif normalized_report == "expense":
        entries = list_finance(db, company_id, "expense", start_date=start_date, end_date=end_date)
    elif normalized_report == "payroll":
        entries = list_company_payroll(db, company_id)
    elif normalized_report == "profit_loss":
        entries = []
    elif normalized_report == "cash_flow":
        entries = []
    else:
        entries = list_finance(db, company_id, start_date=start_date, end_date=end_date)
    summary = finance_summary(db, company_id, start_date, end_date)
    return {
        "type": normalized_report,
        "summary": summary,
        "cash_flow": summary["cash_flow"],
        "record_count": len(entries),
        "records": entries,
    }


def generate_finance_report(db: Session, company_id: int, report_type: str, generated_by: int, start_date: str | None = None, end_date: str | None = None) -> dict:
    normalized_report = report_type.lower()
    if normalized_report not in REPORT_TYPES and normalized_report not in {"revenue", "expense", "payroll", "profit_loss"}:
        raise ValueError("Invalid report type")
    payload = report_payload(db, company_id, normalized_report, start_date, end_date)
    report = Report(company_id=company_id, report_type=f"Finance:{normalized_report}", generated_by=generated_by, file_path=None)
    db.add(report)
    db.commit()
    db.refresh(report)
    return {"report": report, **payload}


def generate_finance_report_from_payload(db: Session, payload: FinanceReportGenerate) -> dict:
    return generate_finance_report(db, payload.company_id, payload.report_type, payload.generated_by, payload.start_date, payload.end_date)
