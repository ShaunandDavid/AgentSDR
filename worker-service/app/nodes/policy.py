# worker-service/app/nodes/policy.py
from __future__ import annotations
from ..db import get_conn

def policy_gate(state: dict) -> dict:
    person_key = state.get("person_key", "")
    domain = state.get("account_key", "")
    reason_codes = list(state.get("reason_codes") or [])

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM suppression_list WHERE person_key=%s", (person_key,))
            if cur.fetchone():
                reason_codes.append("policy:suppressed")
                return {
                    "policy_ok": False,
                    "action_path": "Discard",
                    "recommended_route": "discard",
                    "execution_tier": "T2",
                    "terminate_reason": "Suppressed (DNC/Unsub).",
                    "reason_codes": sorted(set(reason_codes)),
                }
            cur.execute("SELECT 1 FROM competitor_domains WHERE domain=%s", (domain,))
            if cur.fetchone():
                reason_codes.append("policy:competitor_domain")
                return {
                    "policy_ok": False,
                    "action_path": "Discard",
                    "recommended_route": "discard",
                    "execution_tier": "T2",
                    "terminate_reason": "Competitor domain.",
                    "reason_codes": sorted(set(reason_codes)),
                }

    return {"policy_ok": True}
