from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.agents import services
from backend.auth.dependencies import current_user_from_header, require_permissions, require_same_company
from backend.database.session import get_db
from backend.utils.schemas import AgentRunRequest, AgentStatusUpdate


router = APIRouter(prefix="/agents", tags=["agents"])
agent_router = APIRouter(prefix="/agent", tags=["agents"])


@router.get("")
def list_agents(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_agents(db, company_id)


@router.get("/monitoring")
def monitoring(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    require_same_company(user, company_id)
    return services.monitoring_dashboard(db, company_id)


@router.post("/run")
def run_agent_v2(payload: AgentRunRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    require_same_company(user, payload.company_id)
    try:
        return services.run_agent(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/status")
def update_agent_status_v2(payload: AgentStatusUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    return _update_agent_status(payload, db)


@router.get("/command-center/{company_id}")
def command_center(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    require_same_company(user, company_id)
    return services.command_center(db, company_id)


@router.get("/workflow/{company_id}")
def workflow_snapshot(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    require_same_company(user, company_id)
    return services.workflow_snapshot(db, company_id)


@router.post("/run-all/{company_id}")
def run_all_agents(company_id: int, triggered_by: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    require_same_company(user, company_id)
    return services.run_all_agents(db, company_id, triggered_by)


@router.get("/{agent_id}")
def get_agent_v2(agent_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    agent = services.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    require_same_company(user, agent.company_id)
    return agent


@router.patch("/{agent_id}/status")
def update_agent_status_legacy(agent_id: int, status: str, health: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    return _update_agent_status(AgentStatusUpdate(agent_id=agent_id, status=status, health=health), db)


@agent_router.get("/{agent_id}")
def get_agent(agent_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    agent = services.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    require_same_company(user, agent.company_id)
    return agent


@agent_router.post("/run")
def run_agent(payload: AgentRunRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    require_same_company(user, payload.company_id)
    try:
        return services.run_agent(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@agent_router.patch("/status")
def update_agent_status(payload: AgentStatusUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_agents", "full_company_access"])
    return _update_agent_status(payload, db)


def _update_agent_status(payload: AgentStatusUpdate, db: Session) -> object:
    try:
        agent = services.update_agent_status(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent
