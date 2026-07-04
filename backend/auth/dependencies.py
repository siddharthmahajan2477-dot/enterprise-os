from __future__ import annotations

from collections.abc import Iterable

from fastapi import Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.services import get_user_from_token
from backend.database.models import User
from backend.roles.services import get_workspace_routing
from backend.security.services import create_audit_log


UNAUTHORIZED_DETAIL = {"success": False, "message": "Unauthorized access"}


def unauthorized() -> HTTPException:
    return HTTPException(status_code=403, detail=UNAUTHORIZED_DETAIL)


def current_user_from_header(db: Session, authorization: str | None = Header(default=None)) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise unauthorized()
    token = authorization.split(" ", 1)[1].strip()
    user = get_user_from_token(db, token)
    if not user:
        raise unauthorized()
    return user


def require_permissions(db: Session, user: User, permissions: Iterable[str]) -> dict:
    routing = get_workspace_routing(db, user.user_id)
    user_permissions = set(routing.get("permissions", []))
    if "full_company_access" in user_permissions or user_permissions.intersection(set(permissions)):
        return routing
    create_audit_log(
        db,
        company_id=user.company_id,
        user_id=user.user_id,
        action="access_denied",
        module="access_control",
        status="denied",
        metadata={"required_permissions": list(permissions), "user_permissions": sorted(user_permissions)},
    )
    db.commit()
    raise unauthorized()


def require_same_company(user: User, company_id: int | None) -> None:
    if company_id is not None and user.company_id != company_id:
        raise unauthorized()
