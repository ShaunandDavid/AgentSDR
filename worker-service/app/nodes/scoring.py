# worker-service/app/nodes/scoring.py
from __future__ import annotations
from ..db import get_conn
from .. import settings

def _weights() -> dict[str, float]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT key, weight FROM scoring_weights")
            rows = cur.fetchall()
    return {k: float(w) for k, w in rows}

def _clip(n: int, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, n))

def score_lead(state: dict) -> dict:
    w = _weights()
    raw = state.get("raw") or {}
    signals = raw.get("signals") or {}

    score = 0.0
    if signals.get("job_change"):
        score += w.get("job_change", 0)
    if signals.get("funding"):
        score += w.get("funding", 0)
    if signals.get("tech_install"):
        score += w.get("tech_install", 0)
    if signals.get("website_visit"):
        score += w.get("website_visit", 0)

    title = (raw.get("title") or raw.get("person", {}).get("title") or "").lower()
    if any(x in title for x in ["vp", "head", "director", "chief", "cxo", "owner", "founder"]):
        score += w.get("title_bonus", 0)

    score_int = _clip(int(round(score)))

    if score_int >= settings.HIGH_SCORE_THRESHOLD:
        action_path = "High"
    elif score_int >= settings.MID_SCORE_THRESHOLD:
        action_path = "Mid"
    else:
        action_path = "Ignore"

    return {"score": score_int, "action_path": action_path}
