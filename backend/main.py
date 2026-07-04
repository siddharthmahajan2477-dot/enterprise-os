from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.agents.routes import agent_router, router as agents_router
from backend.auth.routes import router as auth_router
from backend.command.routes import command_router, insights_router
from backend.company.routes import router as company_router
from backend.config.settings import get_settings
from backend.database import models
from backend.database.session import Base, engine
from backend.finance.routes import payroll_router, router as finance_router
from backend.hr.routes import attendance_router, employee_router, hiring_router, join_router, leave_router, meeting_router, router as hr_router
from backend.hierarchy.routes import router as hierarchy_router
from backend.notifications.routes import router as notifications_router
from backend.reports.routes import analytics_router, router as reports_router
from backend.roles.routes import router as roles_router
from backend.security.routes import audit_router, security_router
from backend.tasks.routes import router as tasks_router
from backend.users.routes import router as users_router
from backend.workspace.routes import router as workspace_router


import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("backend.log", encoding="utf-8")
    ]
)
logger = logging.getLogger("enterprise-os")

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing enterprise-os database schema...")
    _ = models
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="Backend API for the Agentic Enterprise Operating System.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
def health_check():
    return {"status": "ok", "service": settings.app_name, "environment": settings.environment}


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    if isinstance(exc.detail, dict) and exc.detail.get("success") is False:
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(command_router, prefix=settings.api_prefix)
app.include_router(insights_router, prefix=settings.api_prefix)
app.include_router(company_router, prefix=settings.api_prefix)
app.include_router(users_router, prefix=settings.api_prefix)
app.include_router(roles_router, prefix=settings.api_prefix)
app.include_router(tasks_router, prefix=settings.api_prefix)
app.include_router(finance_router, prefix=settings.api_prefix)
app.include_router(payroll_router, prefix=settings.api_prefix)
app.include_router(hr_router, prefix=settings.api_prefix)
app.include_router(join_router, prefix=settings.api_prefix)
app.include_router(employee_router, prefix=settings.api_prefix)
app.include_router(attendance_router, prefix=settings.api_prefix)
app.include_router(leave_router, prefix=settings.api_prefix)
app.include_router(meeting_router, prefix=settings.api_prefix)
app.include_router(hiring_router, prefix=settings.api_prefix)
app.include_router(hierarchy_router, prefix=settings.api_prefix)
app.include_router(notifications_router, prefix=settings.api_prefix)
app.include_router(reports_router, prefix=settings.api_prefix)
app.include_router(analytics_router, prefix=settings.api_prefix)
app.include_router(security_router, prefix=settings.api_prefix)
app.include_router(audit_router, prefix=settings.api_prefix)
app.include_router(agents_router, prefix=settings.api_prefix)
app.include_router(agent_router, prefix=settings.api_prefix)
app.include_router(workspace_router, prefix=settings.api_prefix)
