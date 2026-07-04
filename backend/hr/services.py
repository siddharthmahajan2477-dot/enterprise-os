from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.auth.security import hash_password
from backend.database.models import Attendance, Candidate, Company, Department, EmployeeLifecycle, Job, JoinRequest, Leave, Meeting, Payroll, Permission, Role, User
from backend.notifications.services import create_notification
from backend.utils.ids import generate_employee_id, generate_role_code
from backend.utils.schemas import (
    AttendanceCheckIn,
    AttendanceCheckOut,
    CandidateCreate,
    CandidateUpdate,
    EmployeeOnboardingRequest,
    EmployeeUpdate,
    JobCreate,
    JoinRequestCreate,
    JoinRequestReview,
    LeaveRequestCreate,
    LifecycleEventCreate,
    MeetingCreate,
)


DEFAULT_ROLE_PERMISSIONS = {
    "CEO": [("manage_company", "admin"), ("view_reports", "view"), ("agent_monitoring", "manage")],
    "CFO": [("view_finance", "view"), ("approve_payouts", "approve"), ("view_reports", "view")],
    "CTO": [("agent_monitoring", "manage"), ("view_reports", "view")],
    "HR": [("view_employees", "view"), ("approve_leaves", "approve"), ("manage_attendance", "manage")],
    "MGR": [("assign_tasks", "manage"), ("approve_work", "approve"), ("view_team", "view")],
    "TL": [("assign_tasks", "manage"), ("view_team", "view")],
    "EMP": [("personal_access_only", "view")],
    "INT": [("personal_access_only", "view")],
}


def _resolve_company(db: Session, company_id: int | None = None, company_code: str | None = None) -> Company | None:
    if company_id:
        return db.get(Company, company_id)
    if company_code:
        return db.scalar(select(Company).where(Company.company_code == company_code))
    return None


def _get_or_create_department(db: Session, company_id: int, department_name: str) -> Department:
    department = db.scalar(select(Department).where(Department.company_id == company_id, Department.department_name == department_name))
    if department:
        return department
    department = Department(company_id=company_id, department_name=department_name)
    db.add(department)
    db.flush()
    return department


def _get_or_create_role(db: Session, company_id: int, role_name: str, department_id: int | None = None) -> Role:
    role = db.scalar(select(Role).where(Role.company_id == company_id, Role.role_name == role_name))
    if role:
        return role
    role_code = generate_role_code(role_name)
    role = Role(company_id=company_id, department_id=department_id, role_name=role_name, role_code=role_code)
    role.level = 4 if role_code in {"EMP", "INT"} else 3 if role_code in {"TL"} else 2 if role_code in {"MGR", "HR", "CFO"} else 1
    role.approval_level = role.level
    db.add(role)
    db.flush()
    for permission_name, access_level in DEFAULT_ROLE_PERMISSIONS.get(role_code, DEFAULT_ROLE_PERMISSIONS["EMP"]):
        db.add(Permission(role_id=role.role_id, permission_name=permission_name, access_level=access_level))
    return role


def _next_employee_sequence(db: Session, company_code: str, role_code: str) -> int:
    prefix = f"{company_code}{role_code}"
    count = db.scalar(select(func.count()).select_from(User).where(User.employee_id.like(f"{prefix}%"))) or 0
    return count + 1


def _notify_hr(db: Session, company_id: int, title: str, message: str) -> None:
    hr_users = db.execute(
        select(User, Role)
        .join(Role, User.role_id == Role.role_id)
        .where(User.company_id == company_id, User.status == "active")
    ).all()
    recipients = [user for user, role in hr_users if "hr" in role.role_name.lower() or role.role_code == "HR"]
    if not recipients:
        recipients = [user for user, role in hr_users if role.role_code in {"CEO", "OWN", "FND"}]
    for user in recipients:
        create_notification(db, user.user_id, title, message, "hr")


def submit_join_request(db: Session, payload: JoinRequestCreate) -> JoinRequest:
    request = JoinRequest(**payload.model_dump(), status="pending")
    db.add(request)
    user = db.get(User, payload.user_id)
    if user:
        _notify_hr(
            db,
            payload.company_id,
            "New join request",
            f"{user.full_name} requested {payload.requested_role} access for {payload.requested_department}.",
        )
    db.commit()
    db.refresh(request)
    return request


