from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_permissions, require_same_company
from backend.company import services
from backend.database.session import get_db
from backend.utils.schemas import CompanyCreate, CompanyRegistrationRequest, DeviceAccessProfileCreate, InfrastructureConnectionCreate, StorageConnectionCreate


router = APIRouter(tags=["company"])


@router.post("/companies")
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)):
    return services.create_company(db, payload)


@router.post("/company/register")
def register_company(payload: CompanyRegistrationRequest, db: Session = Depends(get_db)):
    try:
        return services.register_company(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/companies")
def list_companies(db: Session = Depends(get_db)):
    return services.list_companies(db)


@router.get("/companies/search")
def search_companies(q: str, db: Session = Depends(get_db)):
    return services.search_companies(db, q)


@router.get("/company/{company_id}")
def get_company(company_id: int, db: Session = Depends(get_db)):
    company = services.get_company(db, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@router.get("/company/{company_id}/departments")
def list_departments(company_id: int, db: Session = Depends(get_db)):
    return services.list_departments(db, company_id)


@router.get("/company/{company_id}/roles")
def list_roles(company_id: int, db: Session = Depends(get_db)):
    return services.list_roles(db, company_id)


@router.post("/companies/{company_id}/onboarding/departments")
def onboard_departments(company_id: int, department_names: list[str], db: Session = Depends(get_db)):
    return services.onboard_departments(db, company_id, department_names)


@router.get("/company/{company_id}/infrastructure")
def get_infrastructure(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    require_permissions(db, user, ["full_company_access", "manage_company", "view_company_data"])
    return services.infrastructure_summary(db, company_id)


@router.post("/company/infrastructure/server")
def configure_server(payload: InfrastructureConnectionCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    require_permissions(db, user, ["full_company_access", "manage_company"])
    try:
        return services.configure_server(db, payload, configured_by=user.user_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/company/infrastructure/storage")
def configure_storage(payload: StorageConnectionCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    require_permissions(db, user, ["full_company_access", "manage_company"])
    try:
        return services.configure_storage(db, payload, configured_by=user.user_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/company/infrastructure/device")
def configure_device(payload: DeviceAccessProfileCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    require_permissions(db, user, ["full_company_access", "manage_company"])
    try:
        return services.configure_device_access(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
