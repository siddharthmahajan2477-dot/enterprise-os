from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, unauthorized
from backend.database.session import get_db
from backend.notifications import services


router = APIRouter(tags=["notifications"])


def _resolve_user_id(db: Session, authorization: str | None, user_id: int | None) -> int:
    if authorization:
        user = current_user_from_header(db, authorization)
        if user_id is not None and user_id != user.user_id:
            raise unauthorized()
        return user.user_id
    if user_id is None:
        raise unauthorized()
    return user_id


def _require_owner(notification, user_id: int) -> None:
    if not services.notification_belongs_to(notification, user_id):
        raise unauthorized()


@router.get("/notifications")
def list_notifications(
    user_id: int | None = None,
    status: str | None = None,
    notification_type: str | None = None,
    priority: str | None = None,
    tab: str | None = None,
    include_archived: bool = False,
    limit: int = 100,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    resolved_user_id = _resolve_user_id(db, authorization, user_id)
    return {
        "summary": services.notification_center_summary(db, resolved_user_id),
        "notifications": services.list_notifications(db, resolved_user_id, status, notification_type, priority, tab, include_archived, limit),
        "tabs": ["all", "unread", "critical", "tasks", "meetings", "finance", "hr", "security", "agents", "system"],
    }


@router.get("/notifications/{notification_id}")
def get_notification(notification_id: int, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    resolved_user_id = _resolve_user_id(db, authorization, user_id)
    notification = services.get_notification(db, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    _require_owner(notification, resolved_user_id)
    return notification


@router.patch("/notifications/read")
def mark_notifications_read(notification_ids: list[int] | None = None, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    resolved_user_id = _resolve_user_id(db, authorization, user_id)
    return services.mark_many_read(db, resolved_user_id, notification_ids)


@router.patch("/notifications/{notification_id}/read")
def mark_read(notification_id: int, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    resolved_user_id = _resolve_user_id(db, authorization, user_id)
    notification = services.get_notification(db, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    _require_owner(notification, resolved_user_id)
    return services.mark_read(db, notification_id)


@router.patch("/notifications/archive")
def archive_notification(notification_id: int, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    resolved_user_id = _resolve_user_id(db, authorization, user_id)
    notification = services.get_notification(db, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    _require_owner(notification, resolved_user_id)
    return services.archive_notification(db, notification_id)


@router.delete("/notifications/{notification_id}")
def delete_notification(notification_id: int, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    resolved_user_id = _resolve_user_id(db, authorization, user_id)
    notification = services.get_notification(db, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    _require_owner(notification, resolved_user_id)
    services.delete_notification(db, notification_id)
    return {"message": "Notification deleted"}


@router.patch("/notification/read")
def mark_read_alias(notification_id: int, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    return mark_read(notification_id, user_id, authorization, db)


@router.delete("/notification")
def delete_notification_alias(notification_id: int, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    return delete_notification(notification_id, user_id, authorization, db)
