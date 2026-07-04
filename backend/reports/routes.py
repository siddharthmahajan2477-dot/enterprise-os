from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_same_company, unauthorized
from backend.database.session import get_db
from backend.reports import services
from backend.utils.schemas import ReportGenerate


router = APIRouter(prefix="/reports", tags=["reports"])
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


def _allowed_report_types(db: Session, user_id: int) -> set[str]:
    return set(services.role_report_scope(db, user_id)["allowed_reports"])


@router.post("")
def create_report(
    company_id: int,
    report_type: str,
    generated_by: int,
    file_path: str | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    if not services.can_generate_report(db, user, report_type, generated_by):
        raise unauthorized()
    return services.create_report(db, company_id, report_type, generated_by, file_path)


@router.get("")
def list_reports(
    company_id: int,
    report_type: str | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    allowed = _allowed_report_types(db, user.user_id)
    if report_type and not services.can_generate_report(db, user, report_type, user.user_id):
        raise unauthorized()
    reports = services.list_reports(db, company_id, report_type)
    if "company_performance" in allowed:
        return reports
    if allowed == {"personal"}:
        return [report for report in reports if report.generated_by == user.user_id and services.normalize_report_type(report.report_type) == "personal"]
    return [report for report in reports if services.normalize_report_type(report.report_type) in allowed]


@router.post("/generate")
def generate_report(payload: ReportGenerate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    if payload.generated_by != user.user_id and "full_company_access" not in services.role_report_scope(db, user.user_id)["permissions"]:
        raise unauthorized()
    if not services.can_generate_report(db, user, payload.report_type, payload.user_id or payload.generated_by):
        raise unauthorized()
    try:
        return services.generate_report(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{report_id}")
def get_report(report_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    report = services.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    require_same_company(user, report.company_id)
    if not services.can_generate_report(db, user, report.report_type, report.generated_by):
        raise unauthorized()
    return report


@router.delete("/{report_id}")
def delete_report(report_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    report = services.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    require_same_company(user, report.company_id)
    if report.generated_by != user.user_id and "full_company_access" not in services.role_report_scope(db, user.user_id)["permissions"]:
        raise unauthorized()
    services.delete_report(db, report_id)
    return {"success": True, "message": "Report deleted"}


@analytics_router.get("")
def analytics(
    company_id: int,
    start_date: str | None = None,
    end_date: str | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    scope = services.role_report_scope(db, user.user_id)
    dashboard_type = scope["dashboard_type"]
    if dashboard_type == "ceo":
        return services.analytics_dashboard(db, company_id, start_date, end_date)
    if dashboard_type == "cfo":
        return {"company_id": company_id, "scope": "finance", "finance": services.finance_report(db, company_id, start_date, end_date)}
    if dashboard_type == "hr":
        return {"company_id": company_id, "scope": "hr", "hr": services.hr_report(db, company_id, start_date, end_date)}
    if dashboard_type in {"manager", "team_lead"}:
        return {"company_id": company_id, "scope": "team", "tasks": services.task_productivity_report(db, company_id, start_date, end_date)}
    if dashboard_type in {"employee", "intern"}:
        return services.personal_report(db, company_id, user.user_id)
    raise unauthorized()
