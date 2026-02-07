from __future__ import annotations

import json

from psycopg.types.json import Json

from .. import settings
from ..contract import build_radar_decision
from ..db import get_conn
from ..redis_client import get_redis


def create_decision(state: dict) -> dict:
    decision = build_radar_decision(state).model_dump()
    return {"decision": decision}


def publish_decision(state: dict) -> dict:
    decision = state.get("decision") or {}
    if not decision:
        return {"publish": {"published": False, "reason": "missing_decision"}}

    inserted = 0
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO radar_decisions(
                    decision_id, idempotency_key, trace_id, job_id, tenant_id, lead_id, contact_hash,
                    score, signal_tier, execution_tier, recommended_route, reason_codes, confidence_score,
                    ruleset_version, model_version, evidence_fields, strategy_context, expires_at, created_at
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
                ON CONFLICT (idempotency_key) DO NOTHING
                """,
                (
                    decision["decision_id"],
                    decision["idempotency_key"],
                    decision["trace_id"],
                    state.get("job_id"),
                    decision["tenant_id"],
                    decision["lead_id"],
                    decision["contact_hash"],
                    decision["score"],
                    decision["signal_tier"],
                    decision["execution_tier"],
                    decision["recommended_route"],
                    Json(decision.get("reason_codes") or []),
                    decision["confidence_score"],
                    decision["ruleset_version"],
                    decision["model_version"],
                    Json(decision.get("evidence_fields") or []),
                    Json(decision.get("strategy_context") or {}),
                    decision["expires_at"],
                    decision["created_at"],
                ),
            )
            inserted = cur.rowcount

    if inserted == 0:
        return {
            "publish": {
                "published": False,
                "duplicate": True,
                "idempotency_key": decision.get("idempotency_key"),
            }
        }

    stream_payload = {
        **decision,
        "reason_codes": json.dumps(decision.get("reason_codes") or []),
        "evidence_fields": json.dumps(decision.get("evidence_fields") or []),
        "strategy_context": json.dumps(decision.get("strategy_context") or {}),
    }
    r = get_redis()
    r.xadd(settings.RADAR_DECISIONS_STREAM, stream_payload, maxlen=100_000, approximate=True)
    return {
        "publish": {
            "published": True,
            "duplicate": False,
            "stream": settings.RADAR_DECISIONS_STREAM,
            "decision_id": decision.get("decision_id"),
        }
    }
