from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_permissions, require_same_company
from backend.database.models import Workflow
from backend.database.session import get_db
from backend.tasks import services
from backend.utils.schemas import TaskCommentCreate, TaskCreate, TaskStatusUpdate, TaskUpdate, WorkflowCreate, WorkflowUpdate


router = APIRouter(tags=["tasks"])


@router.post("/task/create")
@router.post("/tasks/create")
@router.post("/tasks")
def assign_task(payload: TaskCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["assign_tasks", "full_company_access"])
    require_same_company(user, payload.company_id)
    try:
        return services.assign_task(db, payload)
    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error


@router.get("/tasks")
def list_tasks(
    company_id: int,
    assigned_to: int | None = None,
    status: str | None = None,
    dashboard: str | None = None,
    manager_id: int | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    if assigned_to and assigned_to != user.user_id:
        require_permissions(db, user, ["assign_tasks", "full_company_access", "view_team_performance"])
    return services.list_tasks(db, company_id, assigned_to, status, dashboard, manager_id)


@router.get("/task/dashboard")
def task_dashboard(company_id: int, role: str, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    return services.task_dashboard(db, company_id, role, user_id)


@router.get("/task/{task_id}")
@router.get("/tasks/{task_id}")
def get_task(task_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    task = services.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    require_same_company(user, task.company_id)
    if task.assigned_to != user.user_id and task.assigned_by != user.user_id:
        require_permissions(db, user, ["assign_tasks", "full_company_access", "view_team_performance"])
    return task


@router.patch("/task/update")
@router.patch("/tasks/update")
@router.patch("/tasks/{task_id}")
def update_task(task_id: int, changed_by: int, payload: TaskUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    existing = services.get_task(db, task_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Task not found")
    require_same_company(user, existing.company_id)
    if existing.assigned_by != user.user_id:
        require_permissions(db, user, ["assign_tasks", "full_company_access"])
    task = services.update_task(db, task_id, payload, changed_by)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/task/status")
@router.patch("/tasks/status")
@router.patch("/tasks/{task_id}/status")
def update_task_status(task_id: int, payload: TaskStatusUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    existing = services.get_task(db, task_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Task not found")
    require_same_company(user, existing.company_id)
    if existing.assigned_to != user.user_id and existing.assigned_by != user.user_id:
        require_permissions(db, user, ["assign_tasks", "full_company_access", "view_team_performance"])
    try:
        task = services.update_task_status(db, task_id, payload)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/task/{task_id}/comments")
def add_comment(task_id: int, payload: TaskCommentCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    task = services.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    require_same_company(user, task.company_id)
    comment = services.add_comment(db, task_id, payload)
    if not comment:
        raise HTTPException(status_code=404, detail="Task not found")
    return comment


@router.get("/task/{task_id}/history")
def get_history(task_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    task = services.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    require_same_company(user, task.company_id)
    return services.get_history(db, task_id)


@router.delete("/task")
@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    task = services.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    require_same_company(user, task.company_id)
    require_permissions(db, user, ["assign_tasks", "full_company_access"])
    if not services.delete_task(db, task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted"}


@router.get("/workflows")
def list_workflows(company_id: int, status: str | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    require_permissions(db, user, ["assign_tasks", "manage_employees", "full_company_access"])
    return services.list_workflows(db, company_id, status)


@router.post("/workflow/create")
def create_workflow(payload: WorkflowCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    require_permissions(db, user, ["assign_tasks", "manage_employees", "full_company_access"])
    return services.create_workflow(db, payload)


@router.patch("/workflow/update")
def update_workflow(payload: WorkflowUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    existing = db.get(Workflow, payload.workflow_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Workflow not found")
    require_same_company(user, existing.company_id)
    require_permissions(db, user, ["assign_tasks", "manage_employees", "full_company_access"])
    workflow = services.update_workflow(db, payload)
    return workflow


@router.post("/workflow/run")
def run_workflow(company_id: int, trigger_event: str, payload: dict | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    require_permissions(db, user, ["assign_tasks", "manage_employees", "full_company_access"])
    return services.run_workflow_automation(db, company_id, trigger_event, payload or {})
