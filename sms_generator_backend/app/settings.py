from __future__ import annotations

import os

from dotenv import load_dotenv
from pydantic import BaseModel


load_dotenv()


class Settings(BaseModel):
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./sms_generator.db")
    expense_tracker_webhook_url: str | None = os.getenv("EXPENSE_TRACKER_WEBHOOK_URL")
    expense_tracker_webhook_auth: str | None = os.getenv("EXPENSE_TRACKER_WEBHOOK_AUTH")


settings = Settings()


class HealthResponse(BaseModel):
    status: str
