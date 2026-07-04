from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.session import get_db
from backend.roles import services
from backend.utils.schemas import CustomRoleCreate


router = APIRouter(prefix="/roles", tags=["roles"])


@router.get("/predefined")
def get_predefined_departments_and_roles():
    return services.get_predefined_departments_and_roles()


@router.post("")
def create_role(company_id: int, role_name: str, department_id: int | None = None, reports_to_role: int | None = None, db: Session = Depends(get_db)):
    return services.create_role(db, company_id, role_name, department_id, reports_to_role)


@router.post("/custom")
def create_custom_role(payload: CustomRoleCreate, db: Session = Depends(get_db)):
    return services.create_custom_role(
        db,
        payload.company_id,
        payload.role_name,
        payload.department_id,
        payload.role_code,
        payload.permissions,
        payload.reports_to_role,
    )


@router.post("/{role_id}/permissions")
def add_permission(role_id: int, permission_name: str, access_level: str = "view", db: Session = Depends(get_db)):
    return services.add_permission(db, role_id, permission_name, access_level)


@router.get("/routing/{user_id}")
def get_workspace_routing(user_id: int, db: Session = Depends(get_db)):
    return services.get_workspace_routing(db, user_id)
