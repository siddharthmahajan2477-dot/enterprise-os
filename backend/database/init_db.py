from __future__ import annotations

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "enterprise_os.sqlite3"
SCHEMA_PATH = BASE_DIR / "schema.sql"
SEED_PATH = BASE_DIR / "seed.sql"


def initialize_database(db_path: Path = DEFAULT_DB_PATH, seed: bool = True) -> Path:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON;")
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        if seed:
            connection.executescript(SEED_PATH.read_text(encoding="utf-8"))
        connection.commit()
    return db_path


def validate_database(db_path: Path = DEFAULT_DB_PATH) -> dict[str, int]:
    expected_tables = [
        "companies",
        "infrastructure_connections",
        "storage_connections",
        "device_access_profiles",
        "users",
        "departments",
        "roles",
        "permissions",
        "join_requests",
        "tasks",
        "task_comments",
        "task_history",
        "meetings",
        "attendance",
        "leaves",
        "payroll",
        "finance",
        "notifications",
        "agents",
        "reports",
        "audit_logs",
    ]
    with sqlite3.connect(db_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON;")
        counts = {}
        for table_name in expected_tables:
            counts[table_name] = connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        violations = connection.execute("PRAGMA foreign_key_check;").fetchall()
        if violations:
            raise RuntimeError(f"Foreign key violations detected: {violations}")
    return counts


if __name__ == "__main__":
    database_path = initialize_database()
    table_counts = validate_database(database_path)
    print(f"Database initialized: {database_path}")
    for table, count in table_counts.items():
        print(f"{table}: {count}")
