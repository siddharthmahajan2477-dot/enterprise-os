from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_permissions, require_same_company, unauthorized
from backend.database.session import get_db
from backend.users import services


router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def list_users(company_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_employees", "manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_users(db, company_id)


@router.get("/{user_id}")
def get_profile(user_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user_context = current_user_from_header(db, authorization)
    user = services.get_profile(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user_context.user_id != user_id:
        require_permissions(db, user_context, ["view_employees", "manage_employees", "full_company_access"])
        require_same_company(user_context, user.company_id)
    return user


@router.get("/company/{company_id}/hierarchy")
def get_hierarchy(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_employees", "manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    return services.get_hierarchy(db, company_id)
