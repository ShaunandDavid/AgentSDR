# worker-service/app/graph.py
from __future__ import annotations
from langgraph.graph import StateGraph, END

from .state import LeadState
from .checkpoint import save_checkpoint
from .identity import normalize_email, extract_account_key_from_email
from .nodes.locks import check_locks
from .nodes.enrichment import enrich_with_breaker
from .nodes.scoring import score_lead
from .nodes.policy import policy_gate
from .nodes.compose import compose_draft
from .nodes.dispatch import dispatch_safe
from .nodes.handoff import handoff_to_shield

def resolve_identity(state: dict) -> dict:
    raw = state.get("raw") or {}
    email_raw = raw.get("email") or (raw.get("person") or {}).get("email") or ""
    email = normalize_email(email_raw)
    account_key = extract_account_key_from_email(email) if email else (raw.get("domain") or (raw.get("company") or {}).get("domain") or "").lower()
    person_key = email
    return {"person_key": person_key, "account_key": account_key, "email": email, "domain": account_key}

def _checkpoint(job_id: str, node: str, s: dict):
    try:
        save_checkpoint(job_id, node, s)
    except Exception:
        # Never block the workflow on checkpointing
        pass

def build_graph():
    g = StateGraph(LeadState)

    g.add_node("resolve_identity", lambda s: s | resolve_identity(s))
    g.add_node("check_locks", lambda s: s | check_locks(s))
    g.add_node("enrich_with_breaker", lambda s: s | enrich_with_breaker(s))
    g.add_node("score_lead", lambda s: s | score_lead(s))
    g.add_node("policy_gate", lambda s: s | policy_gate(s))
    g.add_node("handoff_to_shield", lambda s: s | handoff_to_shield(s))
    g.add_node("compose_draft", lambda s: s | compose_draft(s))
    g.add_node("dispatch_safe", lambda s: s | dispatch_safe(s))

    g.set_entry_point("resolve_identity")

    def route_after_locks(s: dict):
        if s.get("action_path") == "Blocked" or s.get("locked"):
            return END
        return "enrich_with_breaker"

    g.add_conditional_edges("check_locks", route_after_locks)

    g.add_edge("enrich_with_breaker", "score_lead")
    g.add_edge("score_lead", "policy_gate")

    def route_after_policy(s: dict):
        if not s.get("policy_ok", True):
            return END
        ap = s.get("action_path")
        if ap == "High":
            return "handoff_to_shield"
        if ap == "Mid":
            return "compose_draft"
        return END

    g.add_conditional_edges("policy_gate", route_after_policy)
    g.add_edge("handoff_to_shield", END)
    g.add_edge("compose_draft", "dispatch_safe")
    g.add_edge("dispatch_safe", END)

    app = g.compile()
    return app

APP = build_graph()
