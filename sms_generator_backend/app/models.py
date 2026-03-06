from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class SmsMessage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    # The raw SMS text your app will "read"
    text: str

    # Some structured fields (handy for demo UI + webhook payloads)
    bank: str | None = Field(default=None, index=True)
    direction: str | None = Field(default=None, index=True)  # "debit" | "credit"
    amount: float | None = None
    currency: str | None = None
    merchant: str | None = None
    account_last4: str | None = None
    ref: str | None = None
    txn_time: datetime | None = None
