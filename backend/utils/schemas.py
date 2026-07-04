from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str


class SignupRequest(BaseModel):
    full_name: str
    email: str
    password: str | None = None
    phone: str | None = None


class LoginRequest(BaseModel):
    email: str
    password: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    email: str
    token: str
    password: str


class SocialLoginRequest(BaseModel):
    provider: str
    email: str
    full_name: str
    token: str | None = None


class CompanyRegistrationRequest(BaseModel):
    company_name: str
    business_type: str
    industry: str | None = None
    country: str | None = None
    state: str | None = None
    city: str | None = None
    website: str | None = None
    company_size: int = 0
    owner_name: str
    email: str
    password: str
    owner_role: str = "CEO"
    phone: str | None = None
    profile_photo: str | None = None
    server_type: str | None = None
    storage_type: str | None = None
    provider: str | None = None


class CompanyCreate(BaseModel):
    company_name: str
    business_type: str
    industry: str | None = None
    country: str | None = None
    city: str | None = None
    employee_count: int = 0
    created_by: int | None = None


class InfrastructureConnectionCreate(BaseModel):
    company_id: int
    name: str = "Primary Server"
    server_type: str
    provider: str | None = None
    host: str | None = None
    port: int | None = None
    credential_reference: str | None = None
    connection_method: str = "ssh"
    metadata: dict[str, Any] | None = None


class StorageConnectionCreate(BaseModel):
    company_id: int
    name: str = "Primary Storage"
    storage_type: str
    provider: str | None = None
    capacity: str | None = None
    credential_reference: str | None = None
    connection_method: str = "api"
    metadata: dict[str, Any] | None = None


class DeviceAccessProfileCreate(BaseModel):
    company_id: int
    device_type: str
    interface: str
    enabled: bool = True
    notes: str | None = None


class JoinRequestCreate(BaseModel):
    user_id: int
    company_id: int
    requested_role: str
    requested_department: str
    reason: str | None = None


class EmployeeOnboardingRequest(BaseModel):
    full_name: str
    email: str
    password: str | None = None
    phone: str | None = None
    company_id: int | None = None
    company_code: str | None = None
    department: str
    role: str
    custom_role: str | None = None
    reports_to: int | None = None
    reason: str | None = None


class CustomRoleCreate(BaseModel):
    company_id: int
    role_name: str
    department_id: int | None = None
    role_code: str | None = None
    permissions: list[str] = []
    reports_to_role: int | None = None


class HierarchyCreate(BaseModel):
    company_id: int
    full_name: str
    email: str
    phone: str | None = None
    department_name: str
    role_name: str
    role_code: str | None = None
    reports_to: int | None = None
    level: int = 1
    approval_level: int = 1
    permissions: list[str] = []
    approval_rights: list[str] = []


class HierarchyUpdate(BaseModel):
    user_id: int
    department_id: int | None = None
    department_name: str | None = None
    role_id: int | None = None
    role_name: str | None = None
    role_code: str | None = None
    reports_to: int | None = None
    level: int | None = None
    approval_level: int | None = None
    permissions: list[str] | None = None
    approval_rights: list[str] | None = None


class EmployeeUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    department_id: int | None = None
    role_id: int | None = None
    reports_to: int | None = None
    employment_status: str | None = None
    joining_date: str | None = None


class AttendanceCheckIn(BaseModel):
    user_id: int
    date: str
    check_in: str
    status: str = "present"


class AttendanceCheckOut(BaseModel):
    user_id: int
    date: str
    check_out: str


class LeaveRequestCreate(BaseModel):
    user_id: int
    leave_type: str
    start_date: str
    end_date: str
    reason: str | None = None


class MeetingCreate(BaseModel):
    company_id: int
    created_by: int
    title: str
    date: str
    time: str | None = None
    participants: str
    status: str = "scheduled"


class JobCreate(BaseModel):
    company_id: int
    title: str
    created_by: int
    department_id: int | None = None
    role_id: int | None = None
    status: str = "job_open"


class CandidateCreate(BaseModel):
    job_id: int
    company_id: int
    candidate_name: str
    role: str
    email: str | None = None
    phone: str | None = None
    status: str = "candidate_applied"
    interviewer: int | None = None
    result: str | None = None


