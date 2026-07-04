from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.security import hash_password
from backend.database.models import Agent, Attendance, AuditLog, Company, Department, DeviceAccessProfile, Finance, InfrastructureConnection, Notification, Payroll, Permission, Report, Role, StorageConnection, Task, User
from backend.database.session import SessionLocal


DEMO_PASSWORD = "demo"


def _get_or_create_company(db: Session) -> Company:
    company = db.scalar(select(Company).where(Company.company_code == "TN"))
    if company:
        return company
    company = Company(company_name="TechNova", company_code="TN", business_type="Technology Company", industry="AI SaaS", country="India", city="Bengaluru", employee_count=42)
    db.add(company)
    db.flush()
    return company


def _department(db: Session, company_id: int, name: str) -> Department:
    department = db.scalar(select(Department).where(Department.company_id == company_id, Department.department_name == name))
    if department:
        return department
    department = Department(company_id=company_id, department_name=name)
    db.add(department)
    db.flush()
    return department


def _role(db: Session, company_id: int, department_id: int, name: str, code: str, permissions: list[tuple[str, str]], reports_to_role: int | None = None) -> Role:
    role = db.scalar(select(Role).where(Role.company_id == company_id, Role.role_code == code))
    if not role:
        role = Role(company_id=company_id, department_id=department_id, role_name=name, role_code=code, reports_to_role=reports_to_role)
        db.add(role)
        db.flush()
    for permission_name, access_level in permissions:
        exists = db.scalar(select(Permission).where(Permission.role_id == role.role_id, Permission.permission_name == permission_name))
        if not exists:
            db.add(Permission(role_id=role.role_id, permission_name=permission_name, access_level=access_level))
    return role


def _user(db: Session, company_id: int, employee_id: str, full_name: str, email: str, department_id: int, role_id: int, reports_to: int | None = None) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if not user:
        user = User(full_name=full_name, email=email, password_hash=hash_password(DEMO_PASSWORD), status="active")
        db.add(user)
        db.flush()
    user.employee_id = employee_id
    user.company_id = company_id
    user.department_id = department_id
    user.role_id = role_id
    user.reports_to = reports_to
    user.employment_status = "active"
    user.status = "active"
    return user


def _add_once(db: Session, model, where, **values):
    record = db.scalar(select(model).where(*where))
    if record:
        return record
    record = model(**values)
    db.add(record)
    db.flush()
    return record


