from __future__ import annotations

from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import Department, Permission, Role, User
from backend.utils.ids import generate_role_code
from backend.utils.schemas import HierarchyCreate, HierarchyUpdate


DEFAULT_DEPARTMENTS = [
    "Executive",
    "HR",
    "Finance",
    "Technology",
    "Product",
    "Design",
    "Sales",
    "Marketing",
    "Operations",
    "Manufacturing",
    "Retail",
    "Cafe",
    "Hotel",
    "Healthcare",
    "Education",
    "Custom",
]

APPROVAL_CHAINS = {
    "leaves": ["Employee", "Team Lead", "Manager", "HR"],
    "tasks": ["Employee", "Team Lead", "Manager"],
    "payroll": ["HR", "Finance", "CFO"],
    "expenses": ["Finance Team", "Finance Manager", "CFO"],
    "join_requests": ["Employee", "HR", "Manager"],
}

APPROVAL_ROLE_CODES = {
    "leaves": {"EMP", "INT", "TL", "MGR", "HR"},
    "tasks": {"EMP", "INT", "TL", "MGR"},
    "payroll": {"HR", "CFO"},
    "expenses": {"CFO"},
    "join_requests": {"EMP", "INT", "HR", "MGR"},
}

APPROVAL_ROLE_KEYWORDS = {
    "leaves": ("employee", "intern", "team lead", "manager", "hr"),
    "tasks": ("employee", "intern", "team lead", "manager", "supervisor"),
    "payroll": ("hr", "finance", "cfo", "payroll"),
    "expenses": ("finance", "cfo", "expense"),
    "join_requests": ("employee", "intern", "hr", "manager"),
}


def _get_or_create_department(db: Session, company_id: int, department_name: str) -> Department:
    department = db.scalar(select(Department).where(Department.company_id == company_id, Department.department_name == department_name))
    if department:
        return department
    department = Department(company_id=company_id, department_name=department_name)
    db.add(department)
    db.flush()
    return department


def _get_or_create_role(
    db: Session,
    company_id: int,
    role_name: str,
    department_id: int | None,
    role_code: str | None = None,
    level: int = 1,
    approval_level: int = 1,
) -> Role:
    role = db.scalar(select(Role).where(Role.company_id == company_id, Role.role_name == role_name))
    if role:
        return role
    role = Role(
        company_id=company_id,
        department_id=department_id,
        role_name=role_name,
        role_code=role_code or generate_role_code(role_name),
        level=level,
        approval_level=approval_level,
    )
    db.add(role)
    db.flush()
    return role


def _replace_role_permissions(db: Session, role: Role, permissions: list[str], approval_rights: list[str]) -> None:
    if not permissions and not approval_rights:
        return
    for existing in db.scalars(select(Permission).where(Permission.role_id == role.role_id)):
        db.delete(existing)
    for permission in permissions:
        db.add(Permission(role_id=role.role_id, permission_name=permission, access_level="view"))
    for right in approval_rights:
        db.add(Permission(role_id=role.role_id, permission_name=right, access_level="approve"))


def _serialize_user(user: User, departments: dict[int, Department], roles: dict[int, Role], manager: User | None = None) -> dict:
    role = roles.get(user.role_id or 0)
    department = departments.get(user.department_id or 0)
    return {
        "user_id": user.user_id,
        "employee_id": user.employee_id,
        "full_name": user.full_name,
        "email": user.email,
        "department": department.department_name if department else None,
        "department_id": user.department_id,
        "role": role.role_name if role else None,
        "role_code": role.role_code if role else None,
        "role_id": user.role_id,
        "reports_to": user.reports_to,
        "reports_to_name": manager.full_name if manager else None,
        "level": user.level,
        "approval_level": user.approval_level,
        "status": user.status,
    }


