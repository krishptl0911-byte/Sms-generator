import json

import httpx


def main() -> None:
    base = "http://127.0.0.1:8080"

    gen = httpx.post(
        f"{base}/sms/generate",
        json={
            "bank": "HDFC",
            "direction": "debit",
            "amount": 299.0,
            "currency": "INR",
            "merchant": "ZOMATO",
            "account_last4": "1234",
        },
        timeout=10.0,
    )
    print("POST /sms/generate ->", gen.status_code)
    print(gen.text)

    latest = httpx.get(f"{base}/sms?limit=1", timeout=10.0)
    print("\nGET /sms?limit=1 ->", latest.status_code)
    print(json.dumps(latest.json(), indent=2))


if __name__ == "__main__":
    main()

