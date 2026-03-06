from __future__ import annotations

import re
from datetime import datetime

_RE_AMOUNT = re.compile(r"\b(?:INR|Rs\.?|₹)\s*([0-9]+(?:\.[0-9]{1,2})?)", re.IGNORECASE)
_RE_LAST4 = re.compile(r"\bXX(\d{2,8})\b")
_RE_REF = re.compile(r"\bRef[:\s]*([A-Za-z0-9-]{6,})\b", re.IGNORECASE)


def parse_sms(text: str) -> dict:
    lower = text.lower()
    direction = None
    if "debited" in lower or "spent" in lower or "debit" in lower:
        direction = "debit"
    if "credited" in lower or "received" in lower or "credit" in lower:
        direction = "credit" if direction is None else direction

    amount = None
    currency = None
    m = _RE_AMOUNT.search(text)
    if m:
        amount = float(m.group(1))
        currency = "INR"

    account_last4 = None
    m = _RE_LAST4.search(text)
    if m:
        account_last4 = m.group(1)

    ref = None
    m = _RE_REF.search(text)
    if m:
        ref = m.group(1)

    # best-effort timestamp parsing from our own templates (dd-Mon-YYYY HH:MM)
    txn_time = None
    tm = re.search(r"\b(\d{2}-[A-Za-z]{3}-\d{4}\s+\d{2}:\d{2})\b", text)
    if tm:
        try:
            txn_time = datetime.strptime(tm.group(1), "%d-%b-%Y %H:%M")
        except ValueError:
            txn_time = None

    return {
        "direction": direction,
        "amount": amount,
        "currency": currency,
        "account_last4": account_last4,
        "ref": ref,
        "txn_time": txn_time,
    }

