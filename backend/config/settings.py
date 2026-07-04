from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel


ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseModel):
    app_name: str = os.getenv("APP_NAME", "Agentic Enterprise Operating System API")
    api_prefix: str = os.getenv("API_PREFIX", "/api/v1")
    database_url: str = os.getenv("DATABASE_URL", f"sqlite:///{ROOT_DIR / 'backend' / 'database' / 'enterprise_os.sqlite3'}")
    cors_origins: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:8501,http://localhost:3000").split(",")
    environment: str = os.getenv("ENVIRONMENT", "development")
    auth_secret: str = os.getenv("AUTH_SECRET", "change-this-secret-before-production")
    token_expiry_minutes: int = int(os.getenv("TOKEN_EXPIRY_MINUTES", str(60 * 24)))


@lru_cache
def get_settings() -> Settings:
    return Settings()
