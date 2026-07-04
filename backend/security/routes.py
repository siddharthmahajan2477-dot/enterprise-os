from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_same_company, unauthorized
from backend.database.session import get_db
from backend.security import services


security_router = APIRouter(prefix="/security", tags=["security"])
audit_router = APIRouter(prefix="/audit-logs", tags=["audit"])


def _require_security_access(db: Session, authorization: str | None, company_id: int | None = None):
    user = current_user_from_header(db, authorization)
    if company_id is not None:
        require_same_company(user, company_id)
    access = services.security_access(db, user)
    if not access["allowed"]:
        services.commit_audit_log(
            db,
            action="unauthorized_access",
            module="security",
            status="denied",
            company_id=user.company_id,
            user_id=user.user_id,
            metadata={"endpoint": "security"},
        )
        raise unauthorized()
    return user


@security_router.get("")
def security_overview(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    _require_security_access(db, authorization, company_id)
    return services.security_overview(db, company_id)


@security_router.get("/alerts")
def security_alerts(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    _require_security_access(db, authorization, company_id)
    return services.security_alerts(db, company_id)


@audit_router.get("")
def audit_logs(
    company_id: int,
    user_id: int | None = None,
    module: str | None = None,
    status: str | None = None,
    limit: int = 100,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    _require_security_access(db, authorization, company_id)
    return services.list_audit_logs(db, company_id=company_id, user_id=user_id, module=module, status=status, limit=limit)


@audit_router.get("/{log_id}")
def audit_log(log_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = _require_security_access(db, authorization)
    log = services.get_audit_log(db, log_id)
    if not log:
        raise HTTPException(status_code=404, detail="Audit log not found")
    require_same_company(user, log.company_id)
    return log
