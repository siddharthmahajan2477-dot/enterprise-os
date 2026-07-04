from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_same_company, unauthorized
from backend.command import services
from backend.database.session import get_db
from backend.utils.schemas import CommandQueryRequest, CommandWorkflowRun


command_router = APIRouter(prefix="/command", tags=["command-center"])
insights_router = APIRouter(prefix="/insights", tags=["command-center"])


@command_router.get("")
def command_center(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    return services.command_center_home(db, company_id, user)


@command_router.post("/query")
def command_query(payload: CommandQueryRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    try:
        return services.query_command(db, user, payload)
    except PermissionError:
        raise unauthorized()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@command_router.post("/workflow/run")
def command_workflow_run(payload: CommandWorkflowRun, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    try:
        return services.run_workflow(db, user, payload)
    except PermissionError:
        raise unauthorized()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@insights_router.get("")
def get_insights(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    return services.insights(db, company_id, user)
