from __future__ import annotations

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "enterprise_os.sqlite3"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def column_exists(connection: sqlite3.Connection, table: str, column: str) -> bool:
    return any(row[1] == column for row in connection.execute(f"PRAGMA table_info({table})"))


def table_sql(connection: sqlite3.Connection, table: str) -> str:
    row = connection.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
    return row[0] if row else ""


def rebuild_tasks_table_if_needed(connection: sqlite3.Connection) -> None:
    sql = table_sql(connection, "tasks")
    if "blocked" in sql and "critical" in sql:
        return
    connection.execute("PRAGMA foreign_keys = OFF;")
    connection.execute("ALTER TABLE tasks RENAME TO tasks_old")
    connection.execute(
        """
        CREATE TABLE tasks (
            task_id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER NOT NULL,
            assigned_by INTEGER NOT NULL,
            assigned_to INTEGER NOT NULL,
            assignment_type TEXT NOT NULL DEFAULT 'individual' CHECK (assignment_type IN ('individual', 'team', 'department')),
            target_department_id INTEGER,
            department_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent', 'critical')),
            deadline TEXT,
            status TEXT NOT NULL DEFAULT 'assigned' CHECK (status IN ('pending', 'assigned', 'accepted', 'in_progress', 'blocked', 'review', 'under_review', 'completed', 'approved', 'rejected', 'delayed', 'overdue')),
            progress INTEGER NOT NULL DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
            completion_notes TEXT,
            attachments TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT,
            FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
            FOREIGN KEY (assigned_by) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (assigned_to) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (target_department_id) REFERENCES departments(department_id) ON DELETE SET NULL,
            FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE SET NULL
        )
        """
    )
    old_columns = {row[1] for row in connection.execute("PRAGMA table_info(tasks_old)")}
    select_department = "department_id" if "department_id" in old_columns else "target_department_id"
    select_progress = "progress" if "progress" in old_columns else "CASE WHEN status IN ('completed', 'approved') THEN 100 WHEN status = 'in_progress' THEN 50 ELSE 0 END"
    select_completion = "completion_notes" if "completion_notes" in old_columns else "NULL"
    select_updated = "updated_at" if "updated_at" in old_columns else "NULL"
    connection.execute(
        f"""
        INSERT INTO tasks (
            task_id, company_id, assigned_by, assigned_to, assignment_type, target_department_id, department_id,
            title, description, priority, deadline, status, progress, completion_notes, attachments, created_at, updated_at
        )
        SELECT
            task_id,
            company_id,
            assigned_by,
            assigned_to,
            COALESCE(assignment_type, 'individual'),
            target_department_id,
            {select_department},
            title,
            description,
            CASE WHEN priority = 'urgent' THEN 'critical' ELSE priority END,
            deadline,
            CASE WHEN status = 'under_review' THEN 'review' WHEN status = 'delayed' THEN 'blocked' ELSE status END,
            {select_progress},
            {select_completion},
            attachments,
            created_at,
            {select_updated}
        FROM tasks_old
        """
    )
    connection.execute("DROP TABLE tasks_old")
    connection.execute("PRAGMA foreign_keys = ON;")