def list_hierarchy(db: Session, company_id: int) -> dict:
    users = list(db.scalars(select(User).where(User.company_id == company_id).order_by(User.level, User.full_name)))
    departments = {department.department_id: department for department in db.scalars(select(Department).where(Department.company_id == company_id))}
    roles = {role.role_id: role for role in db.scalars(select(Role).where(Role.company_id == company_id))}
    users_by_id = {user.user_id: user for user in users}
    departments_payload = []
    for department in sorted(departments.values(), key=lambda item: item.department_name):
        department_users = [user for user in users if user.department_id == department.department_id]
        departments_payload.append(
            {
                "department_id": department.department_id,
                "department_name": department.department_name,
                "headcount": len(department_users),
                "roles": sorted({roles[user.role_id].role_name for user in department_users if user.role_id in roles}),
            }
        )
    return {
        "company_id": company_id,
        "departments": departments_payload,
        "employees": [_serialize_user(user, departments, roles, users_by_id.get(user.reports_to or 0)) for user in users],
        "approval_chains": approval_chains(db, company_id),
        "supported_departments": DEFAULT_DEPARTMENTS,
    }


def create_hierarchy_node(db: Session, payload: HierarchyCreate) -> User:
    department = _get_or_create_department(db, payload.company_id, payload.department_name)
    role = _get_or_create_role(
        db,
        payload.company_id,
        payload.role_name,
        department.department_id,
        payload.role_code,
        payload.level,
        payload.approval_level,
    )
    _replace_role_permissions(db, role, payload.permissions, payload.approval_rights)
    user = User(
        company_id=payload.company_id,
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        department_id=department.department_id,
        role_id=role.role_id,
        reports_to=payload.reports_to,
        level=payload.level,
        approval_level=payload.approval_level,
        status="active",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_hierarchy_node(db: Session, payload: HierarchyUpdate) -> User | None:
    user = db.get(User, payload.user_id)
    if not user:
        return None
    if payload.department_name and user.company_id:
        department = _get_or_create_department(db, user.company_id, payload.department_name)
        user.department_id = department.department_id
    elif payload.department_id is not None:
        user.department_id = payload.department_id
    if payload.role_name and user.company_id:
        role = _get_or_create_role(
            db,
            user.company_id,
            payload.role_name,
            user.department_id,
            payload.role_code,
            payload.level or user.level,
            payload.approval_level or user.approval_level,
        )
        _replace_role_permissions(db, role, payload.permissions or [], payload.approval_rights or [])
        user.role_id = role.role_id
    elif payload.role_id is not None:
        user.role_id = payload.role_id
    if payload.reports_to is not None:
        user.reports_to = payload.reports_to
    if payload.level is not None:
        user.level = payload.level
    if payload.approval_level is not None:
        user.approval_level = payload.approval_level
    db.commit()
    db.refresh(user)
    return user


def org_chart(db: Session, company_id: int) -> dict:
    users = list(db.scalars(select(User).where(User.company_id == company_id).order_by(User.level, User.full_name)))
    departments = {department.department_id: department for department in db.scalars(select(Department).where(Department.company_id == company_id))}
    roles = {role.role_id: role for role in db.scalars(select(Role).where(Role.company_id == company_id))}
    children: dict[int | None, list[User]] = defaultdict(list)
    for user in users:
        children[user.reports_to].append(user)

    def node(user: User) -> dict:
        serialized = _serialize_user(user, departments, roles)
        serialized["subordinates"] = [node(child) for child in children.get(user.user_id, [])]
        serialized["subordinate_count"] = len(serialized["subordinates"])
        return serialized

    roots = [node(user) for user in children.get(None, [])]
    return {"company_id": company_id, "roots": roots, "total_users": len(users)}


def approval_chains(db: Session, company_id: int) -> dict:
    roles = list(db.scalars(select(Role).where(Role.company_id == company_id).order_by(Role.approval_level, Role.level)))
    chains = {}
    for workflow, default_chain in APPROVAL_CHAINS.items():
        allowed_codes = APPROVAL_ROLE_CODES[workflow]
        keywords = APPROVAL_ROLE_KEYWORDS[workflow]
        matching = [
            {
                "role_id": role.role_id,
                "role": role.role_name,
                "role_code": role.role_code,
                "approval_level": role.approval_level,
            }
            for role in roles
            if role.role_code in allowed_codes or any(keyword in role.role_name.lower() for keyword in keywords)
        ]
        chains[workflow] = matching or [{"role": role_name, "role_code": None, "approval_level": index + 1} for index, role_name in enumerate(default_chain)]
    return chains
