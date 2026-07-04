from __future__ import annotations

import json
from collections import Counter
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import AuditLog, Permission, Role, User
from backend.roles.services import get_workspace_routing


SECURITY_ACTIONS = {"failed_login", "unauthorized_access", "access_denied", "suspicious_activity"}
SENSITIVE_MODULES = {"auth", "security", "finance", "payroll", "roles", "company"}


def create_audit_log(
    db: Session,
    action: str,
    module: str = "system",
    status: str = "success",
    company_id: int | None = None,
    user_id: int | None = None,
    ip_address: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> AuditLog:
    log = AuditLog(
        company_id=company_id,
        user_id=user_id,
        action=action,
        module=module,
        status=status,
        ip_address=ip_address,
        metadata_json=json.dumps(metadata or {}),
    )
    db.add(log)
    db.flush()
    return log


def commit_audit_log(db: Session, *args, **kwargs) -> AuditLog:
    log = create_audit_log(db, *args, **kwargs)
    db.commit()
    db.refresh(log)
    return log


def security_access(db: Session, user: User) -> dict:
    routing = get_workspace_routing(db, user.user_id)
    role_name = (routing.get("workspace") or "").lower()
    role_code = (routing.get("role_code") or "").upper()
    permissions = set(routing.get("permissions", []))
    can_view_security = (
        routing.get("dashboard_type") == "ceo"
        or role_code in {"ADM", "SEC"}
        or "admin" in role_name
        or "security" in role_name
        or "full_company_access" in permissions
        or "manage_security" in permissions
    )
    return {"allowed": can_view_security, "routing": routing}


def list_audit_logs(
    db: Session,
    company_id: int | None = None,
    user_id: int | None = None,
    module: str | None = None,
    status: str | None = None,
    limit: int = 100,
) -> list[AuditLog]:
    query = select(AuditLog)
    if company_id is not None:
        query = query.where(AuditLog.company_id == company_id)
    if user_id is not None:
        query = query.where(AuditLog.user_id == user_id)
    if module:
        query = query.where(AuditLog.module == module)
    if status:
        query = query.where(AuditLog.status == status)
    return list(db.scalars(query.order_by(AuditLog.timestamp.desc()).limit(min(limit, 500))))


def get_audit_log(db: Session, log_id: int) -> AuditLog | None:
    return db.get(AuditLog, log_id)


def _metadata(log: AuditLog) -> dict:
    if not log.metadata_json:
        return {}
    try:
        return json.loads(log.metadata_json)
    except json.JSONDecodeError:
        return {"raw": log.metadata_json}


def _risk_score(failed_logins: int, unauthorized: int, sensitive_failures: int, active_alerts: int) -> int:
    raw = failed_logins * 6 + unauthorized * 12 + sensitive_failures * 14 + active_alerts * 8
    return max(0, min(raw, 100))


def security_alerts(db: Session, company_id: int) -> list[dict[str, Any]]:
    logs = list_audit_logs(db, company_id=company_id, limit=500)
    failed_logins = [log for log in logs if log.action == "failed_login"]
    unauthorized = [log for log in logs if log.action in {"unauthorized_access", "access_denied"}]
    sensitive_failures = [log for log in logs if log.module in SENSITIVE_MODULES and log.status in {"failed", "denied"}]
    alerts: list[dict[str, Any]] = []

    failed_by_identity = Counter((_metadata(log).get("email") or log.ip_address or "unknown") for log in failed_logins)
    for identity, count in failed_by_identity.items():
        if count >= 3:
            alerts.append(
                {
                    "type": "failed_login_attempts",
                    "severity": "critical" if count >= 5 else "warning",
                    "message": f"{count} failed login attempts detected for {identity}.",
                    "module": "auth",
                    "count": count,
                }
            )

    if unauthorized:
        alerts.append(
            {
                "type": "unauthorized_access",
                "severity": "critical" if len(unauthorized) >= 5 else "warning",
                "message": f"{len(unauthorized)} unauthorized access events detected.",
                "module": "access_control",
                "count": len(unauthorized),
            }
        )

    payroll_access = [log for log in unauthorized if log.module == "payroll"]
    if payroll_access:
        alerts.append(
            {
                "type": "unauthorized_payroll_access",
                "severity": "critical",
                "message": "Unauthorized payroll access attempt detected.",
                "module": "payroll",
                "count": len(payroll_access),
            }
        )

    finance_failures = [log for log in sensitive_failures if log.module == "finance"]
    if finance_failures:
        alerts.append(
            {
                "type": "suspicious_finance_activity",
                "severity": "warning",
                "message": f"{len(finance_failures)} failed or denied finance actions detected.",
                "module": "finance",
                "count": len(finance_failures),
            }
        )

    return alerts


def access_control_summary(db: Session, company_id: int) -> dict[str, Any]:
    users = list(db.scalars(select(User).where(User.company_id == company_id)))
    roles = list(db.scalars(select(Role).where(Role.company_id == company_id)))
    role_ids = [role.role_id for role in roles]
    permissions = list(db.scalars(select(Permission).where(Permission.role_id.in_(role_ids)))) if role_ids else []
    workspaces = Counter()
    for user in users:
        routing = get_workspace_routing(db, user.user_id)
        workspaces[routing.get("dashboard_type", "limited")] += 1
    return {
        "users": len(users),
        "roles": len(roles),
        "permissions": len(permissions),
        "workspace_distribution": dict(workspaces),
        "personal_access_users": workspaces.get("employee", 0) + workspaces.get("intern", 0),
    }


def security_overview(db: Session, company_id: int) -> dict[str, Any]:
    logs = list_audit_logs(db, company_id=company_id, limit=500)
    alerts = security_alerts(db, company_id)
    users = list(db.scalars(select(User).where(User.company_id == company_id)))
    failed_logins = sum(1 for log in logs if log.action == "failed_login")
    unauthorized = sum(1 for log in logs if log.action in {"unauthorized_access", "access_denied"})
    suspicious = sum(1 for log in logs if log.action in SECURITY_ACTIONS or log.status in {"failed", "denied"})
    sensitive_failures = sum(1 for log in logs if log.module in SENSITIVE_MODULES and log.status in {"failed", "denied"})
    risk_score = _risk_score(failed_logins, unauthorized, sensitive_failures, len(alerts))
    health = max(0, 100 - risk_score)
    return {
        "company_id": company_id,
        "access_control": access_control_summary(db, company_id),
        "activity": {
            "active_users": sum(1 for user in users if user.session_token),
            "failed_logins": failed_logins,
            "suspicious_actions": suspicious,
            "recent_events": len(logs),
        },
        "monitoring": {
            "system_health": health,
            "risk_score": risk_score,
            "threat_count": failed_logins + unauthorized + sensitive_failures,
            "active_alerts": len(alerts),
        },
        "compliance": {
            "security_health": "healthy" if health >= 80 else "review_required" if health >= 60 else "high_risk",
            "access_compliance": "tracked",
            "audit_readiness": "ready" if logs else "needs_activity",
            "audit_log_count": len(logs),
        },
        "alerts": alerts[:10],
    }
