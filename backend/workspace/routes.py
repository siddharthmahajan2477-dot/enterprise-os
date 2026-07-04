from __future__ import annotations

from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header
from backend.database.session import get_db
from backend.workspace import services


router = APIRouter(prefix="/workspace", tags=["workspace"])


@router.get("/config")
def get_workspace_config(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    return services.workspace_config(db, user)