def migrate_database(db_path: Path = DEFAULT_DB_PATH) -> None:
    with sqlite3.connect(db_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON;")

        if not column_exists(connection, "tasks", "assignment_type"):
            connection.execute("ALTER TABLE tasks ADD COLUMN assignment_type TEXT NOT NULL DEFAULT 'individual'")
        if not column_exists(connection, "tasks", "target_department_id"):
            connection.execute("ALTER TABLE tasks ADD COLUMN target_department_id INTEGER")
        if not column_exists(connection, "tasks", "attachments"):
            connection.execute("ALTER TABLE tasks ADD COLUMN attachments TEXT")
        if not column_exists(connection, "tasks", "department_id"):
            connection.execute("ALTER TABLE tasks ADD COLUMN department_id INTEGER")
        if not column_exists(connection, "tasks", "progress"):
            connection.execute("ALTER TABLE tasks ADD COLUMN progress INTEGER NOT NULL DEFAULT 0")
        if not column_exists(connection, "tasks", "completion_notes"):
            connection.execute("ALTER TABLE tasks ADD COLUMN completion_notes TEXT")
        if not column_exists(connection, "tasks", "updated_at"):
            connection.execute("ALTER TABLE tasks ADD COLUMN updated_at TEXT")
        rebuild_tasks_table_if_needed(connection)
        if not column_exists(connection, "users", "password_hash"):
            connection.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
        if not column_exists(connection, "users", "session_token"):
            connection.execute("ALTER TABLE users ADD COLUMN session_token TEXT")
        if not column_exists(connection, "users", "level"):
            connection.execute("ALTER TABLE users ADD COLUMN level INTEGER NOT NULL DEFAULT 1")
        if not column_exists(connection, "users", "approval_level"):
            connection.execute("ALTER TABLE users ADD COLUMN approval_level INTEGER NOT NULL DEFAULT 1")
        if not column_exists(connection, "users", "employment_status"):
            connection.execute("ALTER TABLE users ADD COLUMN employment_status TEXT NOT NULL DEFAULT 'active'")
        if not column_exists(connection, "users", "joining_date"):
            connection.execute("ALTER TABLE users ADD COLUMN joining_date TEXT")
        if not column_exists(connection, "roles", "level"):
            connection.execute("ALTER TABLE roles ADD COLUMN level INTEGER NOT NULL DEFAULT 1")
        if not column_exists(connection, "roles", "approval_level"):
            connection.execute("ALTER TABLE roles ADD COLUMN approval_level INTEGER NOT NULL DEFAULT 1")
        if not column_exists(connection, "finance", "source"):
            connection.execute("ALTER TABLE finance ADD COLUMN source TEXT")
        if not column_exists(connection, "finance", "payment_method"):
            connection.execute("ALTER TABLE finance ADD COLUMN payment_method TEXT")
        if not column_exists(connection, "finance", "approved_by"):
            connection.execute("ALTER TABLE finance ADD COLUMN approved_by INTEGER")
        if not column_exists(connection, "finance", "transaction_date"):
            connection.execute("ALTER TABLE finance ADD COLUMN transaction_date TEXT")
        if not column_exists(connection, "finance", "report_period"):
            connection.execute("ALTER TABLE finance ADD COLUMN report_period TEXT")
        if not column_exists(connection, "payroll", "proof_file"):
            connection.execute("ALTER TABLE payroll ADD COLUMN proof_file TEXT")
        if not column_exists(connection, "payroll", "approval_status"):
            connection.execute("ALTER TABLE payroll ADD COLUMN approval_status TEXT NOT NULL DEFAULT 'pending'")
        if not column_exists(connection, "payroll", "processed_by"):
            connection.execute("ALTER TABLE payroll ADD COLUMN processed_by INTEGER")
        if not column_exists(connection, "payroll", "approved_by"):
            connection.execute("ALTER TABLE payroll ADD COLUMN approved_by INTEGER")
        if not column_exists(connection, "agents", "agent_type"):
            connection.execute("ALTER TABLE agents ADD COLUMN agent_type TEXT NOT NULL DEFAULT 'general'")
        if not column_exists(connection, "agents", "description"):
            connection.execute("ALTER TABLE agents ADD COLUMN description TEXT")
        if not column_exists(connection, "agents", "last_trigger"):
            connection.execute("ALTER TABLE agents ADD COLUMN last_trigger TEXT")
        if not column_exists(connection, "agents", "last_error"):
            connection.execute("ALTER TABLE agents ADD COLUMN last_error TEXT")
        if not column_exists(connection, "agents", "tasks_processed"):
            connection.execute("ALTER TABLE agents ADD COLUMN tasks_processed INTEGER NOT NULL DEFAULT 0")
        if not column_exists(connection, "agents", "alerts_generated"):
            connection.execute("ALTER TABLE agents ADD COLUMN alerts_generated INTEGER NOT NULL DEFAULT 0")
        if not column_exists(connection, "agents", "last_insight"):
            connection.execute("ALTER TABLE agents ADD COLUMN last_insight TEXT")
        if not column_exists(connection, "agents", "last_action"):
            connection.execute("ALTER TABLE agents ADD COLUMN last_action TEXT")
        if not column_exists(connection, "attendance", "working_hours"):
            connection.execute("ALTER TABLE attendance ADD COLUMN working_hours NUMERIC NOT NULL DEFAULT 0")
        if not column_exists(connection, "meetings", "time"):
            connection.execute("ALTER TABLE meetings ADD COLUMN time TEXT")
        if not column_exists(connection, "audit_logs", "module"):
            connection.execute("ALTER TABLE audit_logs ADD COLUMN module TEXT NOT NULL DEFAULT 'system'")
        if not column_exists(connection, "audit_logs", "status"):
            connection.execute("ALTER TABLE audit_logs ADD COLUMN status TEXT NOT NULL DEFAULT 'success'")
        if not column_exists(connection, "notifications", "priority"):
            connection.execute("ALTER TABLE notifications ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium'")
        if not column_exists(connection, "notifications", "channel"):
            connection.execute("ALTER TABLE notifications ADD COLUMN channel TEXT NOT NULL DEFAULT 'in_app'")

        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        connection.commit()


if __name__ == "__main__":
    migrate_database()
    print(f"Database migrated: {DEFAULT_DB_PATH}")
