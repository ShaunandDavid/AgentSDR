# worker-service/app/nodes/locks.py
from __future__ import annotations
from . import _redis
from .. import settings

def check_locks(state: dict) -> dict:
    r = _redis()
    person_key = state.get("person_key", "")
    if not person_key:
        return {"locked": True, "terminate_reason": "Missing person_key; cannot lock safely.", "action_path": "Blocked"}

    shield_key = f"{settings.SHIELD_LOCK_PREFIX}{person_key}"
    if r.get(shield_key):
        return {"locked": True, "terminate_reason": "Shield Active - Inbound lead detected.", "action_path": "Blocked"}

    # Spear lock prevents duplicate outbound work
    spear_key = f"{settings.SPEAR_LOCK_PREFIX}{person_key}"
    if r.get(spear_key):
        return {"locked": True, "terminate_reason": "Spear lock already set (duplicate job).", "action_path": "Blocked"}

    r.setex(spear_key, settings.SPEAR_LOCK_TTL_SECONDS, "1")
    return {"locked": False}
