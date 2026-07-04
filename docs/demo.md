# Agentic Enterprise Operating System Demo, Testing, and Deployment

Agentic Enterprise Operating System supports two equal interfaces:

- Web interface: dashboards, visual workflows, charts, and role workspaces.
- CLI interface: commands, scripts, terminal workflows, and JSON output.

Both interfaces use the same backend services, SQLite/PostgreSQL-ready database, permissions, workflows, reports, notifications, security logs, and agent engine.

## Demo Data

Demo data is strictly for testing, judging, presentation, and demo purposes only.

Seed TechNova:

```powershell
python app.py demo-seed
```

Demo credentials:

```text
CEO: ceo@technova.example / demo
CFO: cfo@technova.example / demo
HR: hr@technova.example / demo
Manager: manager@technova.example / demo
Employee: employee@technova.example / demo
```

Demo IDs:

```text
TNCEO001
TNCFO001
TNHR001
TNMGR001
TNEMP000001
```

## CLI Demo

Run commands from the project root.

```powershell
python app.py login --email ceo@technova.example --password demo
python app.py me
python app.py employee list
python app.py company infrastructure list
python app.py task list
python app.py finance summary
python app.py agent run finance
python app.py report generate --type company_performance
python app.py security overview
python app.py notifications list --tab critical
python app.py command ask "Why are sales down?"
```

More command examples:

```powershell
python app.py company register --company-name "DemoCo" --business-type "Startup" --owner-name "Demo Owner" --email owner@demo.example --password demo
python app.py company join --full-name "New User" --email new@technova.example --password demo --company-code TN --department Engineering --role Employee
python app.py company infrastructure server --name "Demo VPS" --server-type VPS --provider DigitalOcean --host 203.0.113.10 --port 22
python app.py company infrastructure storage --name "Demo Dropbox" --storage-type cloud_storage --provider Dropbox --capacity 2TB --connection-method oauth
python app.py company infrastructure device --device-type industrial_device --interface api --notes "Factory terminal API access"
python app.py task create --title "Prepare launch notes" --assigned-to 13 --priority high
python app.py finance revenue add --amount 50000 --category "New Sales"
python app.py finance expense add --amount 12000 --category "Cloud"
python app.py command workflow forecast_revenue
```

## Web Demo Flow

Use the Next.js interface for the visual demo:

```powershell
cd frontend
pnpm install
pnpm dev
```

Use the FastAPI backend:

```powershell
pip install -r backend/requirements.txt
python backend/database/migrate.py
uvicorn backend.main:app --reload --port 8000
```

Suggested presentation flow:

```text
Landing
-> Signup
-> Login
-> Role dashboard
-> HR
-> Finance
-> Tasks
-> Agents
-> Command Center
-> CLI Demo
```

## Parity Test

Run the parity smoke test:

```powershell
python -m backend.tests.phase5_parity
```

The test verifies:

- TechNova demo seed
- CLI login
- Infrastructure connection profiles
- Finance summary parity with backend service output
- Task creation through backend service and CLI
- Command center query
- Security overview
- Notification center

## Deployment Checklist

- Run database migration.
- Seed demo data only in demo/testing environments.
- Start backend API.
- Start or deploy Next.js frontend.
- Expose CLI launcher or package `backend.cli.app`.
- Verify both interfaces use the same API/database environment.
- Run parity smoke test before presentation.

Production notes:

- Replace SQLite with PostgreSQL by changing the database URL.
- Keep demo seed out of production startup.
- Configure secure token secrets and CORS origins.
- Add real email/SMS/push providers when enabling non-MVP notification channels.
