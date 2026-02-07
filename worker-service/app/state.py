# worker-service/app/state.py
from __future__ import annotations
from typing import Any, Dict, Optional, Literal, TypedDict

ActionPath = Literal["Shield", "Titan", "Nurture", "Discard"]

class LeadState(TypedDict, total=False):
    job_id: str
    trace_id: str
    tenant_id: str
    source: str
    event_type: str
    raw: Dict[str, Any]

    person_key: str
    account_key: str
    email: str
    domain: str
    contact_hash: str
    lead_id: str

    locked: bool
    terminate_reason: str

    enrichment: Dict[str, Any]
    score: int
    signal_tier: str
    execution_tier: str
    action_path: ActionPath
    recommended_route: str
    reason_codes: list[str]
    evidence_fields: list[str]
    confidence_score: float

    policy_ok: bool
    decision: Dict[str, Any]
    publish: Dict[str, Any]
