from __future__ import annotations

import json
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.auth.security import create_access_token, hash_password
from backend.database.models import AuditLog, Company, Department, DeviceAccessProfile, InfrastructureConnection, Permission, Role, StorageConnection, User
from backend.roles.services import get_workspace_routing
from backend.utils.ids import generate_company_code, generate_employee_id, generate_role_code
from backend.utils.schemas import CompanyCreate, CompanyRegistrationRequest, DeviceAccessProfileCreate, InfrastructureConnectionCreate, StorageConnectionCreate


DEFAULT_OWNER_PERMISSIONS = [
    ("manage_company", "admin"),
    ("view_reports", "view"),
    ("agent_monitoring", "manage"),
    ("manage_roles", "admin"),
    ("view_all_finance", "view"),
    ("approve", "approve"),
]

SERVER_TYPES = {"local_server", "on_prem_server", "vps", "dedicated_server", "private_datacenter", "hybrid_server", "cloud_server"}
STORAGE_TYPES = {"local_storage", "nas", "ssd_hdd_arrays", "object_storage", "cloud_storage", "hybrid_storage"}
DEVICE_TYPES = {"desktop", "laptop", "mobile", "tablet", "cli_terminal", "industrial_device"}
INTERFACES = {"web", "cli", "mobile_app", "api"}