class CandidateUpdate(BaseModel):
    status: str | None = None
    interviewer: int | None = None
    result: str | None = None


class LifecycleEventCreate(BaseModel):
    user_id: int
    company_id: int
    event_type: str
    effective_date: str
    from_value: str | None = None
    to_value: str | None = None
    notes: str | None = None
    created_by: int | None = None


class JoinRequestReview(BaseModel):
    reviewed_by: int
    status: str = "pending"
    role_id: int | None = None
    department_id: int | None = None
    reports_to: int | None = None
    role_name: str | None = None
    department_name: str | None = None


class TaskCreate(BaseModel):
    company_id: int
    assigned_by: int
    assigned_to: int
    title: str
    description: str | None = None
    department_id: int | None = None
    priority: str = "medium"
    deadline: str | None = None
    assignment_type: str = "individual"
    target_department_id: int | None = None
    status: str = "assigned"
    progress: int = 0
    completion_notes: str | None = None
    attachments: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    department_id: int | None = None
    assigned_to: int | None = None
    priority: str | None = None
    deadline: str | None = None
    assignment_type: str | None = None
    target_department_id: int | None = None
    progress: int | None = None
    completion_notes: str | None = None
    attachments: str | None = None


class TaskStatusUpdate(BaseModel):
    status: str
    changed_by: int
    progress: int | None = None
    completion_notes: str | None = None
    comment: str | None = None


class TaskCommentCreate(BaseModel):
    user_id: int
    comment: str
    attachments: str | None = None


class WorkflowCreate(BaseModel):
    company_id: int
    name: str
    trigger_event: str
    created_by: int
    steps: str | None = None
    status: str = "active"


class WorkflowUpdate(BaseModel):
    workflow_id: int
    name: str | None = None
    trigger_event: str | None = None
    status: str | None = None
    steps: str | None = None


class FinanceCreate(BaseModel):
    company_id: int
    type: str
    category: str
    amount: float
    source: str | None = None
    payment_method: str | None = None
    description: str | None = None
    created_by: int
    approved_by: int | None = None
    proof_file: str | None = None
    transaction_date: str | None = None
    report_period: str | None = None


class FinanceUpdate(BaseModel):
    type: str | None = None
    category: str | None = None
    amount: float | None = None
    source: str | None = None
    payment_method: str | None = None
    description: str | None = None
    approved_by: int | None = None
    proof_file: str | None = None
    approval_status: str | None = None
    transaction_date: str | None = None
    report_period: str | None = None


class FinanceApproval(BaseModel):
    approval_status: str
    approved_by: int


class FinanceReportGenerate(BaseModel):
    company_id: int
    report_type: str
    generated_by: int
    period: str | None = None
    start_date: str | None = None
    end_date: str | None = None


class ReportGenerate(BaseModel):
    company_id: int
    report_type: str
    generated_by: int
    export_format: str = "json"
    department_id: int | None = None
    user_id: int | None = None
    start_date: str | None = None
    end_date: str | None = None


class PayrollCreate(BaseModel):
    user_id: int
    salary: float
    bonus: float = 0
    deductions: float = 0
    payment_status: str = "pending"
    payment_date: str | None = None
    proof_file: str | None = None


class PayrollProcess(BaseModel):
    payment_status: str = "paid"
    approval_status: str | None = None
    payment_date: str | None = None
    proof_file: str | None = None
    processed_by: int | None = None
    approved_by: int | None = None


class AgentRunRequest(BaseModel):
    company_id: int
    agent_id: int | None = None
    agent_name: str | None = None
    agent_type: str | None = None
    trigger_type: str = "manual"
    trigger_event: str | None = None
    triggered_by: int | None = None
    payload: dict[str, Any] | None = None


class AgentStatusUpdate(BaseModel):
    agent_id: int
    status: str
    health: int | None = None
    last_insight: str | None = None
    last_action: str | None = None


class CommandQueryRequest(BaseModel):
    company_id: int
    query: str
    include_charts: bool = True


class CommandWorkflowRun(BaseModel):
    company_id: int
    workflow: str
    payload: dict[str, Any] | None = None


class GenericCreate(BaseModel):
    data: dict[str, Any]