def create_employee_join_request(db: Session, payload: EmployeeOnboardingRequest) -> dict:
    company = _resolve_company(db, payload.company_id, payload.company_code)
    if not company:
        raise ValueError("Company not found")
    existing_user = db.scalar(select(User).where(User.email == payload.email))
    if existing_user:
        raise ValueError("Email already exists")
    role_name = payload.custom_role or payload.role
    user = User(
        full_name=payload.full_name,
        email=payload.email,
        password_hash=hash_password(payload.password) if payload.password else None,
        phone=payload.phone,
        reports_to=payload.reports_to,
        status="pending",
    )
    db.add(user)
    db.flush()
    request = JoinRequest(
        user_id=user.user_id,
        company_id=company.company_id,
        requested_role=role_name,
        requested_department=payload.department,
        reason=payload.reason,
        status="pending",
    )
    db.add(request)
    _notify_hr(db, company.company_id, "New join request", f"{payload.full_name} requested {role_name} access for {payload.department}.")
    db.commit()
    db.refresh(user)
    db.refresh(request)
    return {"user": user, "join_request": request, "status": "pending"}


def list_join_requests(db: Session, company_id: int, status: str | None = None) -> list[JoinRequest]:
    query = select(JoinRequest).where(JoinRequest.company_id == company_id)
    if status:
        query = query.where(JoinRequest.status == status)
    return list(db.scalars(query.order_by(JoinRequest.created_at.desc())))


def review_join_request(db: Session, request_id: int, payload: JoinRequestReview) -> JoinRequest | None:
    request = db.get(JoinRequest, request_id)
    if not request:
        return None
    request.status = payload.status
    request.reviewed_by = payload.reviewed_by
    request.reviewed_at = datetime.utcnow()
    user = db.get(User, request.user_id)
    if payload.status == "approved" and user:
        company = db.get(Company, request.company_id)
        department = db.get(Department, payload.department_id) if payload.department_id else _get_or_create_department(db, request.company_id, payload.department_name or request.requested_department)
        role = db.get(Role, payload.role_id) if payload.role_id else _get_or_create_role(db, request.company_id, payload.role_name or request.requested_role, department.department_id)
        user.company_id = request.company_id
        user.role_id = role.role_id
        user.department_id = department.department_id
        user.reports_to = payload.reports_to
        user.level = role.level
        user.approval_level = role.approval_level
        user.status = "active"
        if not user.employee_id and company:
            sequence = _next_employee_sequence(db, company.company_code, role.role_code)
            user.employee_id = generate_employee_id(company.company_code, role.role_code, sequence)
        create_notification(db, user.user_id, "Workspace Approved", "Your role-based workspace is now active.", "hr")
    elif payload.status == "rejected" and user:
        user.status = "blocked"
        create_notification(db, user.user_id, "Join Request Rejected", "Your company workspace request was rejected.", "warning")
    db.commit()
    db.refresh(request)
    return request


def list_attendance(db: Session, user_id: int | None = None) -> list[Attendance]:
    query = select(Attendance)
    if user_id:
        query = query.where(Attendance.user_id == user_id)
    return list(db.scalars(query.order_by(Attendance.date.desc())))


def update_employee(db: Session, user_id: int, payload: EmployeeUpdate) -> User | None:
    user = db.get(User, user_id)
    if not user:
        return None
    before_status = user.employment_status
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    if payload.employment_status and payload.employment_status != before_status and user.company_id:
        db.add(EmployeeLifecycle(
            user_id=user.user_id,
            company_id=user.company_id,
            event_type=payload.employment_status if payload.employment_status in {"resigned", "terminated"} else "active",
            from_value=before_status,
            to_value=payload.employment_status,
            effective_date=datetime.utcnow().date().isoformat(),
            notes="Employment status updated by HR.",
        ))
    db.commit()
    db.refresh(user)
    return user


def check_in(db: Session, payload: AttendanceCheckIn) -> Attendance:
    attendance = db.scalar(select(Attendance).where(Attendance.user_id == payload.user_id, Attendance.date == payload.date))
    if not attendance:
        attendance = Attendance(user_id=payload.user_id, date=payload.date, status=payload.status)
        db.add(attendance)
    attendance.check_in = payload.check_in
    attendance.status = payload.status
    db.commit()
    db.refresh(attendance)
    return attendance


