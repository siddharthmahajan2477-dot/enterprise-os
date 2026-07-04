import os
import shutil
import gzip
import datetime
from pathlib import Path

# Backup Configuration
BACKUP_DIR = Path(__file__).resolve().parents[2] / "backups"
MAX_BACKUP_RETENTION = 10


def create_backup():
    """
    Creates a database backup. Supports SQLite file compression or triggers PostgreSQL output instructions.
    """
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    database_url = os.getenv("DATABASE_URL", "")

    print(f"Starting database backup routine at {timestamp}...")

    # Case 1: PostgreSQL
    if database_url.startswith("postgresql"):
        backup_file = BACKUP_DIR / f"pg_backup_{timestamp}.sql"
        print(f"[PostgreSQL Mode] Backup target: {backup_file}")
        # Instruct the admin/orchestrator on pg_dump execution
        print(
            "Note: For production environments, trigger: "
            f"pg_dump {database_url} > {backup_file}"
        )
        # Dummy backup trigger for simulation validation
        backup_file.write_text(f"-- PostgreSQL Database Backup template executed at {timestamp}\n")
        return str(backup_file)

    # Case 2: SQLite (Default)
    else:
        # Resolve SQLite file location
        # sqlite:///backend/database/enterprise_os.sqlite3 or standard relative
        db_path_str = database_url.replace("sqlite:///", "")
        if not db_path_str:
            db_path_str = "backend/database/enterprise_os.sqlite3"

        db_file = Path(__file__).resolve().parents[2] / db_path_str
        if not db_file.exists():
            print(f"Error: SQLite source database not found at: {db_file}")
            return None

        backup_file = BACKUP_DIR / f"sqlite_backup_{timestamp}.sqlite3.gz"
        print(f"[SQLite Mode] Compressing database {db_file} -> {backup_file}")

        try:
            with open(db_file, "rb") as f_in:
                with gzip.open(backup_file, "wb") as f_out:
                    shutil.copyfileobj(f_in, f_out)
            print(f"Backup compressed successfully: {backup_file}")
            rotate_backups()
            return str(backup_file)
        except Exception as e:
            print(f"Failed to create SQLite backup: {e}")
            return None


def rotate_backups():
    """
    Removes older backups when retention size exceeds MAX_BACKUP_RETENTION limit.
    """
    backups = sorted(
        BACKUP_DIR.glob("*"),
        key=lambda x: x.stat().st_mtime
    )
    if len(backups) > MAX_BACKUP_RETENTION:
        to_delete = backups[:-MAX_BACKUP_RETENTION]
        for item in to_delete:
            try:
                item.unlink()
                print(f"Deleted old backup: {item.name}")
            except Exception as e:
                print(f"Failed to delete {item.name}: {e}")


if __name__ == "__main__":
    create_backup()
