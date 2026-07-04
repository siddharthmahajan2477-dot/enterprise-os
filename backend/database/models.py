from __future__ import annotations

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

from backend.database.session import Base


class Company(Base):
    __tablename__ = "companies"

    company_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    company_code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, index=True)
    business_type: Mapped[str] = mapped_column(String(100), nullable=False)
    industry: Mapped[str | None] = mapped_column(String(120))
    country: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(100))
    city: Mapped[str | None] = mapped_column(String(100))
    website: Mapped[str | None] = mapped_column(String(255))
    employee_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_by: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())

    departments: Mapped[list[Department]] = relationship(back_populates="company", cascade="all, delete-orphan")
    roles: Mapped[list[Role]] = relationship(back_populates="company", cascade="all, delete-orphan")
    users: Mapped[list[User]] = relationship(back_populates="company")


class InfrastructureConnection(Base):
    __tablename__ = "infrastructure_connections"
    __table_args__ = (UniqueConstraint("company_id", "name"),)

    connection_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False, default="Primary Server")
    server_type: Mapped[str] = mapped_column(String(80), nullable=False)
    provider: Mapped[str | None] = mapped_column(String(120))
    host: Mapped[str | None] = mapped_column(String(255))
    port: Mapped[int | None] = mapped_column(Integer)
    connection_method: Mapped[str] = mapped_column(String(80), nullable=False, default="ssh")
    credential_reference: Mapped[str | None] = mapped_column(String(500))
    metadata_json: Mapped[str | None] = mapped_column("metadata", Text)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="configured")
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())
    updated_at: Mapped[str | None] = mapped_column(DateTime(timezone=True))


class StorageConnection(Base):
    __tablename__ = "storage_connections"
    __table_args__ = (UniqueConstraint("company_id", "name"),)

    storage_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False, default="Primary Storage")
    storage_type: Mapped[str] = mapped_column(String(80), nullable=False)
    provider: Mapped[str | None] = mapped_column(String(120))
    capacity: Mapped[str | None] = mapped_column(String(80))
    connection_method: Mapped[str] = mapped_column(String(80), nullable=False, default="api")
    credential_reference: Mapped[str | None] = mapped_column(String(500))
    metadata_json: Mapped[str | None] = mapped_column("metadata", Text)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="configured")
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())
    updated_at: Mapped[str | None] = mapped_column(DateTime(timezone=True))


class DeviceAccessProfile(Base):
    __tablename__ = "device_access_profiles"
    __table_args__ = (UniqueConstraint("company_id", "device_type", "interface"),)

    profile_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    device_type: Mapped[str] = mapped_column(String(80), nullable=False)
    interface: Mapped[str] = mapped_column(String(80), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = (UniqueConstraint("company_id", "department_name"),)

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    department_name: Mapped[str] = mapped_column(String(120), nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())

    company: Mapped[Company] = relationship(back_populates="departments")
    roles: Mapped[list[Role]] = relationship(back_populates="department")
    users: Mapped[list[User]] = relationship(back_populates="department")


class Role(Base):
    __tablename__ = "roles"
    __table_args__ = (
        UniqueConstraint("company_id", "role_name"),
        UniqueConstraint("company_id", "role_code"),
    )

    role_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.department_id", ondelete="SET NULL"))
    role_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role_code: Mapped[str] = mapped_column(String(24), nullable=False)
    reports_to_role: Mapped[int | None] = mapped_column(ForeignKey("roles.role_id", ondelete="SET NULL"))
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    approval_level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())

    company: Mapped[Company] = relationship(back_populates="roles")
    department: Mapped[Department | None] = relationship(back_populates="roles")
    permissions: Mapped[list[Permission]] = relationship(back_populates="role", cascade="all, delete-orphan")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("status IN ('active', 'pending', 'blocked')"),)

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    company_id: Mapped[int | None] = mapped_column(ForeignKey("companies.company_id", ondelete="SET NULL"))
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    session_token: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(String(50))
    profile_photo: Mapped[str | None] = mapped_column(String(500))
    reset_token: Mapped[str | None] = mapped_column(String(255))
    reset_token_expiry: Mapped[str | None] = mapped_column(String(50))
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.department_id", ondelete="SET NULL"))
    role_id: Mapped[int | None] = mapped_column(ForeignKey("roles.role_id", ondelete="SET NULL"))
    reports_to: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    approval_level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    employment_status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")
    joining_date: Mapped[str | None] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())

    company: Mapped[Company | None] = relationship(back_populates="users")
    department: Mapped[Department | None] = relationship(back_populates="users")
    role: Mapped[Role | None] = relationship()


class Permission(Base):
    __tablename__ = "permissions"
    __table_args__ = (
        UniqueConstraint("role_id", "permission_name"),
        CheckConstraint("access_level IN ('view', 'edit', 'approve', 'manage', 'admin')"),
    )

    permission_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.role_id", ondelete="CASCADE"), nullable=False)
    permission_name: Mapped[str] = mapped_column(String(120), nullable=False)
    access_level: Mapped[str] = mapped_column(String(20), nullable=False, default="view")
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())

    role: Mapped[Role] = relationship(back_populates="permissions")


class JoinRequest(Base):
    __tablename__ = "join_requests"
    __table_args__ = (CheckConstraint("status IN ('pending', 'approved', 'rejected')"),)

    request_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    requested_role: Mapped[str] = mapped_column(String(120), nullable=False)
    requested_department: Mapped[str] = mapped_column(String(120), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    reviewed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Task(Base):
    __tablename__ = "tasks"

    task_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    assigned_by: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    assigned_to: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    assignment_type: Mapped[str] = mapped_column(String(30), nullable=False, default="individual")
    target_department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.department_id", ondelete="SET NULL"))
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.department_id", ondelete="SET NULL"))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="medium")
    deadline: Mapped[str | None] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="assigned")
    progress: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completion_notes: Mapped[str | None] = mapped_column(Text)
    attachments: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())
    updated_at: Mapped[str | None] = mapped_column(DateTime(timezone=True))


