from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from backend.agents import services as agent_services
from backend.auth import services as auth_services
from backend.command import services as command_services
from backend.company import services as company_services
from backend.database.models import User
from backend.database.session import SessionLocal
from backend.demo.seed_technova import seed_technova
from backend.finance import services as finance_services
from backend.hr import services as hr_services
from backend.notifications import services as notification_services
from backend.reports import services as report_services
from backend.roles.services import get_workspace_routing
from backend.security import services as security_services
from backend.tasks import services as task_services
from backend.users import services as user_services
from backend.utils.schemas import (
    AgentRunRequest,
    CommandQueryRequest,
    CommandWorkflowRun,
    CompanyRegistrationRequest,
    DeviceAccessProfileCreate,
    EmployeeOnboardingRequest,
    FinanceCreate,
    InfrastructureConnectionCreate,
    ReportGenerate,
    StorageConnectionCreate,
    SignupRequest,
    TaskCreate,
)


SESSION_PATH = Path.cwd() / ".enterprise_os_cli_session.json"


def _json_default(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if hasattr(value, "__table__"):
        hidden = {"password_hash", "session_token"}
        output = {}
        for column in value.__table__.columns:
            if column.name in hidden:
                continue
            if column.name == "metadata" and hasattr(value, "metadata_json"):
                output["metadata"] = getattr(value, "metadata_json")
            else:
                output[column.name] = getattr(value, column.name)
        return output
    if isinstance(value, (date,)):
        return value.isoformat()
    return str(value)


def emit(data: Any) -> None:
    print(json.dumps(data, default=_json_default, indent=2))


def save_session(user: User) -> None:
    SESSION_PATH.write_text(json.dumps({"user_id": user.user_id, "token": user.session_token}), encoding="utf-8")


def load_user(db) -> User:
    if not SESSION_PATH.exists():
        raise SystemExit("Not logged in. Run: app login --email <email> --password <password>")
    data = json.loads(SESSION_PATH.read_text(encoding="utf-8"))
    user = auth_services.get_user_from_token(db, data["token"])
    if not user:
        raise SystemExit("Session expired. Run: app login again.")
    return user


def require_company(user: User, company_id: int | None = None) -> int:
    resolved = company_id or user.company_id
    if not resolved:
        raise SystemExit("No company selected for this user.")
    if user.company_id != resolved:
        raise SystemExit("Unauthorized access")
    return resolved


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="app", description="Agentic Enterprise Operating System CLI")
    sub = parser.add_subparsers(dest="area")

    login = sub.add_parser("login")
    login.add_argument("--email", required=True)
    login.add_argument("--password", required=True)

    register = sub.add_parser("register")
    register.add_argument("--name", required=True)
    register.add_argument("--email", required=True)
    register.add_argument("--password", required=True)
    register.add_argument("--phone")

    sub.add_parser("logout")
    sub.add_parser("me")
    sub.add_parser("demo-seed")

    company = sub.add_parser("company")
    company_sub = company.add_subparsers(dest="action")
    company_register = company_sub.add_parser("register")
    company_register.add_argument("--company-name", required=True)
    company_register.add_argument("--business-type", required=True)
    company_register.add_argument("--industry")
    company_register.add_argument("--country")
    company_register.add_argument("--state")
    company_register.add_argument("--city")
    company_register.add_argument("--website")
    company_register.add_argument("--company-size", type=int, default=0)
    company_register.add_argument("--owner-name", required=True)
    company_register.add_argument("--email", required=True)
    company_register.add_argument("--password", required=True)
    company_register.add_argument("--owner-role", default="CEO")
    company_register.add_argument("--phone")
    company_register.add_argument("--profile-photo")
    company_register.add_argument("--server-type")
    company_register.add_argument("--storage-type")
    company_register.add_argument("--provider")
    company_sub.add_parser("list")
    company_join = company_sub.add_parser("join")
    company_join.add_argument("--full-name", required=True)
    company_join.add_argument("--email", required=True)
    company_join.add_argument("--password")
    company_join.add_argument("--phone")
    company_join.add_argument("--company-code", required=True)
    company_join.add_argument("--department", required=True)
    company_join.add_argument("--role", required=True)
    company_join.add_argument("--reason")
    company_join.add_argument("--reports-to", type=int)
    infrastructure = company_sub.add_parser("infrastructure")
    infrastructure.add_argument("--company-id", type=int)
    infrastructure_sub = infrastructure.add_subparsers(dest="infra_action")
    server = infrastructure_sub.add_parser("server")
    server.add_argument("--name", default="Primary Server")
    server.add_argument("--server-type", required=True)
    server.add_argument("--provider")
    server.add_argument("--host")
    server.add_argument("--port", type=int)
    server.add_argument("--credential-reference")
    server.add_argument("--connection-method", default="ssh")
    storage = infrastructure_sub.add_parser("storage")
    storage.add_argument("--name", default="Primary Storage")
    storage.add_argument("--storage-type", required=True)
    storage.add_argument("--provider")
    storage.add_argument("--capacity")
    storage.add_argument("--credential-reference")
    storage.add_argument("--connection-method", default="api")
    device = infrastructure_sub.add_parser("device")
    device.add_argument("--device-type", required=True)
    device.add_argument("--interface", required=True)
    device.add_argument("--disabled", action="store_true")
    device.add_argument("--notes")
    infrastructure_sub.add_parser("list")

    employee = sub.add_parser("employee")
    employee_sub = employee.add_subparsers(dest="action")
    employee_list = employee_sub.add_parser("list")
    employee_list.add_argument("--company-id", type=int)

    hr = sub.add_parser("hr")
    hr_sub = hr.add_subparsers(dest="action")
    hr_sub.add_parser("join-requests")
    hr_sub.add_parser("attendance")
    hr_sub.add_parser("leaves")

    task = sub.add_parser("task")
    task_sub = task.add_subparsers(dest="action")
    task_create = task_sub.add_parser("create")
    task_create.add_argument("--title", required=True)
    task_create.add_argument("--assigned-to", type=int, required=True)
    task_create.add_argument("--description")
    task_create.add_argument("--priority", default="medium")
    task_create.add_argument("--deadline")
    task_create.add_argument("--company-id", type=int)
    task_assign = task_sub.add_parser("assign")
    task_assign.add_argument("--title", required=True)
    task_assign.add_argument("--assigned-to", type=int, required=True)
    task_assign.add_argument("--description")
    task_assign.add_argument("--priority", default="medium")
    task_assign.add_argument("--deadline")
    task_assign.add_argument("--company-id", type=int)
    task_list = task_sub.add_parser("list")
    task_list.add_argument("--company-id", type=int)

    finance = sub.add_parser("finance")
    finance_sub = finance.add_subparsers(dest="section")
    for section in ("revenue", "expense"):
        section_parser = finance_sub.add_parser(section)
        section_sub = section_parser.add_subparsers(dest="action")
        add = section_sub.add_parser("add")
        add.add_argument("--amount", type=float, required=True)
        add.add_argument("--category", required=True)
        add.add_argument("--source")
        add.add_argument("--payment-method")
        add.add_argument("--description")
        add.add_argument("--company-id", type=int)
    finance_summary = finance_sub.add_parser("summary")
    finance_summary.add_argument("--company-id", type=int)

    agent = sub.add_parser("agent")
    agent_sub = agent.add_subparsers(dest="action")
    agent_run = agent_sub.add_parser("run")
    agent_run.add_argument("agent_type")
    agent_run.add_argument("--company-id", type=int)
    agent_sub.add_parser("list")

    report = sub.add_parser("report")
    report_sub = report.add_subparsers(dest="action")
    report_generate = report_sub.add_parser("generate")
    report_generate.add_argument("--type", default="company_performance")
    report_generate.add_argument("--format", default="json")
    report_generate.add_argument("--company-id", type=int)

    security = sub.add_parser("security")
    security_sub = security.add_subparsers(dest="action")
    security_logs = security_sub.add_parser("logs")
    security_logs.add_argument("--company-id", type=int)
    security_overview = security_sub.add_parser("overview")
    security_overview.add_argument("--company-id", type=int)

    notifications = sub.add_parser("notifications")
    notifications_sub = notifications.add_subparsers(dest="action")
    notifications_list = notifications_sub.add_parser("list")
    notifications_list.add_argument("--tab")

    command = sub.add_parser("command")
    command_sub = command.add_subparsers(dest="action")
    ask = command_sub.add_parser("ask")
    ask.add_argument("query")
    ask.add_argument("--company-id", type=int)
    workflow = command_sub.add_parser("workflow")
    workflow.add_argument("workflow")
    workflow.add_argument("--company-id", type=int)
    command_home = command_sub.add_parser("home")
    command_home.add_argument("--company-id", type=int)

    return parser


