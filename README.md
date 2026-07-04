# Agentic Enterprise Operating System

Agentic Enterprise Operating System is a full-stack company operating platform with equal Web and CLI interfaces, role-based workspaces, HR, finance, tasks, reports, notifications, security, infrastructure configuration, and a Python-based agent command center.

## Stack

- Frontend Web: Next.js, Tailwind CSS, shadcn/ui-style components, Recharts, Lucide icons, Framer Motion
- CLI: Python
- Backend: FastAPI, Python, SQLAlchemy
- Database: PostgreSQL for production, SQLite-compatible demo database
- Auth: JWT, RBAC
- Agents: Python orchestration engine

## Local Setup

1. Copy environment file:

```powershell
Copy-Item .env.example .env
```

2. Install backend dependencies:

```powershell
pip install -r backend/requirements.txt
python backend/database/migrate.py
```

3. Start backend:

```powershell
uvicorn backend.main:app --reload --port 8000
```

4. Install frontend dependencies and start web app:

```powershell
cd frontend
pnpm install
pnpm dev
```

5. Seed demo data:

```powershell
python app.py demo-seed
```

6. Use CLI:

```powershell
python app.py login --email ceo@technova.example --password demo
python app.py command ask "Why are sales down?"
```

## Demo Accounts

```text
CEO: ceo@technova.example / demo
CFO: cfo@technova.example / demo
HR: hr@technova.example / demo
Manager: manager@technova.example / demo
Employee: employee@technova.example / demo
```

## Docker

```powershell
docker compose up --build
```

Services:

- Web: http://localhost:8501
- Backend API: http://localhost:8000
- API health: http://localhost:8000/health

## Parity Test

```powershell
python -m backend.tests.phase5_parity
```

## Documentation

- `docs/architecture.md`
- `docs/demo.md`
- `backend/README.md`
- `database/README.md`
