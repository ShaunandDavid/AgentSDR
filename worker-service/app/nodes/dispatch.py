# worker-service/app/nodes/dispatch.py
from __future__ import annotations
import hashlib
from datetime import date
from ..db import get_conn
from .. import settings
from ..adapters.send import send_email

def _hash(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def dispatch_safe(state: dict) -> dict:
    person_key = state.get("person_key", "")
    if not person_key:
        return {"dispatch": {"skipped": True, "reason": "missing person_key"}}

    campaign_id = (state.get("raw") or {}).get("campaign_id") or settings.DEFAULT_CAMPAIGN_ID
    channel = "email"
    date_bucket = date.today()

    idem_source = f"{person_key}|{campaign_id}|{channel}|{date_bucket.isoformat()}"
    idempotency_key = _hash(idem_source)

    provider = settings.SEND_PROVIDER
    provider_message_id = None

    # Idempotency insert: unique constraint on idempotency_key
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """                    INSERT INTO sent_log(person_key, campaign_id, channel, date_bucket, idempotency_key, provider)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (person_key, campaign_id, channel, date_bucket, idempotency_key, provider)
                )
    except Exception:
        return {"dispatch": {"skipped": True, "reason": "duplicate (idempotency hit)", "idempotency_key": idempotency_key}}

    # Perform send (or mock)
    provider_message_id = send_email(state)

    # Update provider_message_id
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE sent_log SET provider_message_id=%s WHERE idempotency_key=%s",
                (provider_message_id, idempotency_key)
            )

    return {"dispatch": {"sent": True, "provider": provider, "provider_message_id": provider_message_id, "idempotency_key": idempotency_key}}
