# Agentic Enterprise Operating System Architecture

## Tech Stack

Frontend Web:

- Next.js
- Tailwind CSS
- shadcn/ui
- Recharts
- Lucide icons
- Framer Motion

CLI:

- Python

Backend:

- FastAPI
- Python

Database:

- PostgreSQL for production
- SQLite-compatible local database for MVP/demo execution

Auth:

- JWT
- RBAC

Agents:

- Python-based orchestration engine

## System Architecture

```text
Web Interface (Next.js)
CLI Interface (Python CLI)
        |
        v
Backend API Layer
        |
        v
Core Services Layer
├── Auth Service
├── Company Service
├── HR Service
├── Finance Service
├── Task Service
├── Reports Service
├── Notification Service
├── Security Service
├── Agent Service
        |
        v
Database Layer
├── PostgreSQL
├── Storage Connectors
        |
        v
Agent Engine
```

Web and CLI are equal interfaces. Neither is primary or secondary. Both connect to the same backend services, database, permissions, workflows, notifications, security layer, reporting layer, and agent engine.

## Implementation Order

Phase 1:

- Core architecture setup
- Backend setup
- Database setup

Phase 2:

- Authentication
- Company registration
- Join workflow

Phase 3:

- Role-based dashboards
- HR
- Tasks

Phase 4:

- Finance
- Reports
- Security
- Notifications

Phase 5:

- Agent Engine
- Command Center

Phase 6:

- CLI parity
- Testing
- Deployment
