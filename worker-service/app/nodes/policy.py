# worker-service/app/nodes/policy.py
from __future__ import annotations
from ..db import get_conn

def policy_gate(state: dict) -> dict:
    person_key = state.get("person_key", "")
    domain = state.get("account_key", "")

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM suppression_list WHERE person_key=%s", (person_key,))
            if cur.fetchone():
                return {"policy_ok": False, "action_path": "Blocked", "terminate_reason": "Suppressed (DNC/Unsub)."}
            cur.execute("SELECT 1 FROM competitor_domains WHERE domain=%s", (domain,))
            if cur.fetchone():
                return {"policy_ok": False, "action_path": "Blocked", "terminate_reason": "Competitor domain."}

    return {"policy_ok": True}
