# worker-service/app/adapters/send.py
from __future__ import annotations
import uuid
import httpx
from .. import settings

def send_email(state: dict) -> str:
    provider = settings.SEND_PROVIDER

    draft = state.get("draft") or {}
    to_email = state.get("email") or state.get("person_key")  # person_key is normalized email in this build
    if not to_email:
        return "skipped:no_email"

    if provider == "webhook":
        if not settings.SEND_WEBHOOK_URL:
            raise RuntimeError("SEND_WEBHOOK_URL is not set.")
        payload = {
            "to": to_email,
            "subject": draft.get("subject"),
            "body": draft.get("body"),
            "meta": {
                "person_key": state.get("person_key"),
                "account_key": state.get("account_key"),
                "score": state.get("score"),
            }
        }
        with httpx.Client(timeout=15) as client:
            r = client.post(settings.SEND_WEBHOOK_URL, json=payload)
            r.raise_for_status()
            data = r.json() if r.headers.get("content-type","").startswith("application/json") else {}
            return str(data.get("message_id") or data.get("id") or "sent:unknown")
    # mock send
    return f"mock-{uuid.uuid4()}"