class TaskComment(Base):
    __tablename__ = "task_comments"

    comment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.task_id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False)
    attachments: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class TaskHistory(Base):
    __tablename__ = "task_history"

    history_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.task_id", ondelete="CASCADE"), nullable=False)
    changed_by: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(80), nullable=False)
    old_status: Mapped[str | None] = mapped_column(String(30))
    new_status: Mapped[str | None] = mapped_column(String(30))
    metadata_json: Mapped[str | None] = mapped_column("metadata", Text)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Workflow(Base):
    __tablename__ = "workflows"

    workflow_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    trigger_event: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")
    created_by: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    steps: Mapped[str | None] = mapped_column(Text)
    last_run: Mapped[str | None] = mapped_column(String(40))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())
    updated_at: Mapped[str | None] = mapped_column(DateTime(timezone=True))


class Meeting(Base):
    __tablename__ = "meetings"

    meeting_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    date: Mapped[str] = mapped_column(String(40), nullable=False)
    time: Mapped[str | None] = mapped_column(String(20))
    participants: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="scheduled")
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (UniqueConstraint("user_id", "date"),)

    attendance_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    date: Mapped[str] = mapped_column(String(20), nullable=False)
    check_in: Mapped[str | None] = mapped_column(String(20))
    check_out: Mapped[str | None] = mapped_column(String(20))
    working_hours: Mapped[float] = mapped_column(Numeric, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Leave(Base):
    __tablename__ = "leaves"

    leave_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    leave_type: Mapped[str] = mapped_column(String(80), nullable=False)
    start_date: Mapped[str] = mapped_column(String(20), nullable=False)
    end_date: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Job(Base):
    __tablename__ = "jobs"

    job_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.department_id", ondelete="SET NULL"))
    role_id: Mapped[int | None] = mapped_column(ForeignKey("roles.role_id", ondelete="SET NULL"))
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="job_open")
    created_by: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Candidate(Base):
    __tablename__ = "candidates"

    candidate_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.job_id", ondelete="CASCADE"), nullable=False)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    candidate_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50))
    role: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="candidate_applied")
    interviewer: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    result: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class EmployeeLifecycle(Base):
    __tablename__ = "employee_lifecycle"

    lifecycle_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(40), nullable=False)
    from_value: Mapped[str | None] = mapped_column(String(255))
    to_value: Mapped[str | None] = mapped_column(String(255))
    effective_date: Mapped[str] = mapped_column(String(20), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Payroll(Base):
    __tablename__ = "payroll"

    payroll_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    salary: Mapped[float] = mapped_column(Numeric, nullable=False, default=0)
    bonus: Mapped[float] = mapped_column(Numeric, nullable=False, default=0)
    deductions: Mapped[float] = mapped_column(Numeric, nullable=False, default=0)
    final_salary: Mapped[float] = mapped_column(Numeric, nullable=False, default=0)
    payment_status: Mapped[str] = mapped_column(String(30), nullable=False, default="pending")
    approval_status: Mapped[str] = mapped_column(String(30), nullable=False, default="pending")
    processed_by: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    payment_date: Mapped[str | None] = mapped_column(String(20))
    proof_file: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Finance(Base):
    __tablename__ = "finance"

    finance_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str] = mapped_column(String(30), nullable=False)
    category: Mapped[str] = mapped_column(String(120), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric, nullable=False)
    source: Mapped[str | None] = mapped_column(String(120))
    payment_method: Mapped[str | None] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    approved_by: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    proof_file: Mapped[str | None] = mapped_column(String(500))
    approval_status: Mapped[str] = mapped_column(String(40), nullable=False, default="pending")
    transaction_date: Mapped[str | None] = mapped_column(String(20))
    report_period: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Notification(Base):
    __tablename__ = "notifications"

    notification_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(80), nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="medium")
    channel: Mapped[str] = mapped_column(String(40), nullable=False, default="in_app")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="unread")
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Agent(Base):
    __tablename__ = "agents"
    __table_args__ = (UniqueConstraint("company_id", "agent_name"),)

    agent_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    agent_name: Mapped[str] = mapped_column(String(120), nullable=False)
    agent_type: Mapped[str] = mapped_column(String(80), nullable=False, default="general")
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="idle")
    health: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    last_run: Mapped[str | None] = mapped_column(String(40))
    last_trigger: Mapped[str | None] = mapped_column(String(120))
    last_error: Mapped[str | None] = mapped_column(Text)
    tasks_processed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    alerts_generated: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_insight: Mapped[str | None] = mapped_column(Text)
    last_action: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class Report(Base):
    __tablename__ = "reports"

    report_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.company_id", ondelete="CASCADE"), nullable=False)
    report_type: Mapped[str] = mapped_column(String(120), nullable=False)
    generated_by: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    file_path: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())


class AuditLog(Base):
    __tablename__ = "audit_logs"

    log_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    company_id: Mapped[int | None] = mapped_column(ForeignKey("companies.company_id", ondelete="SET NULL"))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(255), nullable=False)
    module: Mapped[str] = mapped_column(String(80), nullable=False, default="system")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="success")
    metadata_json: Mapped[str | None] = mapped_column("metadata", Text)
    timestamp: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.current_timestamp())
    ip_address: Mapped[str | None] = mapped_column(String(64))