def _working_hours(check_in: str | None, check_out: str | None) -> float:
    if not check_in or not check_out:
        return 0.0
    try:
        start = datetime.strptime(check_in, "%H:%M:%S")
        end = datetime.strptime(check_out, "%H:%M:%S")
    except ValueError:
        try:
            start = datetime.strptime(check_in, "%H:%M")
            end = datetime.strptime(check_out, "%H:%M")
        except ValueError:
            return 0.0
    return max(round((end - start).total_seconds() / 3600, 2), 0.0)


def check_out(db: Session, payload: AttendanceCheckOut) -> Attendance | None:
    attendance = db.scalar(select(Attendance).where(Attendance.user_id == payload.user_id, Attendance.date == payload.date))
    if not attendance:
        return None
    attendance.check_out = payload.check_out
    attendance.working_hours = _working_hours(attendance.check_in, payload.check_out)
    db.commit()
    db.refresh(attendance)
    return attendance


def list_leaves(db: Session, user_id: int | None = None, status: str | None = None) -> list[Leave]:
    query = select(Leave)
    if user_id:
        query = query.where(Leave.user_id == user_id)
    if status:
        query = query.where(Leave.status == status)
    return list(db.scalars(query.order_by(Leave.created_at.desc())))


def request_leave(db: Session, payload: LeaveRequestCreate) -> Leave:
    leave = Leave(**payload.model_dump(), status="pending")
    db.add(leave)
    user = db.get(User, payload.user_id)
    if user and user.reports_to:
        create_notification(db, user.reports_to, "Leave Request", f"{user.full_name} requested {payload.leave_type}.", "hr")
    db.commit()
    db.refresh(leave)
    return leave


def update_leave_status(db: Session, leave_id: int, status: str, approved_by: int | None = None) -> Leave | None:
    leave = db.get(Leave, leave_id)
    if not leave:
        return None
    leave.status = status
    leave.approved_by = approved_by
    if status == "approved":
        create_notification(db, leave.user_id, "Leave Approved", "Your leave request has been approved.", "hr")
    elif status == "rejected":
        create_notification(db, leave.user_id, "Leave Rejected", "Your leave request has been rejected.", "warning")
    db.commit()
    db.refresh(leave)
    return leave


def create_meeting(db: Session, payload: MeetingCreate) -> Meeting:
    meeting = Meeting(**payload.model_dump())
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return meeting


def list_meetings(db: Session, company_id: int, user_id: int | None = None) -> list[Meeting]:
    query = select(Meeting).where(Meeting.company_id == company_id)
    meetings = list(db.scalars(query.order_by(Meeting.date.desc())))
    if user_id is None:
        return meetings
    return [meeting for meeting in meetings if str(user_id) in meeting.participants]


def create_job(db: Session, payload: JobCreate) -> Job:
    job = Job(**payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def list_jobs(db: Session, company_id: int, status: str | None = None) -> list[Job]:
    query = select(Job).where(Job.company_id == company_id)
    if status:
        query = query.where(Job.status == status)
    return list(db.scalars(query.order_by(Job.created_at.desc())))


def add_candidate(db: Session, payload: CandidateCreate) -> Candidate:
    candidate = Candidate(**payload.model_dump())
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


def update_candidate(db: Session, candidate_id: int, payload: CandidateUpdate) -> Candidate | None:
    candidate = db.get(Candidate, candidate_id)
    if not candidate:
        return None
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(candidate, key, value)
    db.commit()
    db.refresh(candidate)
    return candidate


def list_payroll_access(db: Session, user_id: int | None = None) -> list[Payroll]:
    query = select(Payroll)
    if user_id:
        query = query.where(Payroll.user_id == user_id)
    return list(db.scalars(query.order_by(Payroll.created_at.desc())))


def add_lifecycle_event(db: Session, payload: LifecycleEventCreate) -> EmployeeLifecycle:
    event = EmployeeLifecycle(**payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_lifecycle(db: Session, user_id: int | None = None, company_id: int | None = None) -> list[EmployeeLifecycle]:
    query = select(EmployeeLifecycle)
    if user_id:
        query = query.where(EmployeeLifecycle.user_id == user_id)
    if company_id:
        query = query.where(EmployeeLifecycle.company_id == company_id)
    return list(db.scalars(query.order_by(EmployeeLifecycle.created_at.desc())))