def handle(args: argparse.Namespace) -> Any:
    with SessionLocal() as db:
        if args.area == "demo-seed":
            return seed_technova(db)
        if args.area == "login":
            user = auth_services.login(db, type("Login", (), {"email": args.email, "password": args.password})())
            if not user:
                raise SystemExit("Invalid credentials")
            save_session(user)
            return {"message": "Logged in", "user": user, "workspace": get_workspace_routing(db, user.user_id)}
        if args.area == "logout":
            user = load_user(db)
            auth_services.logout(db, user.user_id)
            if SESSION_PATH.exists():
                SESSION_PATH.unlink()
            return {"message": "Logged out"}
        if args.area == "register":
            return auth_services.signup(db, SignupRequest(full_name=args.name, email=args.email, password=args.password, phone=args.phone))
        if args.area == "me":
            user = load_user(db)
            return {"user": user, "workspace": get_workspace_routing(db, user.user_id)}

        if args.area == "company" and args.action == "register":
            result = company_services.register_company(db, CompanyRegistrationRequest(
                company_name=args.company_name,
                business_type=args.business_type,
                industry=args.industry,
                country=args.country,
                state=args.state,
                city=args.city,
                website=args.website,
                company_size=args.company_size,
                owner_name=args.owner_name,
                email=args.email,
                password=args.password,
                owner_role=args.owner_role,
                phone=args.phone,
                profile_photo=args.profile_photo,
                server_type=args.server_type,
                storage_type=args.storage_type,
                provider=args.provider
            ))
            save_session(result["owner"])
            return result
        if args.area == "company" and args.action == "list":
            return company_services.list_companies(db)
        if args.area == "company" and args.action == "join":
            return hr_services.create_employee_join_request(db, EmployeeOnboardingRequest(full_name=args.full_name, email=args.email, password=args.password, phone=args.phone, company_code=args.company_code, department=args.department, role=args.role, reports_to=args.reports_to, reason=args.reason))

        user = load_user(db)
        company_id = require_company(user, getattr(args, "company_id", None))

        if args.area == "company" and args.action == "infrastructure" and args.infra_action == "list":
            return company_services.infrastructure_summary(db, company_id)
        if args.area == "company" and args.action == "infrastructure" and args.infra_action == "server":
            return company_services.configure_server(db, InfrastructureConnectionCreate(company_id=company_id, name=args.name, server_type=args.server_type, provider=args.provider, host=args.host, port=args.port, credential_reference=args.credential_reference, connection_method=args.connection_method), configured_by=user.user_id)
        if args.area == "company" and args.action == "infrastructure" and args.infra_action == "storage":
            return company_services.configure_storage(db, StorageConnectionCreate(company_id=company_id, name=args.name, storage_type=args.storage_type, provider=args.provider, capacity=args.capacity, credential_reference=args.credential_reference, connection_method=args.connection_method), configured_by=user.user_id)
        if args.area == "company" and args.action == "infrastructure" and args.infra_action == "device":
            return company_services.configure_device_access(db, DeviceAccessProfileCreate(company_id=company_id, device_type=args.device_type, interface=args.interface, enabled=not args.disabled, notes=args.notes))

        if args.area == "employee" and args.action == "list":
            return user_services.list_users(db, company_id)
        if args.area == "hr" and args.action == "join-requests":
            return hr_services.list_join_requests(db, company_id)
        if args.area == "hr" and args.action == "attendance":
            return hr_services.list_attendance(db)
        if args.area == "hr" and args.action == "leaves":
            return hr_services.list_leaves(db)
        if args.area == "task" and args.action in {"create", "assign"}:
            return task_services.assign_task(db, TaskCreate(company_id=company_id, assigned_by=user.user_id, assigned_to=args.assigned_to, title=args.title, description=args.description, priority=args.priority, deadline=args.deadline))
        if args.area == "task" and args.action == "list":
            dashboard = get_workspace_routing(db, user.user_id)["dashboard_type"]
            assigned_to = user.user_id if dashboard in {"employee", "intern"} else None
            return task_services.list_tasks(db, company_id, assigned_to=assigned_to)
        if args.area == "finance" and args.section in {"revenue", "expense"} and args.action == "add":
            return finance_services.create_finance_entry(db, FinanceCreate(company_id=company_id, type=args.section, category=args.category, amount=args.amount, source=args.source, payment_method=args.payment_method, description=args.description, created_by=user.user_id))
        if args.area == "finance" and args.section == "summary":
            return finance_services.finance_summary(db, company_id)
        if args.area == "agent" and args.action == "run":
            return agent_services.run_agent(db, AgentRunRequest(company_id=company_id, agent_type=args.agent_type, trigger_type="manual", triggered_by=user.user_id))
        if args.area == "agent" and args.action == "list":
            return agent_services.monitoring_dashboard(db, company_id)
        if args.area == "report" and args.action == "generate":
            return report_services.generate_report(db, ReportGenerate(company_id=company_id, report_type=args.type, generated_by=user.user_id, export_format=args.format))
        if args.area == "security" and args.action == "logs":
            return security_services.list_audit_logs(db, company_id=company_id)
        if args.area == "security" and args.action == "overview":
            return security_services.security_overview(db, company_id)
        if args.area == "notifications" and args.action == "list":
            return notification_services.list_notifications(db, user.user_id, tab=args.tab)
        if args.area == "command" and args.action == "ask":
            return command_services.query_command(db, user, CommandQueryRequest(company_id=company_id, query=args.query))
        if args.area == "command" and args.action == "workflow":
            return command_services.run_workflow(db, user, CommandWorkflowRun(company_id=company_id, workflow=args.workflow))
        if args.area == "command" and args.action == "home":
            return command_services.command_center_home(db, company_id, user)
    raise SystemExit("Unknown command. Run: app --help")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.area:
        parser.print_help()
        return 1
    try:
        emit(handle(args))
        return 0
    except SystemExit as exc:
        if isinstance(exc.code, str):
            print(exc.code, file=sys.stderr)
            return 1
        return int(exc.code or 0)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
