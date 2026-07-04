from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import Department, Permission, Role, User
from backend.utils.ids import generate_role_code


PERMISSION_ALIASES = {
    "manage_company": "full_company_access",
    "agent_monitoring": "manage_agents",
    "view_all_finance": "view_company_data",
    "approve": "view_company_data",
    "approve_payouts": "manage_payroll",
    "manage_attendance": "view_attendance",
    "personal_access_only": "view_own_profile",
    "view_team": "view_team_performance",
    "approve_work": "assign_tasks",
}

ROLE_PERMISSION_DEFAULTS = {
    "CEO": ["full_company_access", "view_company_data", "view_employees", "manage_employees", "assign_tasks", "approve_leaves", "manage_payroll", "view_reports", "manage_agents"],
    "OWN": ["full_company_access", "view_company_data", "view_employees", "manage_employees", "assign_tasks", "approve_leaves", "manage_payroll", "view_reports", "manage_agents"],
    "FND": ["full_company_access", "view_company_data", "view_employees", "manage_employees", "assign_tasks", "approve_leaves", "manage_payroll", "view_reports", "manage_agents"],
    "CFO": ["view_company_data", "manage_payroll", "view_reports"],
    "CTO": ["view_company_data", "view_reports", "manage_agents"],
    "HR": ["view_employees", "manage_employees", "assign_tasks", "approve_leaves", "manage_payroll", "view_attendance", "view_meetings", "manage_hiring"],
    "MGR": ["assign_tasks", "view_team_performance", "view_reports"],
    "TL": ["assign_tasks", "view_team_performance"],
    "EMP": ["view_own_profile", "view_own_tasks", "view_own_attendance", "view_own_salary", "view_own_leaves"],
    "INT": ["view_own_profile", "view_own_tasks", "view_own_attendance", "view_own_leaves"],
}

DEPARTMENT_PREDEFINED_ROLES = {
    "Executive": [("CEO", "CEO"), ("Owner", "OWN"), ("Founder", "FND"), ("COO", "COO"), ("CFO", "CFO"), ("CTO", "CTO")],
    "HR": [("HR Manager", "HR"), ("Recruiter", "REC"), ("HR Specialist", "HRS")],
    "Finance": [("Finance Manager", "MGR"), ("Accountant", "ACT"), ("Finance Analyst", "FIN")],
    "Technology": [("Tech Lead", "TL"), ("Software Engineer", "EMP"), ("QA Engineer", "EMP"), ("DevOps Engineer", "EMP"), ("AI Engineer", "EMP")],
    "Product": [("Product Manager", "MGR"), ("Product Owner", "TL")],
    "Design": [("UI/UX Designer", "EMP"), ("Art Director", "TL")],
    "Sales": [("Sales Manager", "MGR"), ("Sales Representative", "EMP"), ("Account Executive", "EMP")],
    "Marketing": [("Marketing Manager", "MGR"), ("Social Media Manager", "EMP"), ("SEO Specialist", "EMP")],
    "Operations": [("Operations Manager", "MGR"), ("Operations Assistant", "EMP")],
    "Manufacturing": [("Plant Manager", "MGR"), ("Production Supervisor", "TL"), ("Assembly Technician", "EMP")],
    "Retail": [("Store Manager", "MGR"), ("Sales Associate", "EMP"), ("Cashier", "EMP")],
    "Cafe": [("Cafe Manager", "MGR"), ("Barista", "EMP"), ("Waiter", "EMP")],
    "Hotel": [("Hotel Manager", "MGR"), ("Front Desk Agent", "EMP"), ("Housekeeper", "EMP")],
    "Healthcare": [("Chief Medical Officer", "MGR"), ("Doctor", "EMP"), ("Nurse", "EMP")],
    "Education": [("Principal", "MGR"), ("Teacher", "EMP"), ("Registrar", "EMP")]
}


def get_predefined_departments_and_roles() -> dict:
    return DEPARTMENT_PREDEFINED_ROLES


