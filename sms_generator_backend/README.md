# SMS Generator (Prototype) — for Expense Tracker Demo

This is a tiny local server that **generates realistic “bank transaction” SMS texts** and (optionally) **delivers them to your app via webhook** so you can demo:

**SMS generated → app reads SMS → expense list updates**

## What you get

- `POST /sms/generate`: generate + store an SMS (debit/credit)
- `GET /sms`: list generated SMS (for your demo screen)
- `POST /sms/{id}/deliver`: push that SMS to your Expense Tracker webhook (optional)

## Setup (Windows)

From this folder (`sms_generator_backend`):

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 1-click (Windows)

- Start server: run `run_server.bat`
- Generate a demo SMS (server must be running): run `generate_sms.bat`

### Option A (fastest): SQLite (default)

No extra setup needed.

Run:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

Open docs:
- `http://127.0.0.1:8080/docs`

### Option B: Postgres (matches your stack)

1) Start Postgres:

```bash
docker compose up -d
```

2) Create `.env`:

Copy `.env.example` → `.env` and set:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/sms_generator
```

3) Run the server:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

## Generate an SMS (example)

From Swagger UI (`/docs`) call `POST /sms/generate` with:

```json
{
  "bank": "HDFC",
  "direction": "debit",
  "amount": 299.0,
  "currency": "INR",
  "merchant": "ZOMATO",
  "account_last4": "1234",
  "ref": null,
  "txn_time": null
}
```

Then call `GET /sms` to see it.

## Deliver to your Expense Tracker (webhook)

If your Flutter app can expose an HTTP endpoint (or you have a small backend for it), set in `.env`:

```env
EXPENSE_TRACKER_WEBHOOK_URL=http://127.0.0.1:8081/webhook/sms
# optional
EXPENSE_TRACKER_WEBHOOK_AUTH=Bearer demo-secret
```

Then:
1) Generate an SMS
2) Call `POST /sms/{id}/deliver`

Payload your app receives:

```json
{
  "id": 1,
  "text": "ALERT: INR 299.00 spent on your Card XX1234 at ZOMATO on 06-Mar-2026 13:44. Ref TXN123456. -HDFC",
  "created_at": "2026-03-06T08:14:31.123Z",
  "parsed": {
    "direction": "debit",
    "amount": 299.0,
    "currency": "INR",
    "account_last4": "1234",
    "ref": "TXN123456",
    "txn_time": "2026-03-06T13:44:00"
  },
  "meta": {
    "bank": "HDFC",
    "direction": "debit",
    "amount": 299.0,
    "currency": "INR",
    "merchant": "ZOMATO",
    "account_last4": "1234",
    "ref": "TXN123456",
    "txn_time": "2026-03-06T13:44:00"
  }
}
```

## Flutter integration (simple)

If you only need a demo (not true SMS permissions), the easiest is:

- When the user clicks “Generate SMS” in your Flutter UI → call `POST /sms/generate`
- Then call `GET /sms` and display the last message
- Your existing “SMS parser” logic can parse the returned `text`

If you want the demo to *look* like “incoming SMS updates app”, use:

- webhook delivery (`/deliver`) into a small backend your app already has, or
- in Flutter: poll `GET /sms?limit=1` every 1–2 seconds during the demo and update UI when a new `id` appears.
