# worker-service/app/nodes/locks.py
from __future__ import annotations

def check_locks(state: dict) -> dict:
    person_key = state.get("person_key", "")
    if not person_key:
        return {
            "locked": True,
            "terminate_reason": "Missing person_key; cannot score safely.",
            "action_path": "Discard",
            "recommended_route": "discard",
            "execution_tier": "T2",
            "reason_codes": ["guardrail:missing_person_key"],
            "signal_tier": "S3",
            "evidence_fields": [],
            "confidence_score": 0.5,
        }
    return {"locked": False}
