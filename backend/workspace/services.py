from __future__ import annotations

from sqlalchemy.orm import Session

from backend.database.models import Company, User
from backend.roles.services import get_workspace_routing


def workspace_config(db: Session, user: User) -> dict:
    routing = get_workspace_routing(db, user.user_id)
    company = db.get(Company, user.company_id) if user.company_id else None
    return {
        "success": True,
        "dashboard_type": routing["dashboard_type"],
        "sidebar_items": routing["sidebar_items"],
        "permissions": routing["permissions"],
        "access_levels": routing["access_levels"],
        "workspace": routing["workspace"],
        "role_code": routing.get("role_code"),
        "department": routing.get("department"),
        "user": user,
        "company": company,
    }

