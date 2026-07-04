from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_permissions, require_same_company
from backend.database.session import get_db
from backend.hierarchy import services
from backend.utils.schemas import HierarchyCreate, HierarchyUpdate


router = APIRouter(tags=["hierarchy"])


@router.get("/hierarchy")
def get_hierarchy(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_employees", "manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_hierarchy(db, company_id)


@router.post("/hierarchy/create")
def create_hierarchy(payload: HierarchyCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    require_same_company(user, payload.company_id)
    return services.create_hierarchy_node(db, payload)


@router.patch("/hierarchy/update")
def update_hierarchy(payload: HierarchyUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    updated = services.update_hierarchy_node(db, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Hierarchy user not found")
    require_same_company(user, updated.company_id)
    return updated


@router.get("/org-chart")
def get_org_chart(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_employees", "manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    return services.org_chart(db, company_id)

