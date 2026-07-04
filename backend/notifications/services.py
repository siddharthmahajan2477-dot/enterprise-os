from __future__ import annotations

from collections import Counter
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import Notification, User
from backend.roles.services import get_workspace_routing


NOTIFICATION_TYPES = {"task", "hr", "finance", "security", "agent", "system", "meeting", "info", "success", "warning", "critical"}
PRIORITIES = {"low", "medium", "high", "critical"}
STATUSES = {"unread", "read", "archived"}
DELIVERY_CHANNELS = {"in_app", "email", "sms", "push"}
TAB_TO_TYPE = {
    "tasks": "task",
    "meetings": "meeting",
    "finance": "finance",
    "hr": "hr",
    "security": "security",
    "agents": "agent",
    "system": "system",
}
TYPE_PRIORITY_DEFAULTS = {
    "critical": "critical",
    "security": "critical",
    "warning": "high",
    "finance": "high",
    "hr": "medium",
    "task": "medium",
    "meeting": "medium",
    "agent": "high",
    "success": "low",
    "system": "medium",
    "info": "low",
}


def _normalize_type(notification_type: str) -> str:
    normalized = notification_type.lower()
    if normalized == "tasks":
        return "task"
    if normalized == "meetings":
        return "meeting"
    if normalized in {"alert", "alerts"}:
        return "system"
    return normalized if normalized in NOTIFICATION_TYPES else "info"


def _normalize_priority(priority: str | None, notification_type: str) -> str:
    if priority and priority.lower() in PRIORITIES:
        return priority.lower()
    return TYPE_PRIORITY_DEFAULTS.get(notification_type, "medium")


def _normalize_channel(channel: str) -> str:
    normalized = channel.lower()
    return normalized if normalized in DELIVERY_CHANNELS else "in_app"


def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    notification_type: str = "info",
    priority: str | None = None,
    channel: str = "in_app",
) -> Notification:
    normalized_type = _normalize_type(notification_type)
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=normalized_type,
        priority=_normalize_priority(priority, normalized_type),
        channel=_normalize_channel(channel),
        status="unread",
    )
    db.add(notification)
    db.flush()
    return notification


def create_many(
    db: Session,
    user_ids: Iterable[int],
    title: str,
    message: str,
    notification_type: str = "info",
    priority: str | None = None,
) -> list[Notification]:
    return [create_notification(db, user_id, title, message, notification_type, priority) for user_id in user_ids]


def users_for_role_alert(db: Session, company_id: int, audience: str) -> list[User]:
    users = list(db.scalars(select(User).where(User.company_id == company_id)))
    audience = audience.lower()
    selected: list[User] = []
    for user in users:
        routing = get_workspace_routing(db, user.user_id)
        dashboard = routing.get("dashboard_type")
        if audience == "ceo" and dashboard == "ceo":
            selected.append(user)
        elif audience == "hr" and dashboard == "hr":
            selected.append(user)
        elif audience == "manager" and dashboard in {"manager", "team_lead"}:
            selected.append(user)
        elif audience == "employee" and dashboard in {"employee", "intern"}:
            selected.append(user)
        elif audience == "security" and ("full_company_access" in routing.get("permissions", []) or "security" in (routing.get("workspace") or "").lower()):
            selected.append(user)
    return selected


def broadcast_role_alert(
    db: Session,
    company_id: int,
    audience: str,
    title: str,
    message: str,
    notification_type: str = "system",
    priority: str | None = None,
) -> list[Notification]:
    users = users_for_role_alert(db, company_id, audience)
    return create_many(db, [user.user_id for user in users], title, message, notification_type, priority)


def list_notifications(
    db: Session,
    user_id: int,
    status: str | None = None,
    notification_type: str | None = None,
    priority: str | None = None,
    tab: str | None = None,
    include_archived: bool = False,
    limit: int = 100,
) -> list[Notification]:
    if tab == "unread":
        status = "unread"
    elif tab == "critical":
        priority = "critical"
    elif tab in TAB_TO_TYPE:
        notification_type = TAB_TO_TYPE[tab]

    query = select(Notification).where(Notification.user_id == user_id)
    if status:
        query = query.where(Notification.status == status.lower())
    elif not include_archived:
        query = query.where(Notification.status != "archived")
    if notification_type:
        query = query.where(Notification.type == _normalize_type(notification_type))
    if priority:
        query = query.where(Notification.priority == priority.lower())
    return list(db.scalars(query.order_by(Notification.created_at.desc()).limit(min(limit, 500))))


def get_notification(db: Session, notification_id: int) -> Notification | None:
    return db.get(Notification, notification_id)


def notification_belongs_to(notification: Notification | None, user_id: int) -> bool:
    return bool(notification and notification.user_id == user_id)


def mark_read(db: Session, notification_id: int) -> Notification | None:
    notification = db.get(Notification, notification_id)
    if not notification:
        return None
    notification.status = "read"
    db.commit()
    db.refresh(notification)
    return notification


def mark_many_read(db: Session, user_id: int, notification_ids: list[int] | None = None) -> list[Notification]:
    notifications = list_notifications(db, user_id, status="unread", include_archived=True, limit=500)
    if notification_ids:
        ids = set(notification_ids)
        notifications = [notification for notification in notifications if notification.notification_id in ids]
    for notification in notifications:
        notification.status = "read"
    db.commit()
    for notification in notifications:
        db.refresh(notification)
    return notifications


def archive_notification(db: Session, notification_id: int) -> Notification | None:
    notification = db.get(Notification, notification_id)
    if not notification:
        return None
    notification.status = "archived"
    db.commit()
    db.refresh(notification)
    return notification


def delete_notification(db: Session, notification_id: int) -> bool:
    notification = db.get(Notification, notification_id)
    if not notification:
        return False
    db.delete(notification)
    db.commit()
    return True


def notification_center_summary(db: Session, user_id: int) -> dict:
    notifications = list_notifications(db, user_id, include_archived=True, limit=500)
    by_status = Counter(notification.status for notification in notifications)
    by_type = Counter(notification.type for notification in notifications)
    by_priority = Counter(notification.priority for notification in notifications)
    return {
        "total": len(notifications),
        "unread": by_status.get("unread", 0),
        "read": by_status.get("read", 0),
        "archived": by_status.get("archived", 0),
        "critical": by_priority.get("critical", 0),
        "by_type": dict(by_type),
        "by_priority": dict(by_priority),
        "channels": ["in_app"],
        "future_channels": ["email", "sms", "push"],
    }
