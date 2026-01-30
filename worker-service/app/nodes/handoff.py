# worker-service/app/nodes/handoff.py
from __future__ import annotations
import httpx
from .. import settings

def handoff_to_shield(state: dict) -> dict:
    # For High-score leads: bypass outbound and notify Shield (if configured)
    url = settings.SHIELD_HANDOFF_URL
    if not url:
        return {"terminate_reason": "High score - handoff URL not set; marking as handled.", "action_path": "High"}

    payload = {
        "person_key": state.get("person_key"),
        "account_key": state.get("account_key"),
        "score": state.get("score"),
        "enrichment": state.get("enrichment"),
        "raw": state.get("raw"),
    }

    try:
        with httpx.Client(timeout=10) as client:
            r = client.post(url, json=payload)
            r.raise_for_status()
        return {"terminate_reason": "High score - handed off to Shield.", "action_path": "High"}
    except Exception as e:
        return {"terminate_reason": f"High score - handoff failed: {e}", "action_path": "High"}
