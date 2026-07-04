from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database.models import Attendance, Candidate, Leave, Role, Task, TaskComment, TaskHistory, User, Workflow
from backend.notifications.services import create_notification
from backend.utils.schemas import TaskCommentCreate, TaskCreate, TaskStatusUpdate, TaskUpdate, WorkflowCreate, WorkflowUpdate


TASK_CREATORS = {"CEO", "Manager", "Team Lead", "HR", "Owner", "Founder", "HR Manager", "Cafe Manager"}
TASK_STATUSES = {"pending", "assigned", "accepted", "in_progress", "blocked", "review", "under_review", "completed", "approved", "rejected", "delayed", "overdue"}
TASK_PRIORITIES = {"low", "medium", "high", "urgent", "critical"}
STATUS_ALIASES = {"review": "under_review", "blocked": "delayed", "pending": "assigned"}
TASK_TRANSITIONS = {
    "pending": {"assigned", "accepted", "in_progress", "blocked", "overdue"},
    "assigned": {"accepted", "in_progress", "rejected", "blocked", "delayed", "overdue"},
    "accepted": {"in_progress", "rejected", "blocked", "delayed", "overdue"},
    "in_progress": {"review", "under_review", "completed", "blocked", "delayed", "overdue"},
    "blocked": {"in_progress", "review", "under_review", "overdue"},
    "under_review": {"completed", "approved", "rejected", "in_progress"},
    "review": {"completed", "approved", "rejected", "in_progress"},
    "completed": {"approved", "rejected"},
    "approved": set(),
    "rejected": {"assigned", "in_progress"},
    "delayed": {"in_progress", "under_review", "overdue"},
    "overdue": {"in_progress", "under_review", "completed"},
}


def _role_name(db: Session, user_id: int) -> str | None:
    user = db.get(User, user_id)
    if not user or not user.role_id:
        return None
    role = db.get(Role, user.role_id)
    return role.role_name if role else None


def _can_create_task(db: Session, user_id: int) -> bool:
    role_name = _role_name(db, user_id)
    return bool(role_name and any(allowed in role_name for allowed in TASK_CREATORS))


def _write_history(db: Session, task_id: int, changed_by: int, event_type: str, old_status: str | None = None, new_status: str | None = None, metadata: str | None = None) -> None:
    db.add(TaskHistory(task_id=task_id, changed_by=changed_by, event_type=event_type, old_status=old_status, new_status=new_status, metadata_json=metadata))


def _now() -> str:
    return datetime.utcnow().isoformat(timespec="seconds")


def _now_dt() -> datetime:
    return datetime.utcnow()


def _normalize_status(status: str) -> str:
    normalized = status.strip().lower().replace(" ", "_")
    if normalized not in TASK_STATUSES:
        raise ValueError("Invalid task status")
    return normalized


def _normalize_priority(priority: str) -> str:
    normalized = priority.strip().lower()
    if normalized not in TASK_PRIORITIES:
        raise ValueError("Invalid task priority")
    return normalized


def _default_progress(status: str) -> int:
    return {
        "pending": 0,
        "assigned": 0,
        "accepted": 10,
        "in_progress": 50,
        "blocked": 50,
        "delayed": 50,
        "review": 85,
        "under_review": 85,
        "completed": 100,
        "approved": 100,
        "rejected": 75,
        "overdue": 60,
    }.get(status, 0)


def assign_task(db: Session, payload: TaskCreate) -> Task:
    if not _can_create_task(db, payload.assigned_by):
        raise PermissionError("Only CEO, Manager, Team Lead, or HR roles can create tasks")
    data = payload.model_dump()
    data["status"] = _normalize_status(payload.status)
    data["priority"] = _normalize_priority(payload.priority)
    data["progress"] = max(min(payload.progress or _default_progress(data["status"]), 100), 0)
    task = Task(**data)
    db.add(task)
    db.flush()
    _write_history(db, task.task_id, payload.assigned_by, "created", new_status=task.status, metadata=payload.title)
    create_notification(db, payload.assigned_to, "Task Assigned", payload.title, "task")
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: int) -> Task | None:
    return db.get(Task, task_id)


