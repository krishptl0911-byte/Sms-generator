from __future__ import annotations

from datetime import datetime
from random import choice, randint


def _format_inr(amount: float) -> str:
    # Typical Indian bank SMS style uses "INR 123.45"
    return f"INR {amount:,.2f}".replace(",", "")


def _make_ref() -> str:
    # Short-ish pseudo ref for demo purposes
    return f"TXN{randint(100000, 999999)}"


def generate_bank_sms(
    *,
    bank: str,
    direction: str,  # "debit" | "credit"
    amount: float,
    currency: str,
    merchant: str,
    account_last4: str,
    ref: str | None,
    txn_time: datetime,
) -> str:
    amt = _format_inr(amount) if currency.upper() == "INR" else f"{currency} {amount:.2f}"
    ref = ref or _make_ref()
    bank = bank.upper().strip()
    merchant = merchant.strip()
    last4 = account_last4.strip()

    time_str = txn_time.strftime("%d-%b-%Y %H:%M")

    if direction == "debit":
        templates = [
            "Dear Customer, your a/c XX{last4} is debited by {amt} on {time}. Avl Bal: INR {bal}. Ref: {ref}. -{bank}",
            "ALERT: {amt} spent on your Card XX{last4} at {merchant} on {time}. Ref {ref}. -{bank}",
            "{amt} debited from A/c XX{last4} at {merchant} on {time}. Ref {ref}. -{bank}",
        ]
    else:
        templates = [
            "Dear Customer, your a/c XX{last4} is credited with {amt} on {time}. Ref: {ref}. -{bank}",
            "ALERT: {amt} credited to A/c XX{last4} on {time}. Ref {ref}. -{bank}",
            "{amt} received in A/c XX{last4} on {time}. Ref {ref}. -{bank}",
        ]

    # Fake available balance for realism in one template
    bal = f"{randint(1000, 99999)}.{randint(0, 99):02d}"
    template = choice(templates)
    return template.format(
        last4=last4,
        amt=amt,
        merchant=merchant,
        time=time_str,
        ref=ref,
        bank=bank,
        bal=bal,
    )

