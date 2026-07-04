# Agentic Enterprise Operating System

Agentic Enterprise Operating System is a multi-interface enterprise platform with role-based workspaces, operational workflows, analytics, security, notifications, and a Python-based agent orchestration engine.

## Engineering Stack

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
- SQLAlchemy

Database:

- PostgreSQL for production
- SQLite-compatible local MVP/demo database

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

Web and CLI are equal interfaces. Both use the same backend APIs, database, business logic, permissions, workflows, reports, notifications, security layer, and agent engine.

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

## Structure

```text
backend/
  main.py
  config/
  database/
  auth/
  command/
  company/
  users/
  roles/
  tasks/
  finance/
  hr/
  notifications/
  reports/
  security/
  agents/
  utils/
```

Each business module contains:

- `routes.py`: API endpoints
- `services.py`: business logic and database operations

## Run

Install dependencies:

```powershell
pip install -r backend/requirements.txt
```

Initialize the SQLite MVP database:

```powershell
python backend/database/init_db.py
```

Start the API:

```powershell
uvicorn backend.main:app --reload --port 8000
```

Health check:

```text
GET http://localhost:8000/health
```

API prefix:

```text
/api/v1
```

## Frontend Connection

The Next.js frontend calls FastAPI through:

```text
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

If the environment variable is not set, the frontend defaults to `http://localhost:8000/api/v1`.

Login flow:

```text
Frontend Login -> POST /api/v1/auth/login -> Validate User -> Fetch Role + Permissions -> Return Workspace -> Redirect to role dashboard
```

## Equal Web + CLI Interfaces

The platform supports two equal interfaces:

- Web interface for dashboards, charts, and visual workflows.
- CLI interface for commands, scripts, and terminal workflows.

Both interfaces share the same backend services, database, permissions, workflows, reports, notifications, security monitoring, and agent engine.

CLI launcher from the project root:

```powershell
python app.py login --email ceo@technova.example --password demo
python app.py employee list
python app.py task create --title "Prepare launch notes" --assigned-to 13 --priority high
python app.py company infrastructure list
python app.py company infrastructure server --name "Demo VPS" --server-type VPS --provider DigitalOcean --host 203.0.113.10 --port 22
python app.py company infrastructure storage --name "Demo Dropbox" --storage-type cloud_storage --provider Dropbox --capacity 2TB --connection-method oauth
python app.py finance revenue add --amount 50000 --category "New Sales"
python app.py agent run finance
python app.py report generate --type company_performance
python app.py security overview
python app.py command ask "Why are sales down?"
```

Demo seed:

```powershell
python app.py demo-seed
```

Parity smoke test:

```powershell
python -m backend.tests.phase5_parity
```

See `PHASE5_DEMO.md` for the full demo and deployment checklist.

Authentication and onboarding APIs:

- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`
- `POST /api/v1/company/register`
- `GET /api/v1/companies`
- `GET /api/v1/company/{company_id}`
- `POST /api/v1/join-request/create`
- `GET /api/v1/join-requests`
- `PATCH /api/v1/join-request/approve?request_id=...`
- `PATCH /api/v1/join-request/reject?request_id=...`

New passwords are stored as PBKDF2 hashes. Login and registration return a signed bearer token; `/auth/me` resolves the current user, role, workspace, permissions, company, and department from that token.

## Infrastructure Flexibility

Infrastructure APIs:

- `GET /api/v1/company/{company_id}/infrastructure`
- `POST /api/v1/company/infrastructure/server`
- `POST /api/v1/company/infrastructure/storage`
- `POST /api/v1/company/infrastructure/device`

Companies can configure existing local, on-prem, VPS, dedicated, private datacenter, cloud, and hybrid server environments. Storage supports local storage, NAS, SSD/HDD arrays, object storage, cloud storage, and hybrid storage. Device access profiles support desktop, laptop, mobile, tablet, CLI terminal, and industrial device usage across web, CLI, API, and future mobile app interfaces.

Credentials are stored as credential references for the MVP so deployments can point at a vault, secret manager, or company-owned credential store without forcing one infrastructure model.

## Agent Command Center

Command center APIs:

- `GET /api/v1/command?company_id=...`
- `POST /api/v1/command/query`
- `POST /api/v1/command/workflow/run`
- `GET /api/v1/insights?company_id=...`

The command center is the central intelligence hub for the platform. It provides assistant chat responses, suggested prompts, role-scoped insights, agent status monitoring, workflow triggers, charts, forecasts, and decision recommendations.

Supported command workflows:

- `generate_report`
- `run_risk_analysis`
- `forecast_revenue`

Role access is scoped by workspace:

- CEO: full intelligence hub
- CFO: finance intelligence, forecasts, finance reports
- HR: workforce analytics and HR summaries
- Manager / Team Lead: productivity and team execution insights
- Employee / Intern: limited personal workspace insights

## Role-Based Workspace Routing

Workspace API:

- `GET /api/v1/workspace/config`

Pass the login token as `Authorization: Bearer <token>`. The response includes:

- `dashboard_type`
- `sidebar_items`
- `permissions`
- `access_levels`
- `workspace`
- `role_code`
- `department`
- `user`
- `company`

Protected APIs validate bearer tokens and role permissions. Unauthorized role access returns:

```json
{
  "success": false,
  "message": "Unauthorized access"
}
```

Custom roles can be created with:

- `POST /api/v1/roles/custom`

## Company Hierarchy

Hierarchy APIs:

- `GET /api/v1/hierarchy?company_id=...`
- `POST /api/v1/hierarchy/create`
- `PATCH /api/v1/hierarchy/update`
- `GET /api/v1/org-chart?company_id=...`

The hierarchy engine supports reporting managers, departments, roles, employee level, approval level, approval rights, custom roles, org-chart generation, and approval chains for leaves, tasks, payroll, expenses, and join requests.

## HR Management

Employee APIs:

- `GET /api/v1/employees?company_id=...`
- `GET /api/v1/employee/{user_id}`
- `PATCH /api/v1/employee/update?user_id=...`
- `GET /api/v1/hr/payroll`
- `POST /api/v1/employee/lifecycle`
- `GET /api/v1/employee/lifecycle`

Attendance APIs:

- `POST /api/v1/attendance/check-in`
- `POST /api/v1/attendance/check-out`
- `GET /api/v1/attendance`

Leave APIs:

- `POST /api/v1/leave/request`
- `PATCH /api/v1/leave/approve?leave_id=...`
- `PATCH /api/v1/leave/reject?leave_id=...`
- `GET /api/v1/leave`

Hiring APIs:

- `POST /api/v1/jobs/create`
- `GET /api/v1/jobs`
- `POST /api/v1/candidate/add`
- `PATCH /api/v1/candidate/update?candidate_id=...`

Meeting APIs:

- `POST /api/v1/meetings/create`
- `GET /api/v1/meetings`

The HR system manages employees, attendance, leave requests, meetings, hiring pipeline, payroll visibility for HR, and lifecycle events from joined through promotion, transfer, resignation, termination, and exit.

Seeded demo users include:

- `maya@greengalaxy.example` -> Owner / CEO workspace
- `rohan@greengalaxy.example` -> CFO workspace
- `asha@greengalaxy.example` -> HR workspace

## Reports + Analytics

Reports APIs:

- `GET /api/v1/reports?company_id=...`
- `GET /api/v1/reports/{report_id}`
- `POST /api/v1/reports/generate`
- `DELETE /api/v1/reports/{report_id}`
- `GET /api/v1/analytics?company_id=...`

The reports engine generates company performance, finance, HR, task productivity, department, personal, and agent-insight reports. It includes trend analytics for revenue, expenses, attendance, hiring, and productivity, plus export metadata for JSON, PDF, CSV, and Excel workflows.

Role access is scoped by workspace:

- CEO: all reports and full analytics
- CFO: finance, payroll, profit/loss, cash-flow, revenue, and expense reports
- HR: HR, attendance, leave, hiring, department, task, and payroll reports
- Manager / Team Lead: team task and department reports
- Employee / Intern: personal reports only

## Security + Audit Logs

Security APIs:

- `GET /api/v1/security?company_id=...`
- `GET /api/v1/security/alerts?company_id=...`

Audit APIs:

- `GET /api/v1/audit-logs?company_id=...`
- `GET /api/v1/audit-logs/{log_id}`

The security system tracks access control, audit logs, activity, security monitoring, risk alerts, and compliance readiness. Audit records include user, company, action, module, status, timestamp, IP address, and metadata. Auth events and permission denials are logged automatically.

Access is limited to CEO, admin/security workspaces, full-company-access roles, and roles with `manage_security`.

## Flow

Frontend -> API route -> Service layer -> SQLAlchemy models/session -> SQLite/PostgreSQL -> Response

## Task + Notification Engine

Task APIs:

- `POST /api/v1/task/create`
- `POST /api/v1/tasks/create`
- `GET /api/v1/tasks`
- `GET /api/v1/tasks/{task_id}`
- `GET /api/v1/task/{task_id}`
- `PATCH /api/v1/task/update?task_id=...&changed_by=...`
- `PATCH /api/v1/tasks/update?task_id=...&changed_by=...`
- `PATCH /api/v1/task/status?task_id=...`
- `PATCH /api/v1/tasks/status?task_id=...`
- `DELETE /api/v1/task?task_id=...`
- `POST /api/v1/task/{task_id}/comments`
- `GET /api/v1/task/{task_id}/history`
- `GET /api/v1/task/dashboard`

Workflow APIs:

- `GET /api/v1/workflows?company_id=...`
- `POST /api/v1/workflow/create`
- `PATCH /api/v1/workflow/update`
- `POST /api/v1/workflow/run`

The task system supports assignment, deadlines, low/medium/high/critical priority, pending/assigned/in-progress/blocked/review/completed/overdue style execution states, progress percentage, completion notes, comments, attachments, task history, manager approval flow, role-based task visibility, and workflow automation for events such as candidate hired and leave approved.

Notification APIs:

- `GET /api/v1/notifications`
- `GET /api/v1/notifications/{notification_id}`
- `PATCH /api/v1/notifications/read`
- `PATCH /api/v1/notifications/archive`
- `PATCH /api/v1/notifications/{notification_id}/read`
- `DELETE /api/v1/notifications/{notification_id}`
- `PATCH /api/v1/notification/read?notification_id=...`
- `DELETE /api/v1/notification?notification_id=...`

The notification center supports in-app real-time-style feeds, priority levels (`low`, `medium`, `high`, `critical`), history states (`unread`, `read`, `archived`), and delivery-channel metadata. Current delivery is `in_app`; future channel metadata is prepared for email, SMS, and push.

Notification types include task, HR, finance, security, agent, system, and meeting notifications. Tabs are supported through `tab=all`, `tab=unread`, `tab=critical`, `tab=tasks`, `tab=meetings`, `tab=finance`, `tab=hr`, `tab=security`, `tab=agents`, and `tab=system`.

## Finance System

Finance APIs:

- `POST /api/v1/finance/create`
- `GET /api/v1/finance?company_id=...`
- `PATCH /api/v1/finance/update?finance_id=...`
- `DELETE /api/v1/finance?finance_id=...`
- `PATCH /api/v1/finance/approve?finance_id=...`
- `GET /api/v1/finance/summary/{company_id}`
- `GET /api/v1/finance/profit-loss/{company_id}?period=daily|monthly|yearly`
- `GET /api/v1/finance/dashboard/{company_id}`
- `POST /api/v1/finance/reports`
- `GET /api/v1/finance/reports?company_id=...`
- `POST /api/v1/finance/reports/generate`

Payroll APIs:

- `POST /api/v1/payroll/create`
- `GET /api/v1/payroll`
- `PATCH /api/v1/payroll/process?payroll_id=...`

The finance system supports manual revenue, expense, cost, salary, invoice, receipt, and proof entries; approval workflow states for manager/CFO/CEO/rejection; profit/loss and cash-flow summaries; payroll processing with processor and CFO approver metadata; and role-aware access for CEO, CFO, finance team, and employee payslip views.

## Agent Architecture

Agent APIs:

- `GET /api/v1/agents?company_id=...`
- `GET /api/v1/agents/{agent_id}`
- `POST /api/v1/agents/run`
- `PATCH /api/v1/agents/status`
- `GET /api/v1/agents/monitoring?company_id=...`
- `GET /api/v1/agent/{agent_id}`
- `POST /api/v1/agent/run`
- `PATCH /api/v1/agent/status`
- `GET /api/v1/agents/command-center/{company_id}`
- `GET /api/v1/agents/workflow/{company_id}`
- `POST /api/v1/agents/run-all/{company_id}`

The production-ready MVP agent layer supports event, scheduled, and manual triggers. It includes task, HR, finance, risk, reporting, notification, and assistant agents, plus architecture-compatible classification and security agents. Agents update monitoring fields for status, health, last run, last trigger, last error, tasks processed, alerts generated, last insight, and last action.

Example trigger payload:

```json
{
  "company_id": 1,
  "trigger_type": "event",
  "trigger_event": "expense_spike",
  "triggered_by": 1
}
```

Assistant Agent accepts business queries through `payload.query`, such as "Why are sales down?", "Show top risks", or "Forecast next quarter".
