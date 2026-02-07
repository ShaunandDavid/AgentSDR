# ingest-service/app/main.py
from __future__ import annotations

import uuid
from fastapi import FastAPI, HTTPException
from psycopg.types.json import Json
from .models import LeadSignal, RadarFeedback, ShieldLockRequest
from .identity import resolve_keys, to_contact_hash
from .db import get_conn
from .redisq import get_redis
from . import settings

app = FastAPI(title="XenTeck Level 2 - Ingest Service")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/webhooks/signal")
def receive_signal(signal: LeadSignal):
    payload = signal.model_dump()
    payload["tenant_id"] = payload.get("tenant_id") or settings.DEFAULT_TENANT_ID
    payload["trace_id"] = payload.get("trace_id") or str(uuid.uuid4())

    person_key, account_key, email, domain = resolve_keys(payload)
    if not person_key and not domain:
        raise HTTPException(status_code=400, detail="Missing identity: provide email or domain.")

    job_id = uuid.uuid4()
    # Persist lead + job in Postgres (durable)
    with get_conn() as conn:
        with conn.cursor() as cur:
            # Upsert lead
            if person_key:
                cur.execute(
                    """                    INSERT INTO leads(person_key, account_key, email, domain, raw, updated_at)
                    VALUES (%s, %s, %s, %s, %s, NOW())
                    ON CONFLICT (person_key) DO UPDATE
                      SET account_key=EXCLUDED.account_key,
                          email=EXCLUDED.email,
                          domain=EXCLUDED.domain,
                          raw=EXCLUDED.raw,
                          updated_at=NOW()
                    """,
                    (person_key, account_key, email, domain, Json(payload.get("raw") or {}))
                )

            # Insert job
            cur.execute(
                """                INSERT INTO jobs(id, status, payload, attempts, created_at, updated_at)
                VALUES (%s, %s, %s, 0, NOW(), NOW())
                """,
                (str(job_id), "QUEUED", Json(payload))
            )

    # Enqueue job id (fast)
    r = get_redis()
    r.lpush(settings.JOB_QUEUE_KEY, str(job_id))

    return {
        "job_id": str(job_id),
        "person_key": person_key,
        "account_key": account_key,
        "trace_id": payload["trace_id"],
        "tenant_id": payload["tenant_id"],
    }


@app.post("/decide")
def decide(signal: LeadSignal):
    return receive_signal(signal)

@app.post("/shield/lock")
def shield_lock(req: ShieldLockRequest):
    email = req.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=400, detail="Invalid email.")
    contact_hash = to_contact_hash(email)
    key = f"{settings.SHIELD_LOCK_PREFIX}{settings.DEFAULT_TENANT_ID}:{contact_hash}"
    r = get_redis()
    r.setex(key, int(req.ttl_seconds), "INBOUND")
    return {"locked": True, "key": key, "ttl_seconds": int(req.ttl_seconds), "contact_hash": contact_hash}


@app.post("/feedback")
def ingest_feedback(feedback: RadarFeedback):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO radar_feedback(decision_id, trace_id, tenant_id, feedback_type, feedback_value, metadata, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """,
                (
                    feedback.decision_id,
                    feedback.trace_id,
                    feedback.tenant_id,
                    feedback.feedback_type,
                    feedback.feedback_value,
                    Json(feedback.metadata),
                ),
            )
    return {"accepted": True}
