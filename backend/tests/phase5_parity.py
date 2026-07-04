from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from sqlalchemy import select

from backend.database.models import Company, User
from backend.database.session import SessionLocal
from backend.demo.seed_technova import seed_technova
from backend.finance.services import finance_summary
from backend.tasks import services as task_services
from backend.utils.schemas import TaskCreate


ROOT = Path(__file__).resolve().parents[2]


def run_cli(*args: str) -> dict | list:
    completed = subprocess.run([sys.executable, "app.py", *args], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(completed.stdout)


def main() -> None:
    with SessionLocal() as db:
        seed_technova(db)
        company = db.scalar(select(Company).where(Company.company_code == "TN"))
        ceo = db.scalar(select(User).where(User.email == "ceo@technova.example"))
        employee = db.scalar(select(User).where(User.email == "employee@technova.example"))
        assert company and ceo and employee
        service_finance = finance_summary(db, company.company_id)
        employee_user_id = employee.user_id

    run_cli("login", "--email", "ceo@technova.example", "--password", "demo")
    cli_finance = run_cli("finance", "summary")
    assert cli_finance["revenue"] == service_finance["revenue"]
    assert cli_finance["profit"] == service_finance["profit"]

    stamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
    deadline = (datetime.now(UTC) + timedelta(days=2)).date().isoformat()
    cleanup_ids: list[int] = []
    with SessionLocal() as db:
        company = db.scalar(select(Company).where(Company.company_code == "TN"))
        ceo = db.scalar(select(User).where(User.email == "ceo@technova.example"))
        employee = db.scalar(select(User).where(User.email == "employee@technova.example"))
        direct_task = task_services.assign_task(
            db,
            TaskCreate(
                company_id=company.company_id,
                assigned_by=ceo.user_id,
                assigned_to=employee.user_id,
                title=f"Parity service task {stamp}",
                priority="high",
                deadline=deadline,
            ),
        )
        cleanup_ids.append(direct_task.task_id)

    cli_task = run_cli("task", "create", "--title", f"Parity CLI task {stamp}", "--assigned-to", str(employee_user_id), "--priority", "high", "--deadline", deadline)
    cleanup_ids.append(cli_task["task_id"])
    assert cli_task["status"] == "assigned"
    assert cli_task["priority"] == "high"
    assert cli_task["assigned_to"] == employee_user_id

    command = run_cli("command", "ask", "Forecast next month revenue")
    assert command["assistant"]["focus"] == "forecast"
    security = run_cli("security", "overview")
    assert "monitoring" in security and "compliance" in security
    notifications = run_cli("notifications", "list", "--tab", "critical")
    assert isinstance(notifications, list)
    infrastructure = run_cli("company", "infrastructure", "list")
    assert "hybrid_server" in infrastructure["supported_server_types"]
    assert "cloud_storage" in infrastructure["supported_storage_types"]
    assert "cli_terminal" in infrastructure["supported_device_types"]

    with SessionLocal() as db:
        for task_id in cleanup_ids:
            task_services.delete_task(db, task_id)

    print("Phase 5 parity smoke passed")


if __name__ == "__main__":
    main()
