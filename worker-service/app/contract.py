from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Literal

from pydantic import BaseModel, Field

from . import settings
from .identity import to_contact_hash


class RadarDecision(BaseModel):
    model_config = {"protected_namespaces": ()}

    decision_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    idempotency_key: str
    trace_id: str
    tenant_id: str
    lead_id: str
    contact_hash: str
    score: int = Field(ge=0, le=100)
    signal_tier: Literal["S1", "S2", "S3"]
    execution_tier: Literal["T0", "T1", "T2"]
    recommended_route: Literal["shield", "titan", "nurture", "discard"]
    reason_codes: List[str] = Field(default_factory=list)
    confidence_score: float
    ruleset_version: str
    model_version: str
    evidence_fields: List[str] = Field(default_factory=list)
    strategy_context: Dict[str, Any] = Field(default_factory=dict)
    expires_at: str
    created_at: str


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _expires_iso(ttl_seconds: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)).isoformat()


def _idempotency_key(*, tenant_id: str, lead_id: str, route: str, ruleset_version: str) -> str:
    raw = f"{tenant_id}|{lead_id}|{route}|{ruleset_version}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_radar_decision(state: dict) -> RadarDecision:
    raw = state.get("raw") or {}
    tenant_id = (state.get("tenant_id") or settings.DEFAULT_TENANT_ID).strip() or settings.DEFAULT_TENANT_ID
    trace_id = state.get("trace_id") or str(uuid.uuid4())
    lead_id = state.get("lead_id") or state.get("person_key") or state.get("account_key") or f"job:{state.get('job_id','')}"
    route = state.get("recommended_route") or "nurture"
    contact_hash = state.get("contact_hash") or to_contact_hash(state.get("person_key") or state.get("account_key") or "")

    strategy_context = {
        "hook": raw.get("event_type") or state.get("event_type") or "generic",
        "suggested_channel": "email_primary" if route in {"titan", "shield"} else "none",
    }

    return RadarDecision(
        idempotency_key=_idempotency_key(
            tenant_id=tenant_id,
            lead_id=lead_id,
            route=route,
            ruleset_version=settings.RULESET_VERSION,
        ),
        trace_id=trace_id,
        tenant_id=tenant_id,
        lead_id=lead_id,
        contact_hash=contact_hash,
        score=int(state.get("score") or 0),
        signal_tier=state.get("signal_tier") or "S3",
        execution_tier=state.get("execution_tier") or "T2",
        recommended_route=route,
        reason_codes=list(state.get("reason_codes") or []),
        confidence_score=float(state.get("confidence_score") or 0.5),
        ruleset_version=settings.RULESET_VERSION,
        model_version=settings.MODEL_VERSION,
        evidence_fields=list(state.get("evidence_fields") or []),
        strategy_context=strategy_context,
        expires_at=_expires_iso(settings.DECISION_TTL_SECONDS),
        created_at=_iso_now(),
    )
