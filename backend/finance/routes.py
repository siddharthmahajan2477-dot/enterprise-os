from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_permissions, require_same_company
from backend.database.models import Finance, Payroll, User
from backend.database.session import get_db
from backend.finance import services
from backend.utils.schemas import FinanceApproval, FinanceCreate, FinanceReportGenerate, FinanceUpdate, PayrollCreate, PayrollProcess


router = APIRouter(prefix="/finance", tags=["finance"])
payroll_router = APIRouter(prefix="/payroll", tags=["payroll"])


@router.post("/create")
def create_finance_entry(payload: FinanceCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "view_company_data", "full_company_access"])
    require_same_company(user, payload.company_id)
    try:
        return services.create_finance_entry(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("")
def list_finance(
    company_id: int,
    entry_type: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "view_company_data", "view_reports", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_finance(db, company_id, entry_type, category, start_date, end_date)


@router.patch("/update")
def update_finance_entry(finance_id: int, payload: FinanceUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "full_company_access"])
    existing = db.get(Finance, finance_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Finance entry not found")
    require_same_company(user, existing.company_id)
    try:
        entry = services.update_finance_entry(db, finance_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not entry:
        raise HTTPException(status_code=404, detail="Finance entry not found")
    return entry


@router.delete("")
def delete_finance_entry(finance_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "full_company_access"])
    existing = db.get(Finance, finance_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Finance entry not found")
    require_same_company(user, existing.company_id)
    deleted = services.delete_finance_entry(db, finance_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Finance entry not found")
    return {"deleted": True}


@router.patch("/approve")
def approve_finance_entry(finance_id: int, payload: FinanceApproval, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "full_company_access"])
    existing = db.get(Finance, finance_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Finance entry not found")
    require_same_company(user, existing.company_id)
    try:
        entry = services.approve_finance_entry(db, finance_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return entry


@router.get("/summary/{company_id}")
def finance_summary(
    company_id: int,
    start_date: str | None = None,
    end_date: str | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_reports", "view_company_data", "manage_payroll", "full_company_access"])
    require_same_company(user, company_id)
    return services.finance_summary(db, company_id, start_date, end_date)


@router.get("/profit-loss/{company_id}")
def profit_loss(company_id: int, period: str = "monthly", authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_reports", "view_company_data", "manage_payroll", "full_company_access"])
    require_same_company(user, company_id)
    return services.profit_loss(db, company_id, period)


@router.get("/dashboard/{company_id}")
def finance_dashboard(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_reports", "view_company_data", "manage_payroll", "full_company_access"])
    require_same_company(user, company_id)
    return services.dashboard_metrics(db, company_id)


@router.post("/reports")
def generate_finance_report(company_id: int, report_type: str, generated_by: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_reports", "full_company_access"])
    require_same_company(user, company_id)
    try:
        return services.generate_finance_report(db, company_id, report_type, generated_by)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/reports")
def list_finance_reports(company_id: int, report_type: str | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_reports", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_finance_reports(db, company_id, report_type)


@router.post("/reports/generate")
def generate_finance_report_payload(payload: FinanceReportGenerate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_reports", "full_company_access"])
    require_same_company(user, payload.company_id)
    try:
        return services.generate_finance_report_from_payload(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@payroll_router.post("/create")
def create_payroll(payload: PayrollCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "full_company_access"])
    payroll_user = db.get(User, payload.user_id)
    if not payroll_user:
        raise HTTPException(status_code=404, detail="Payroll user not found")
    require_same_company(user, payroll_user.company_id if payroll_user else None)
    return services.create_payroll(db, payload)


@payroll_router.get("")
def list_payroll(user_id: int | None = None, company_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user_id and user_id == user.user_id:
        require_permissions(db, user, ["view_own_salary", "manage_payroll", "full_company_access"])
        return services.list_payroll(db, user_id)
    else:
        require_permissions(db, user, ["manage_payroll", "full_company_access"])
    if company_id:
        require_same_company(user, company_id)
        return services.list_company_payroll(db, company_id, user_id)
    return services.list_payroll(db, user_id)


@payroll_router.patch("/process")
def process_payroll(payroll_id: int, payload: PayrollProcess, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "full_company_access"])
    existing = db.get(Payroll, payroll_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Payroll record not found")
    payroll_user = db.get(User, existing.user_id)
    if not payroll_user:
        raise HTTPException(status_code=404, detail="Payroll user not found")
    require_same_company(user, payroll_user.company_id if payroll_user else None)
    payroll = services.process_payroll(db, payroll_id, payload)
    if not payroll:
        raise HTTPException(status_code=404, detail="Payroll record not found")
    return payroll