def list_tasks(
    db: Session,
    company_id: int,
    assigned_to: int | None = None,
    status: str | None = None,
    dashboard: str | None = None,
    manager_id: int | None = None,
) -> list[Task]:
    query = select(Task).where(Task.company_id == company_id)
    if assigned_to is not None:
        query = query.where(Task.assigned_to == assigned_to)
    if status:
        query = query.where(Task.status == _normalize_status(status))
    if dashboard == "employee" and assigned_to is not None:
        query = query.where(Task.assigned_to == assigned_to)
    if dashboard == "manager" and manager_id is not None:
        team_ids = [row[0] for row in db.execute(select(User.user_id).where(User.reports_to == manager_id))]
        query = query.where(Task.assigned_to.in_(team_ids or [-1]))
    return list(db.scalars(query.order_by(Task.created_at.desc())))


def task_dashboard(db: Session, company_id: int, role: str, user_id: int | None = None) -> dict:
    query = select(Task).where(Task.company_id == company_id)
    if role == "employee" and user_id:
        query = query.where(Task.assigned_to == user_id)
    elif role == "manager" and user_id:
        team_ids = [row[0] for row in db.execute(select(User.user_id).where(User.reports_to == user_id))]
        query = query.where(Task.assigned_to.in_(team_ids or [-1]))
    tasks = list(db.scalars(query))
    total = len(tasks)
    completed = len([task for task in tasks if task.status in {"completed", "approved"}])
    overdue = len([task for task in tasks if task.status == "overdue" or (task.deadline and task.deadline < date.today().isoformat() and task.status not in {"completed", "approved"})])
    return {
        "role": role,
        "total": total,
        "pending": len([task for task in tasks if task.status in {"pending", "assigned", "accepted", "in_progress", "review", "under_review"}]),
        "blocked": len([task for task in tasks if task.status in {"blocked", "delayed"}]),
        "completed": completed,
        "overdue": overdue,
        "productivity": round((completed / total) * 100, 2) if total else 0,
    }


def update_task(db: Session, task_id: int, payload: TaskUpdate, changed_by: int) -> Task | None:
    task = db.get(Task, task_id)
    if not task:
        return None
    for key, value in payload.model_dump(exclude_unset=True).items():
        if key == "priority" and value is not None:
            value = _normalize_priority(value)
        if key == "progress" and value is not None:
            value = max(min(value, 100), 0)
        setattr(task, key, value)
    task.updated_at = _now_dt()
    _write_history(db, task_id, changed_by, "updated", task.status, task.status)
    create_notification(db, task.assigned_to, "Task Updated", task.title, "task")
    db.commit()
    db.refresh(task)
    return task


def update_task_status(db: Session, task_id: int, payload: TaskStatusUpdate) -> Task | None:
    task = db.get(Task, task_id)
    if not task:
        return None
    new_status = _normalize_status(payload.status)
    if new_status not in TASK_TRANSITIONS.get(task.status, set()) and new_status != task.status:
        raise ValueError(f"Invalid transition from {task.status} to {new_status}")
    old_status = task.status
    task.status = new_status
    task.progress = max(min(payload.progress if payload.progress is not None else _default_progress(new_status), 100), 0)
    if payload.completion_notes:
        task.completion_notes = payload.completion_notes
    task.updated_at = _now_dt()
    _write_history(db, task_id, payload.changed_by, "status_changed", old_status, new_status, payload.comment)
    if payload.comment:
        db.add(TaskComment(task_id=task_id, user_id=payload.changed_by, comment=payload.comment))
    event_title = f"Task {new_status.replace('_', ' ').title()}"
    notification_type = "success" if new_status in {"completed", "approved"} else "warning" if new_status in {"rejected", "delayed", "overdue"} else "task"
    create_notification(db, task.assigned_by, event_title, task.title, notification_type)
    create_notification(db, task.assigned_to, event_title, task.title, notification_type)
    db.commit()
    db.refresh(task)
    return task


