from __future__ import annotations

from datetime import datetime

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, desc, select

from .db import get_session, init_db
from .models import SmsMessage
from .schemas import (
    SmsDeliverResponse,
    SmsGenerateRequest,
    SmsGenerateResponse,
    SmsListItem,
)
from .settings import HealthResponse, settings
from .sms_parse import parse_sms
from .sms_templates import generate_bank_sms

app = FastAPI(title="SMS Generator (Prototype)", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


def session_dep() -> Session:
    with get_session() as session:
        yield session


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/sms/generate", response_model=SmsGenerateResponse)
def generate_sms(payload: SmsGenerateRequest, session: Session = Depends(session_dep)) -> SmsGenerateResponse:
    txn_time = payload.txn_time or datetime.now()
    text = generate_bank_sms(
        bank=payload.bank,
        direction=payload.direction,
        amount=payload.amount,
        currency=payload.currency,
        merchant=payload.merchant,
        account_last4=payload.account_last4,
        ref=payload.ref,
        txn_time=txn_time,
    )

    parsed = parse_sms(text)

    msg = SmsMessage(
        text=text,
        bank=payload.bank.upper(),
        direction=parsed.get("direction") or payload.direction,
        amount=parsed.get("amount") or payload.amount,
        currency=parsed.get("currency") or payload.currency,
        merchant=payload.merchant,
        account_last4=parsed.get("account_last4") or payload.account_last4,
        ref=parsed.get("ref") or payload.ref,
        txn_time=parsed.get("txn_time") or txn_time,
    )
    session.add(msg)
    session.commit()
    session.refresh(msg)

    return SmsGenerateResponse(id=msg.id, text=msg.text, created_at=msg.created_at)


@app.get("/sms", response_model=list[SmsListItem])
def list_sms(limit: int = 50, session: Session = Depends(session_dep)) -> list[SmsListItem]:
    limit = max(1, min(limit, 500))
    rows = session.exec(select(SmsMessage).order_by(desc(SmsMessage.id)).limit(limit)).all()
    return [
        SmsListItem(
            id=r.id,
            created_at=r.created_at,
            text=r.text,
            bank=r.bank,
            direction=r.direction,
            amount=r.amount,
            currency=r.currency,
            merchant=r.merchant,
            account_last4=r.account_last4,
            ref=r.ref,
            txn_time=r.txn_time,
        )
        for r in rows
    ]


@app.get("/sms/{sms_id}", response_model=SmsListItem)
def get_sms(sms_id: int, session: Session = Depends(session_dep)) -> SmsListItem:
    msg = session.get(SmsMessage, sms_id)
    if not msg:
        raise HTTPException(status_code=404, detail="SMS not found")
    return SmsListItem(
        id=msg.id,
        created_at=msg.created_at,
        text=msg.text,
        bank=msg.bank,
        direction=msg.direction,
        amount=msg.amount,
        currency=msg.currency,
        merchant=msg.merchant,
        account_last4=msg.account_last4,
        ref=msg.ref,
        txn_time=msg.txn_time,
    )


@app.post("/sms/{sms_id}/deliver", response_model=SmsDeliverResponse)
async def deliver_sms(sms_id: int, session: Session = Depends(session_dep)) -> SmsDeliverResponse:
    msg = session.get(SmsMessage, sms_id)
    if not msg:
        raise HTTPException(status_code=404, detail="SMS not found")

    if not settings.expense_tracker_webhook_url:
        return SmsDeliverResponse(
            delivered=False,
            webhook_url=None,
            status_code=None,
            error="EXPENSE_TRACKER_WEBHOOK_URL not set",
        )

    payload = {
        "id": msg.id,
        "text": msg.text,
        "created_at": msg.created_at.isoformat(),
        "parsed": parse_sms(msg.text),
        "meta": {
            "bank": msg.bank,
            "direction": msg.direction,
            "amount": msg.amount,
            "currency": msg.currency,
            "merchant": msg.merchant,
            "account_last4": msg.account_last4,
            "ref": msg.ref,
            "txn_time": msg.txn_time.isoformat() if msg.txn_time else None,
        },
    }

    headers: dict[str, str] = {"Content-Type": "application/json"}
    if settings.expense_tracker_webhook_auth:
        headers["Authorization"] = settings.expense_tracker_webhook_auth

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(settings.expense_tracker_webhook_url, json=payload, headers=headers)
        ok = 200 <= resp.status_code < 300
        return SmsDeliverResponse(
            delivered=ok,
            webhook_url=settings.expense_tracker_webhook_url,
            status_code=resp.status_code,
            error=None if ok else resp.text[:500],
        )
    except Exception as e:  # noqa: BLE001 (prototype tool)
        return SmsDeliverResponse(
            delivered=False,
            webhook_url=settings.expense_tracker_webhook_url,
            status_code=None,
            error=str(e),
        )
