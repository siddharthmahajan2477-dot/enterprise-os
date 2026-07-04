from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.auth.dependencies import current_user_from_header, require_permissions, require_same_company
from backend.database.session import get_db
from backend.hr import services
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


router = APIRouter(prefix="/hr", tags=["hr"])
join_router = APIRouter(tags=["join-requests"])
employee_router = APIRouter(tags=["employees"])
attendance_router = APIRouter(tags=["attendance"])
leave_router = APIRouter(tags=["leave"])
hiring_router = APIRouter(tags=["hiring"])
meeting_router = APIRouter(tags=["meetings"])


@router.post("/join-requests")
def submit_join_request(payload: JoinRequestCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, payload.company_id)
    return services.submit_join_request(db, payload)


@router.get("/join-requests")
def list_join_requests(company_id: int, status: str | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_join_requests(db, company_id, status)


@router.patch("/join-requests/{request_id}/review")
def review_join_request(request_id: int, payload: JoinRequestReview, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    request = services.review_join_request(db, request_id, payload)
    if not request:
        raise HTTPException(status_code=404, detail="Join request not found")
    return request


@join_router.post("/join-request/create")
def create_join_request(payload: EmployeeOnboardingRequest, db: Session = Depends(get_db)):
    try:
        return services.create_employee_join_request(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@join_router.get("/join-requests")
def get_join_requests(company_id: int, status: str | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_join_requests(db, company_id, status)


@join_router.patch("/join-request/approve")
def approve_join_request(request_id: int, payload: JoinRequestReview, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    payload.status = "approved"
    request = services.review_join_request(db, request_id, payload)
    if not request:
        raise HTTPException(status_code=404, detail="Join request not found")
    return request


@join_router.patch("/join-request/reject")
def reject_join_request(request_id: int, payload: JoinRequestReview, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    payload.status = "rejected"
    request = services.review_join_request(db, request_id, payload)
    if not request:
        raise HTTPException(status_code=404, detail="Join request not found")
    return request


@router.get("/attendance")
def list_attendance(user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user_id and user_id == user.user_id:
        require_permissions(db, user, ["view_own_attendance", "view_attendance", "full_company_access"])
    else:
        require_permissions(db, user, ["view_attendance", "manage_employees", "full_company_access"])
    return services.list_attendance(db, user_id)


@router.get("/leaves")
def list_leaves(user_id: int | None = None, status: str | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user_id and user_id == user.user_id:
        require_permissions(db, user, ["view_own_leaves", "approve_leaves", "full_company_access"])
    else:
        require_permissions(db, user, ["approve_leaves", "manage_employees", "full_company_access"])
    return services.list_leaves(db, user_id, status)


@router.patch("/leaves/{leave_id}/status")
def update_leave_status(leave_id: int, status: str, approved_by: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["approve_leaves", "full_company_access"])
    leave = services.update_leave_status(db, leave_id, status, approved_by)
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return leave


@employee_router.get("/employees")
def get_employees(company_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["view_employees", "manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    from backend.users.services import list_users
    return list_users(db, company_id)


@employee_router.get("/employee/{user_id}")
def get_employee(user_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    target = db.get(services.User, user_id) if hasattr(services, "User") else None
    if not target:
        raise HTTPException(status_code=404, detail="Employee not found")
    if user.user_id != user_id:
        require_permissions(db, user, ["view_employees", "manage_employees", "full_company_access"])
        require_same_company(user, target.company_id)
    return target


@employee_router.patch("/employee/update")
def update_employee(user_id: int, payload: EmployeeUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    updated = services.update_employee(db, user_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Employee not found")
    require_same_company(user, updated.company_id)
    return updated


@attendance_router.post("/attendance/check-in")
def attendance_check_in(payload: AttendanceCheckIn, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user.user_id != payload.user_id:
        require_permissions(db, user, ["view_attendance", "manage_employees", "full_company_access"])
    return services.check_in(db, payload)


@attendance_router.post("/attendance/check-out")
def attendance_check_out(payload: AttendanceCheckOut, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user.user_id != payload.user_id:
        require_permissions(db, user, ["view_attendance", "manage_employees", "full_company_access"])
    attendance = services.check_out(db, payload)
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return attendance


@attendance_router.get("/attendance")
def get_attendance(user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user_id and user_id == user.user_id:
        require_permissions(db, user, ["view_own_attendance", "view_attendance", "full_company_access"])
    else:
        require_permissions(db, user, ["view_attendance", "manage_employees", "full_company_access"])
    return services.list_attendance(db, user_id)


@leave_router.post("/leave/request")
def request_leave(payload: LeaveRequestCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user.user_id != payload.user_id:
        require_permissions(db, user, ["approve_leaves", "manage_employees", "full_company_access"])
    return services.request_leave(db, payload)


@leave_router.patch("/leave/approve")
def approve_leave(leave_id: int, approved_by: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["approve_leaves", "full_company_access"])
    leave = services.update_leave_status(db, leave_id, "approved", approved_by or user.user_id)
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return leave


@leave_router.patch("/leave/reject")
def reject_leave(leave_id: int, approved_by: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["approve_leaves", "full_company_access"])
    leave = services.update_leave_status(db, leave_id, "rejected", approved_by or user.user_id)
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return leave


@leave_router.get("/leave")
def get_leave(user_id: int | None = None, status: str | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user_id and user_id == user.user_id:
        require_permissions(db, user, ["view_own_leaves", "approve_leaves", "full_company_access"])
    else:
        require_permissions(db, user, ["approve_leaves", "manage_employees", "full_company_access"])
    return services.list_leaves(db, user_id, status)


@meeting_router.post("/meetings/create")
def create_meeting(payload: MeetingCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "assign_tasks", "full_company_access"])
    require_same_company(user, payload.company_id)
    return services.create_meeting(db, payload)


@meeting_router.get("/meetings")
def get_meetings(company_id: int, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_same_company(user, company_id)
    return services.list_meetings(db, company_id, user_id)


@hiring_router.post("/jobs/create")
def create_job(payload: JobCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_hiring", "manage_employees", "full_company_access"])
    require_same_company(user, payload.company_id)
    return services.create_job(db, payload)


@hiring_router.get("/jobs")
def get_jobs(company_id: int, status: str | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_hiring", "manage_employees", "full_company_access"])
    require_same_company(user, company_id)
    return services.list_jobs(db, company_id, status)


@hiring_router.post("/candidate/add")
def add_candidate(payload: CandidateCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_hiring", "manage_employees", "full_company_access"])
    require_same_company(user, payload.company_id)
    return services.add_candidate(db, payload)


@hiring_router.patch("/candidate/update")
def update_candidate(candidate_id: int, payload: CandidateUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_hiring", "manage_employees", "full_company_access"])
    candidate = services.update_candidate(db, candidate_id, payload)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    require_same_company(user, candidate.company_id)
    return candidate


@employee_router.get("/hr/payroll")
def hr_payroll(user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_payroll", "manage_employees", "full_company_access"])
    return services.list_payroll_access(db, user_id)


@employee_router.post("/employee/lifecycle")
def add_lifecycle_event(payload: LifecycleEventCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    require_permissions(db, user, ["manage_employees", "full_company_access"])
    require_same_company(user, payload.company_id)
    return services.add_lifecycle_event(db, payload)


@employee_router.get("/employee/lifecycle")
def get_lifecycle(user_id: int | None = None, company_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = current_user_from_header(db, authorization)
    if user_id and user_id == user.user_id:
        pass
    else:
        require_permissions(db, user, ["manage_employees", "full_company_access"])
    return services.list_lifecycle(db, user_id, company_id)
