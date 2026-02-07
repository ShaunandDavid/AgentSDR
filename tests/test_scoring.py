from __future__ import annotations

from app.nodes.scoring import score_lead


def test_scoring_routes_to_shield_for_high_intent() -> None:
    state = {
        "raw": {
            "signals": {
                "pricing_page_visit": True,
                "g2_intent": True,
                "job_change": True,
            },
            "title": "VP Operations",
        }
    }
    scored = score_lead(state)
    assert scored["score"] >= 85
    assert scored["recommended_route"] == "shield"
    assert scored["execution_tier"] == "T0"
    assert "signal:pricing_page_visit" in scored["reason_codes"]


def test_scoring_routes_to_nurture_for_low_signal() -> None:
    state = {"raw": {"signals": {}, "title": "Coordinator"}}
    scored = score_lead(state)
    assert scored["recommended_route"] == "nurture"
    assert scored["execution_tier"] == "T2"

