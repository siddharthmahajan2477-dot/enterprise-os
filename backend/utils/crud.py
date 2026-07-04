from __future__ import annotations

from typing import Any, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.session import Base


ModelT = TypeVar("ModelT", bound=Base)


def list_records(db: Session, model: type[ModelT], limit: int = 100, offset: int = 0) -> list[ModelT]:
    return list(db.scalars(select(model).offset(offset).limit(limit)))


def get_record(db: Session, model: type[ModelT], pk_name: str, pk_value: int) -> ModelT | None:
    return db.scalar(select(model).where(getattr(model, pk_name) == pk_value))


def create_record(db: Session, model: type[ModelT], payload: dict[str, Any]) -> ModelT:
    record = model(**payload)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_record(record: ModelT, payload: dict[str, Any], db: Session) -> ModelT:
    for key, value in payload.items():
        if value is not None and hasattr(record, key):
            setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return record

