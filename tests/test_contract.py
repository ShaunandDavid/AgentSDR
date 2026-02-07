from __future__ import annotations

from app.contract import build_radar_decision


def test_radar_decision_has_required_fields() -> None:
    state = {
        "tenant_id": "default",
        "trace_id": "00000000-0000-0000-0000-000000000001",
        "lead_id": "lead-1",
        "person_key": "john@example.com",
        "contact_hash": "abc",
        "score": 88,
        "signal_tier": "S1",
        "execution_tier": "T0",
        "recommended_route": "shield",
        "reason_codes": ["signal:pricing_page_visit"],
        "confidence_score": 0.91,
        "evidence_fields": ["pricing_page_visit"],
    }

    decision = build_radar_decision(state).model_dump()
    assert decision["score"] == 88
    assert decision["recommended_route"] == "shield"
    assert decision["signal_tier"] == "S1"
    assert decision["execution_tier"] == "T0"
    assert decision["idempotency_key"]
    assert decision["decision_id"]
    assert decision["expires_at"]


def test_idempotency_key_is_deterministic_for_same_route() -> None:
    base = {
        "tenant_id": "default",
        "trace_id": "00000000-0000-0000-0000-000000000001",
        "lead_id": "lead-1",
        "person_key": "john@example.com",
        "score": 60,
        "signal_tier": "S2",
        "execution_tier": "T1",
        "recommended_route": "titan",
    }
    d1 = build_radar_decision(base).model_dump()
    d2 = build_radar_decision(base).model_dump()
    assert d1["idempotency_key"] == d2["idempotency_key"]