def _normalize(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_").replace("/", "_")


def _unique_company_code(db: Session, company_name: str) -> str:
    base_code = generate_company_code(company_name)
    existing_count = db.scalar(select(func.count()).select_from(Company).where(Company.company_code.like(f"{base_code}%"))) or 0
    return base_code if existing_count == 0 else generate_company_code(company_name, existing_count)


def create_company(db: Session, payload: CompanyCreate) -> Company:
    company_code = _unique_company_code(db, payload.company_name)
    company = Company(company_code=company_code, **payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def register_company(db: Session, payload: CompanyRegistrationRequest) -> dict:
    existing_user = db.scalar(select(User).where(User.email == payload.email))
    if existing_user:
        raise ValueError("Email already exists")

    company_code = _unique_company_code(db, payload.company_name)
    company = Company(
        company_name=payload.company_name,
        company_code=company_code,
        business_type=payload.business_type,
        industry=payload.industry,
        country=payload.country,
        state=payload.state,
        city=payload.city,
        website=payload.website,
        employee_count=payload.company_size,
    )
    db.add(company)
    db.flush()

    executive_department = Department(company_id=company.company_id, department_name="Executive")
    db.add(executive_department)
    db.flush()

    role_code = generate_role_code(payload.owner_role)
    owner_role = Role(
        company_id=company.company_id,
        department_id=executive_department.department_id,
        role_name=payload.owner_role,
        role_code=role_code,
        level=1,
        approval_level=1,
    )
    db.add(owner_role)
    db.flush()

    for permission_name, access_level in DEFAULT_OWNER_PERMISSIONS:
        db.add(Permission(role_id=owner_role.role_id, permission_name=permission_name, access_level=access_level))

    owner = User(
        employee_id=generate_employee_id(company_code, role_code, 1),
        company_id=company.company_id,
        full_name=payload.owner_name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        phone=payload.phone,
        profile_photo=payload.profile_photo,
        department_id=executive_department.department_id,
        role_id=owner_role.role_id,
        level=1,
        approval_level=1,
        status="active",
    )
    db.add(owner)
    db.flush()
    company.created_by = owner.user_id

    # Provision Infrastructure automatically if provided
    if payload.server_type:
        configure_server(
            db,
            InfrastructureConnectionCreate(
                company_id=company.company_id,
                name="Primary Server",
                server_type=payload.server_type,
                provider=payload.provider,
                connection_method="ssh" if "cloud" not in payload.server_type.lower() else "api",
            ),
            configured_by=owner.user_id,
        )
    if payload.storage_type:
        configure_storage(
            db,
            StorageConnectionCreate(
                company_id=company.company_id,
                name="Primary Storage",
                storage_type=payload.storage_type,
                provider=payload.provider,
                capacity="1TB",
                connection_method="api",
            ),
            configured_by=owner.user_id,
        )

    token = create_access_token(owner.user_id, {"company_id": company.company_id, "role_code": role_code})
    owner.session_token = token
    db.add(AuditLog(company_id=company.company_id, user_id=owner.user_id, action="company_registered", metadata_json=f'{{"company_code":"{company_code}"}}'))
    db.commit()
    db.refresh(company)
    db.refresh(owner)
    return {
        "company": company,
        "owner": owner,
        "token": token,
        "workspace": get_workspace_routing(db, owner.user_id),
    }


def list_companies(db: Session) -> list[Company]:
    return list(db.scalars(select(Company).order_by(Company.company_name)))


def get_company(db: Session, company_id: int) -> Company | None:
    return db.get(Company, company_id)


def search_companies(db: Session, query: str) -> list[Company]:
    return list(
        db.scalars(
            select(Company)
            .where((Company.company_name.like(f"%{query}%")) | (Company.company_code == query.upper()))
            .order_by(Company.company_name)
        )
    )


def list_departments(db: Session, company_id: int) -> list[Department]:
    return list(db.scalars(select(Department).where(Department.company_id == company_id).order_by(Department.department_name)))


def list_roles(db: Session, company_id: int) -> list[Role]:
    return list(db.scalars(select(Role).where(Role.company_id == company_id).order_by(Role.role_name)))


def onboard_departments(db: Session, company_id: int, department_names: list[str]) -> list[Department]:
    departments = [Department(company_id=company_id, department_name=name) for name in department_names]
    db.add_all(departments)
    db.commit()
    return departments


def configure_server(db: Session, payload: InfrastructureConnectionCreate, configured_by: int | None = None) -> InfrastructureConnection:
    server_type = _normalize(payload.server_type)
    if server_type not in SERVER_TYPES:
        raise ValueError("Unsupported server type")
    connection = db.scalar(select(InfrastructureConnection).where(InfrastructureConnection.company_id == payload.company_id, InfrastructureConnection.name == payload.name))
    if not connection:
        connection = InfrastructureConnection(company_id=payload.company_id, name=payload.name, server_type=server_type)
        db.add(connection)
    connection.provider = payload.provider
    connection.host = payload.host
    connection.port = payload.port
    connection.connection_method = payload.connection_method
    connection.credential_reference = payload.credential_reference
    connection.metadata_json = json.dumps(payload.metadata or {})
    connection.status = "configured"
    connection.updated_at = datetime.utcnow()
    db.add(AuditLog(company_id=payload.company_id, user_id=configured_by, action="server_configured", module="infrastructure", status="success", metadata_json=json.dumps({"name": payload.name, "server_type": server_type, "provider": payload.provider})))
    db.commit()
    db.refresh(connection)
    return connection


def configure_storage(db: Session, payload: StorageConnectionCreate, configured_by: int | None = None) -> StorageConnection:
    storage_type = _normalize(payload.storage_type)
    if storage_type not in STORAGE_TYPES:
        raise ValueError("Unsupported storage type")
    storage = db.scalar(select(StorageConnection).where(StorageConnection.company_id == payload.company_id, StorageConnection.name == payload.name))
    if not storage:
        storage = StorageConnection(company_id=payload.company_id, name=payload.name, storage_type=storage_type)
        db.add(storage)
    storage.provider = payload.provider
    storage.capacity = payload.capacity
    storage.connection_method = payload.connection_method
    storage.credential_reference = payload.credential_reference
    storage.metadata_json = json.dumps(payload.metadata or {})
    storage.status = "configured"
    storage.updated_at = datetime.utcnow()
    db.add(AuditLog(company_id=payload.company_id, user_id=configured_by, action="storage_configured", module="infrastructure", status="success", metadata_json=json.dumps({"name": payload.name, "storage_type": storage_type, "provider": payload.provider})))
    db.commit()
    db.refresh(storage)
    return storage


def configure_device_access(db: Session, payload: DeviceAccessProfileCreate) -> DeviceAccessProfile:
    device_type = _normalize(payload.device_type)
    interface = _normalize(payload.interface)
    if device_type not in DEVICE_TYPES:
        raise ValueError("Unsupported device type")
    if interface not in INTERFACES:
        raise ValueError("Unsupported interface")
    profile = db.scalar(select(DeviceAccessProfile).where(DeviceAccessProfile.company_id == payload.company_id, DeviceAccessProfile.device_type == device_type, DeviceAccessProfile.interface == interface))
    if not profile:
        profile = DeviceAccessProfile(company_id=payload.company_id, device_type=device_type, interface=interface)
        db.add(profile)
    profile.enabled = payload.enabled
    profile.notes = payload.notes
    db.commit()
    db.refresh(profile)
    return profile


def infrastructure_summary(db: Session, company_id: int) -> dict:
    servers = list(db.scalars(select(InfrastructureConnection).where(InfrastructureConnection.company_id == company_id).order_by(InfrastructureConnection.created_at.desc())))
    storage = list(db.scalars(select(StorageConnection).where(StorageConnection.company_id == company_id).order_by(StorageConnection.created_at.desc())))
    devices = list(db.scalars(select(DeviceAccessProfile).where(DeviceAccessProfile.company_id == company_id).order_by(DeviceAccessProfile.device_type)))
    return {
        "company_id": company_id,
        "supported_server_types": sorted(SERVER_TYPES),
        "supported_storage_types": sorted(STORAGE_TYPES),
        "supported_device_types": sorted(DEVICE_TYPES),
        "supported_interfaces": sorted(INTERFACES),
        "servers": servers,
        "storage": storage,
        "devices": devices,
        "architecture": "local, on-prem, private datacenter, cloud, and hybrid infrastructure are all supported.",
    }
