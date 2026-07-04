# Agentic Enterprise Operating System Database

This folder contains the Phase 2 Step 1 relational database foundation.

## Files

- `schema.sql`: PostgreSQL-ready relational structure, currently runnable on SQLite for MVP/demo workflows.
- `seed.sql`: MVP seed data for companies, roles, users, HR requests, tasks, payroll, finance, agents, reports, and audit logs.
- `init_db.py`: Creates and validates a local SQLite database.

## Create the MVP/Demo Database

```powershell
python backend/database/init_db.py
```

The generated database is:

```text
backend/database/enterprise_os.sqlite3
```

## Core Tables

The schema implements:

`companies`, `infrastructure_connections`, `storage_connections`, `device_access_profiles`, `users`, `departments`, `roles`, `permissions`, `join_requests`, `tasks`, `meetings`, `attendance`, `leaves`, `payroll`, `finance`, `notifications`, `agents`, `reports`, and `audit_logs`.

## Production Notes

The schema uses clean foreign keys, status constraints, uniqueness rules, and indexes. For PostgreSQL, replace SQLite `INTEGER PRIMARY KEY AUTOINCREMENT` with identity columns or UUIDs, and move JSON-like text fields such as `participants` and `metadata` to `jsonb`.