def seed_technova(db: Session) -> dict:
    company = _get_or_create_company(db)
    executive = _department(db, company.company_id, "Executive")
    finance = _department(db, company.company_id, "Finance")
    hr = _department(db, company.company_id, "HR")
    product = _department(db, company.company_id, "Product")
    engineering = _department(db, company.company_id, "Engineering")

    ceo_role = _role(db, company.company_id, executive.department_id, "CEO", "CEO", [("manage_company", "admin"), ("view_reports", "view"), ("agent_monitoring", "manage"), ("manage_security", "admin")])
    cfo_role = _role(db, company.company_id, finance.department_id, "CFO", "CFO", [("view_finance", "view"), ("approve_payouts", "approve"), ("view_reports", "view")], ceo_role.role_id)
    hr_role = _role(db, company.company_id, hr.department_id, "HR Manager", "HR", [("view_employees", "view"), ("approve_leaves", "approve"), ("manage_attendance", "manage")], ceo_role.role_id)
    mgr_role = _role(db, company.company_id, product.department_id, "Product Manager", "MGR", [("assign_tasks", "manage"), ("approve_work", "approve"), ("view_team", "view")], ceo_role.role_id)
    emp_role = _role(db, company.company_id, engineering.department_id, "AI Engineer", "EMP", [("personal_access_only", "view")], mgr_role.role_id)

    ceo = _user(db, company.company_id, "TNCEO001", "Anika Sharma", "ceo@technova.example", executive.department_id, ceo_role.role_id)
    cfo = _user(db, company.company_id, "TNCFO001", "Dev Mehta", "cfo@technova.example", finance.department_id, cfo_role.role_id, ceo.user_id)
    hr_user = _user(db, company.company_id, "TNHR001", "Ira Nair", "hr@technova.example", hr.department_id, hr_role.role_id, ceo.user_id)
    manager = _user(db, company.company_id, "TNMGR001", "Kabir Rao", "manager@technova.example", product.department_id, mgr_role.role_id, ceo.user_id)
    employee = _user(db, company.company_id, "TNEMP000001", "Neel Patel", "employee@technova.example", engineering.department_id, emp_role.role_id, manager.user_id)
    company.created_by = ceo.user_id

    today = date.today()
    _add_once(db, Attendance, [Attendance.user_id == employee.user_id, Attendance.date == today.isoformat()], user_id=employee.user_id, date=today.isoformat(), check_in="09:12:00", check_out="18:05:00", working_hours=8.88, status="present")
    _add_once(db, Attendance, [Attendance.user_id == manager.user_id, Attendance.date == today.isoformat()], user_id=manager.user_id, date=today.isoformat(), check_in="09:00:00", check_out="18:20:00", working_hours=9.33, status="present")

    _add_once(db, Task, [Task.company_id == company.company_id, Task.title == "Launch enterprise AI command center"], company_id=company.company_id, assigned_by=ceo.user_id, assigned_to=manager.user_id, department_id=product.department_id, title="Launch enterprise AI command center", description="Prepare executive demo and workflow map.", priority="critical", deadline=(today + timedelta(days=3)).isoformat(), status="in_progress", progress=60)
    _add_once(db, Task, [Task.company_id == company.company_id, Task.title == "Validate agent security alerts"], company_id=company.company_id, assigned_by=manager.user_id, assigned_to=employee.user_id, department_id=engineering.department_id, title="Validate agent security alerts", description="Confirm audit and notification parity for demo.", priority="high", deadline=(today + timedelta(days=1)).isoformat(), status="assigned", progress=0)
    _add_once(db, Task, [Task.company_id == company.company_id, Task.title == "Close overdue finance review"], company_id=company.company_id, assigned_by=ceo.user_id, assigned_to=cfo.user_id, department_id=finance.department_id, title="Close overdue finance review", description="Review expense spike and recommend action.", priority="critical", deadline=(today - timedelta(days=1)).isoformat(), status="overdue", progress=70)

    _add_once(db, Finance, [Finance.company_id == company.company_id, Finance.category == "Enterprise Subscriptions"], company_id=company.company_id, type="revenue", category="Enterprise Subscriptions", amount=1250000, source="SaaS", payment_method="bank_transfer", description="Monthly recurring revenue", created_by=cfo.user_id, approval_status="cfo_approved", transaction_date=today.isoformat())
    _add_once(db, Finance, [Finance.company_id == company.company_id, Finance.category == "Cloud Infrastructure"], company_id=company.company_id, type="expense", category="Cloud Infrastructure", amount=340000, source="AWS", payment_method="card", description="GPU and database infrastructure", created_by=cfo.user_id, approval_status="pending", transaction_date=today.isoformat())
    _add_once(db, Finance, [Finance.company_id == company.company_id, Finance.category == "Model Operations"], company_id=company.company_id, type="cost", category="Model Operations", amount=180000, source="AI Ops", payment_method="bank_transfer", description="Model inference and evaluation cost", created_by=cfo.user_id, approval_status="manager_approved", transaction_date=today.isoformat())

    _add_once(db, InfrastructureConnection, [InfrastructureConnection.company_id == company.company_id, InfrastructureConnection.name == "Hybrid Production Cluster"], company_id=company.company_id, name="Hybrid Production Cluster", server_type="hybrid_server", provider="AWS + Self-hosted Linux", host="10.20.30.40", port=22, connection_method="ssh_vpn", credential_reference="vault://technova/prod-cluster", metadata_json='{"region":"ap-south-1","purpose":"agent and API workloads"}', status="configured")
    _add_once(db, InfrastructureConnection, [InfrastructureConnection.company_id == company.company_id, InfrastructureConnection.name == "Windows Ops Server"], company_id=company.company_id, name="Windows Ops Server", server_type="on_prem_server", provider="Self-hosted Windows Server", host="192.168.10.25", port=5986, connection_method="winrm_vpn", credential_reference="vault://technova/windows-ops", metadata_json='{"purpose":"legacy operations tools"}', status="configured")
    _add_once(db, StorageConnection, [StorageConnection.company_id == company.company_id, StorageConnection.name == "S3 Analytics Lake"], company_id=company.company_id, name="S3 Analytics Lake", storage_type="object_storage", provider="AWS S3", capacity="20TB", connection_method="api_token", credential_reference="vault://technova/s3-analytics", metadata_json='{"bucket":"technova-analytics-demo"}', status="configured")
    _add_once(db, StorageConnection, [StorageConnection.company_id == company.company_id, StorageConnection.name == "Office NAS"], company_id=company.company_id, name="Office NAS", storage_type="nas", provider="Synology", capacity="48TB", connection_method="smb_vpn", credential_reference="vault://technova/office-nas", metadata_json='{"share":"enterprise-os-demo"}', status="configured")
    for device_type, interface, notes in [
        ("desktop", "web", "Executive dashboards"),
        ("laptop", "web", "Department workspaces"),
        ("mobile", "web", "Responsive manager review"),
        ("tablet", "web", "Floor operations"),
        ("cli_terminal", "cli", "Terminal workflows and automation"),
        ("industrial_device", "api", "Future machine and IoT signals"),
    ]:
        _add_once(db, DeviceAccessProfile, [DeviceAccessProfile.company_id == company.company_id, DeviceAccessProfile.device_type == device_type, DeviceAccessProfile.interface == interface], company_id=company.company_id, device_type=device_type, interface=interface, enabled=True, notes=notes)

    _add_once(db, Payroll, [Payroll.user_id == employee.user_id], user_id=employee.user_id, salary=165000, bonus=15000, deductions=8000, final_salary=172000, payment_status="pending", approval_status="pending")
    _add_once(db, Payroll, [Payroll.user_id == manager.user_id], user_id=manager.user_id, salary=245000, bonus=35000, deductions=12000, final_salary=268000, payment_status="processing", approval_status="pending_cfo_approval")

    notification_rows = [
        (ceo.user_id, "Strategic risk alert", "Finance Agent detected expense pressure before demo.", "agent", "critical"),
        (cfo.user_id, "Expense approval pending", "Cloud Infrastructure expense is awaiting approval.", "finance", "high"),
        (hr_user.user_id, "Attendance stable", "Team attendance is ready for weekly report.", "hr", "medium"),
        (manager.user_id, "Task overdue", "Finance review crossed its deadline.", "task", "critical"),
        (employee.user_id, "Task assigned", "Validate agent security alerts was assigned to you.", "task", "medium"),
    ]
    for user_id, title, message, notification_type, priority in notification_rows:
        _add_once(db, Notification, [Notification.user_id == user_id, Notification.title == title], user_id=user_id, title=title, message=message, type=notification_type, priority=priority, channel="in_app", status="unread")

    agent_templates = [
        ("Task Agent", "task", "warning", 82, "One overdue task needs manager action.", "alerted_managers", 24, 3),
        ("Finance Agent", "finance", "warning", 76, "Expense pressure detected in cloud infrastructure.", "sent_finance_alert_to_cfo", 18, 4),
        ("HR Agent", "hr", "idle", 94, "Attendance stable across demo team.", "workforce_stable", 9, 0),
        ("Risk Agent", "risk", "running", 88, "Validated finance and overdue task risks.", "risk_validated", 11, 2),
        ("Security Agent", "security", "idle", 96, "Audit readiness is healthy.", "security_clear", 7, 0),
        ("Assistant Agent", "assistant", "idle", 97, "Ready for executive command queries.", "assistant_ready", 14, 0),
    ]
    for name, agent_type, status, health, insight, action, processed, alerts in agent_templates:
        _add_once(db, Agent, [Agent.company_id == company.company_id, Agent.agent_name == name], company_id=company.company_id, agent_name=name, agent_type=agent_type, description=f"Demo {name} for TechNova.", status=status, health=health, last_run=f"{today.isoformat()} 10:00:00", tasks_processed=processed, alerts_generated=alerts, last_insight=insight, last_action=action)

    _add_once(db, Report, [Report.company_id == company.company_id, Report.report_type == "company_performance"], company_id=company.company_id, report_type="company_performance", generated_by=ceo.user_id, file_path="reports/technova-company-performance.pdf")
    _add_once(db, Report, [Report.company_id == company.company_id, Report.report_type == "finance"], company_id=company.company_id, report_type="finance", generated_by=cfo.user_id, file_path="reports/technova-finance.xlsx")

    _add_once(db, AuditLog, [AuditLog.company_id == company.company_id, AuditLog.action == "demo_seeded"], company_id=company.company_id, user_id=ceo.user_id, action="demo_seeded", module="system", status="success", metadata_json='{"purpose":"testing judging presentation demo only"}', ip_address="127.0.0.1")
    _add_once(db, AuditLog, [AuditLog.company_id == company.company_id, AuditLog.action == "failed_login"], company_id=company.company_id, user_id=None, action="failed_login", module="auth", status="failed", metadata_json='{"email":"unknown@technova.example"}', ip_address="127.0.0.1")

    db.commit()
    return {
        "company": company.company_name,
        "company_code": company.company_code,
        "demo_password": DEMO_PASSWORD,
        "users": {
            "CEO": ceo.email,
            "CFO": cfo.email,
            "HR": hr_user.email,
            "Manager": manager.email,
            "Employee": employee.email,
        },
    }


def main() -> None:
    with SessionLocal() as db:
        result = seed_technova(db)
    print(result)


if __name__ == "__main__":
    main()
