from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SmsGenerateRequest(BaseModel):
    bank: str = Field(default="HDFC", examples=["HDFC", "SBI", "ICICI", "AXIS"])
    direction: Literal["debit", "credit"] = "debit"
    amount: float = Field(gt=0)
    currency: str = Field(default="INR", examples=["INR"])
    merchant: str = Field(default="AMAZON")
    account_last4: str = Field(default="1234", min_length=2, max_length=8)
    ref: str | None = Field(default=None, description="Optional transaction reference")
    txn_time: datetime | None = Field(
        default=None,
        description="Transaction time; if omitted current time is used",
    )


class SmsGenerateResponse(BaseModel):
    id: int
    text: str
    created_at: datetime


class SmsDeliverResponse(BaseModel):
    delivered: bool
    webhook_url: str | None = None
    status_code: int | None = None
    error: str | None = None


class SmsListItem(BaseModel):
    id: int
    created_at: datetime
    text: str
    bank: str | None = None
    direction: str | None = None
    amount: float | None = None
    currency: str | None = None
    merchant: str | None = None
    account_last4: str | None = None
    ref: str | None = None
    txn_time: datetime | None = None
