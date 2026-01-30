# worker-service/app/state.py
from __future__ import annotations
from typing import Any, Dict, Optional, Literal, TypedDict

ActionPath = Literal["High", "Mid", "Ignore", "Blocked"]

class LeadState(TypedDict, total=False):
    job_id: str
    source: str
    event_type: str
    raw: Dict[str, Any]

    person_key: str
    account_key: str
    email: str
    domain: str

    locked: bool
    terminate_reason: str

    enrichment: Dict[str, Any]
    score: int
    action_path: ActionPath

    policy_ok: bool
    draft: Dict[str, Any]
    dispatch: Dict[str, Any]