def add_comment(db: Session, task_id: int, payload: TaskCommentCreate) -> TaskComment | None:
    task = db.get(Task, task_id)
    if not task:
        return None
    comment = TaskComment(task_id=task_id, **payload.model_dump())
    db.add(comment)
    _write_history(db, task_id, payload.user_id, "commented", task.status, task.status)
    create_notification(db, task.assigned_by, "Task Comment Added", task.title, "task")
    db.commit()
    db.refresh(comment)
    return comment


def get_history(db: Session, task_id: int) -> list[TaskHistory]:
    return list(db.scalars(select(TaskHistory).where(TaskHistory.task_id == task_id).order_by(TaskHistory.created_at.desc())))


def delete_task(db: Session, task_id: int) -> bool:
    task = db.get(Task, task_id)
    if not task:
        return False
    db.delete(task)
    db.commit()
    return True


def list_workflows(db: Session, company_id: int, status: str | None = None) -> list[Workflow]:
    query = select(Workflow).where(Workflow.company_id == company_id)
    if status:
        query = query.where(Workflow.status == status)
    return list(db.scalars(query.order_by(Workflow.created_at.desc())))


def create_workflow(db: Session, payload: WorkflowCreate) -> Workflow:
    workflow = Workflow(**payload.model_dump())
    db.add(workflow)
    db.commit()
    db.refresh(workflow)
    return workflow


def update_workflow(db: Session, payload: WorkflowUpdate) -> Workflow | None:
    workflow = db.get(Workflow, payload.workflow_id)
    if not workflow:
        return None
    for key, value in payload.model_dump(exclude_unset=True).items():
        if key != "workflow_id":
            setattr(workflow, key, value)
    workflow.updated_at = _now_dt()
    db.commit()
    db.refresh(workflow)
    return workflow


def run_workflow_automation(db: Session, company_id: int, trigger_event: str, payload: dict) -> dict:
    created_tasks = []
    if trigger_event == "candidate_hired":
        candidate_id = payload.get("candidate_id")
        manager_id = payload.get("manager_id") or payload.get("created_by")
        assignee_id = payload.get("assignee_id") or manager_id
        candidate = db.get(Candidate, candidate_id) if candidate_id else None
        title_name = candidate.candidate_name if candidate else "New hire"
        if manager_id and assignee_id:
            for title, description in [
                ("Prepare onboarding documents", f"Create HR onboarding packet for {title_name}."),
                ("Set up IT access", f"Provision tools, email, and system access for {title_name}."),
            ]:
                task = Task(company_id=company_id, assigned_by=manager_id, assigned_to=assignee_id, title=title, description=description, priority="high", status="assigned", progress=0)
                db.add(task)
                db.flush()
                _write_history(db, task.task_id, manager_id, "workflow_created", new_status="assigned", metadata=trigger_event)
                create_notification(db, assignee_id, "Workflow Task Created", title, "task")
                created_tasks.append(task.task_id)
    elif trigger_event == "leave_approved":
        leave_id = payload.get("leave_id")
        leave = db.get(Leave, leave_id) if leave_id else None
        if leave:
            attendance = db.scalar(select(Attendance).where(Attendance.user_id == leave.user_id, Attendance.date == leave.start_date))
            if not attendance:
                attendance = Attendance(user_id=leave.user_id, date=leave.start_date, status="leave", working_hours=0)
                db.add(attendance)
            else:
                attendance.status = "leave"
                attendance.working_hours = 0
            create_notification(db, leave.user_id, "Leave Approved", "Your attendance has been updated for approved leave.", "hr")
    active_workflows = list_workflows(db, company_id, "active")
    for workflow in active_workflows:
        if workflow.trigger_event == trigger_event:
            workflow.last_run = _now()
            workflow.updated_at = _now_dt()
    db.commit()
    return {"trigger_event": trigger_event, "tasks_created": created_tasks, "workflow_count": len([workflow for workflow in active_workflows if workflow.trigger_event == trigger_event])}
