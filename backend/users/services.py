from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import User
from backend.utils.crud import list_records


def list_users(db: Session, company_id: int | None = None) -> list[User]:
    if company_id is None:
        return list_records(db, User)
    return list(db.scalars(select(User).where(User.company_id == company_id).order_by(User.full_name)))


def get_profile(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def get_hierarchy(db: Session, company_id: int) -> list[User]:
    return list(db.scalars(select(User).where(User.company_id == company_id).order_by(User.reports_to, User.full_name)))