SIDEBAR_BY_DASHBOARD = {
    "ceo": ["dashboard", "tasks", "finance", "reports", "employees", "security", "notifications", "ai", "agents", "settings"],
    "cfo": ["dashboard", "finance", "payroll", "reports", "notifications"],
    "cto": ["dashboard", "tasks", "reports", "security", "ai", "agents", "notifications"],
    "hr": ["dashboard", "employees", "tasks", "attendance", "meetings", "leaves", "payroll", "hiring", "notifications"],
    "manager": ["dashboard", "team_tasks", "deadlines", "team_performance", "reports", "notifications"],
    "team_lead": ["dashboard", "team_tasks", "deadlines", "team_performance", "notifications"],
    "employee": ["dashboard", "my_profile", "my_tasks", "my_attendance", "my_salary", "my_leaves", "notifications"],
    "intern": ["dashboard", "my_profile", "my_tasks", "my_attendance", "my_leaves", "notifications"],
    "custom": ["dashboard", "tasks", "reports", "notifications"],
    "limited": ["notifications", "my_profile"],
}


def dashboard_for_role(role_name: str | None, role_code: str | None) -> str:
    code = (role_code or "").upper()
    name = (role_name or "").lower()
    if code in {"CEO", "OWN", "FND"} or any(token in name for token in ["ceo", "owner", "founder"]):
        return "ceo"
    if code == "CFO" or "finance" in name or "cfo" in name:
        return "cfo"
    if code == "CTO" or "cto" in name:
        return "cto"
    if code == "HR" or "hr" in name:
        return "hr"
    if code == "MGR" or "manager" in name or "supervisor" in name or "head" in name:
        return "manager"
    if code == "TL" or "team lead" in name:
        return "team_lead"
    if code == "INT" or "intern" in name:
        return "intern"
    if code == "EMP" or "employee" in name or "engineer" in name:
        return "employee"
    return "custom"


def normalize_permissions(role: Role | None, permissions: list[Permission]) -> list[str]:
    canonical = set()
    if role:
        canonical.update(ROLE_PERMISSION_DEFAULTS.get(role.role_code, []))
    for permission in permissions:
        canonical.add(PERMISSION_ALIASES.get(permission.permission_name, permission.permission_name))
    return sorted(canonical)


def create_role(db: Session, company_id: int, role_name: str, department_id: int | None = None, reports_to_role: int | None = None) -> Role:
    role = Role(company_id=company_id, department_id=department_id, role_name=role_name, role_code=generate_role_code(role_name), reports_to_role=reports_to_role, level=1, approval_level=1)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def add_permission(db: Session, role_id: int, permission_name: str, access_level: str = "view") -> Permission:
    permission = Permission(role_id=role_id, permission_name=permission_name, access_level=access_level)
    db.add(permission)
    db.commit()
    db.refresh(permission)
    return permission


def create_custom_role(
    db: Session,
    company_id: int,
    role_name: str,
    department_id: int | None = None,
    role_code: str | None = None,
    permissions: list[str] | None = None,
    reports_to_role: int | None = None,
) -> Role:
    role = Role(
        company_id=company_id,
        department_id=department_id,
        role_name=role_name,
        role_code=role_code or generate_role_code(role_name),
        reports_to_role=reports_to_role,
    )
    db.add(role)
    db.flush()
    for permission_name in permissions or ROLE_PERMISSION_DEFAULTS.get(role.role_code, ROLE_PERMISSION_DEFAULTS["EMP"]):
        db.add(Permission(role_id=role.role_id, permission_name=permission_name, access_level="view"))
    db.commit()
    db.refresh(role)
    return role


def get_workspace_routing(db: Session, user_id: int) -> dict:
    user = db.get(User, user_id)
    if not user or not user.role_id or user.status in {"pending", "blocked"}:
        return {"dashboard_type": "limited", "workspace": "limited", "sidebar_items": SIDEBAR_BY_DASHBOARD["limited"], "permissions": [], "access_levels": {}}
    role = db.get(Role, user.role_id)
    permissions = list(db.scalars(select(Permission).where(Permission.role_id == user.role_id)))
    dashboard_type = dashboard_for_role(role.role_name if role else None, role.role_code if role else None)
    canonical_permissions = normalize_permissions(role, permissions)
    department = db.get(Department, user.department_id) if user.department_id else None
    return {
        "workspace": role.role_name if role else "limited",
        "dashboard_type": dashboard_type,
        "role_code": role.role_code if role else None,
        "department": department.department_name if department else None,
        "sidebar_items": SIDEBAR_BY_DASHBOARD.get(dashboard_type, SIDEBAR_BY_DASHBOARD["custom"]),
        "permissions": canonical_permissions,
        "access_levels": {permission: "admin" if permission == "full_company_access" else "view" for permission in canonical_permissions},
    }
