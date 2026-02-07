# worker-service/app/graph.py
from __future__ import annotations
from langgraph.graph import StateGraph, END

from .state import LeadState
from .identity import normalize_email, extract_account_key_from_email, to_contact_hash
from .nodes.locks import check_locks
from .nodes.enrichment import enrich_with_breaker
from .nodes.scoring import score_lead
from .nodes.policy import policy_gate
from .nodes.decision import create_decision, publish_decision

def resolve_identity(state: dict) -> dict:
    raw = state.get("raw") or {}
    email_raw = raw.get("email") or (raw.get("person") or {}).get("email") or ""
    email = normalize_email(email_raw)
    account_key = extract_account_key_from_email(email) if email else (raw.get("domain") or (raw.get("company") or {}).get("domain") or "").lower()
    person_key = email
    lead_id = person_key or account_key or f"job:{state.get('job_id', '')}"
    contact_hash = to_contact_hash(person_key or account_key)
    return {
        "person_key": person_key,
        "account_key": account_key,
        "email": email,
        "domain": account_key,
        "lead_id": lead_id,
        "contact_hash": contact_hash,
    }

def build_graph():
    g = StateGraph(LeadState)

    g.add_node("resolve_identity", lambda s: s | resolve_identity(s))
    g.add_node("check_locks", lambda s: s | check_locks(s))
    g.add_node("enrich_with_breaker", lambda s: s | enrich_with_breaker(s))
    g.add_node("score_lead", lambda s: s | score_lead(s))
    g.add_node("policy_gate", lambda s: s | policy_gate(s))
    g.add_node("create_decision", lambda s: s | create_decision(s))
    g.add_node("publish_decision", lambda s: s | publish_decision(s))

    g.set_entry_point("resolve_identity")
    g.add_edge("resolve_identity", "check_locks")

    def route_after_locks(s: dict):
        if s.get("action_path") == "Discard" or s.get("locked"):
            return "create_decision"
        return "enrich_with_breaker"

    g.add_conditional_edges("check_locks", route_after_locks)

    g.add_edge("enrich_with_breaker", "score_lead")
    g.add_edge("score_lead", "policy_gate")
    g.add_edge("policy_gate", "create_decision")
    g.add_edge("create_decision", "publish_decision")
    g.add_edge("publish_decision", END)

    app = g.compile()
    return app

APP = build_graph()
