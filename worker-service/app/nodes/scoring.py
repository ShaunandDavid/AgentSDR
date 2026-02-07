# worker-service/app/nodes/scoring.py
from __future__ import annotations
from ..db import get_conn
from .. import settings

DEFAULT_WEIGHTS = {
    "job_change": 20.0,
    "funding": 30.0,
    "tech_install": 25.0,
    "website_visit": 35.0,
    "pricing_page_visit": 40.0,
    "g2_intent": 30.0,
    "hiring_velocity": 12.0,
    "title_bonus": 10.0,
}


def _weights() -> dict[str, float]:
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT key, weight FROM scoring_weights")
                rows = cur.fetchall()
        db_weights = {k: float(w) for k, w in rows}
        return {**DEFAULT_WEIGHTS, **db_weights}
    except Exception:
        # Keep scoring functional in local test/dev even when DB is unavailable.
        return DEFAULT_WEIGHTS.copy()

def _clip(n: int, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, n))

def score_lead(state: dict) -> dict:
    w = _weights()
    raw = state.get("raw") or {}
    signals = raw.get("signals") or {}

    score = 0.0
    reason_codes: list[str] = []
    evidence_fields: list[str] = []

    if signals.get("job_change"):
        score += w.get("job_change", 0)
        reason_codes.append("signal:job_change")
        evidence_fields.append("job_change")
    if signals.get("funding"):
        score += w.get("funding", 0)
        reason_codes.append("signal:funding")
        evidence_fields.append("funding")
    if signals.get("tech_install"):
        score += w.get("tech_install", 0)
        reason_codes.append("signal:tech_install")
        evidence_fields.append("tech_install")
    if signals.get("website_visit"):
        score += w.get("website_visit", 0)
        reason_codes.append("signal:website_visit")
        evidence_fields.append("website_visit")
    if signals.get("pricing_page_visit"):
        score += w.get("pricing_page_visit", 0)
        reason_codes.append("signal:pricing_page_visit")
        evidence_fields.append("pricing_page_visit")
    if signals.get("g2_intent"):
        score += w.get("g2_intent", 0)
        reason_codes.append("signal:g2_intent")
        evidence_fields.append("g2_intent")
    if signals.get("hiring_velocity"):
        score += w.get("hiring_velocity", 0)
        reason_codes.append("signal:hiring_velocity")
        evidence_fields.append("hiring_velocity")

    title = (raw.get("title") or raw.get("person", {}).get("title") or "").lower()
    if any(x in title for x in ["vp", "head", "director", "chief", "cxo", "owner", "founder"]):
        score += w.get("title_bonus", 0)
        reason_codes.append("fit:title_seniority")
        evidence_fields.append("title")

    score_int = _clip(int(round(score)))

    if score_int >= settings.HIGH_SCORE_THRESHOLD:
        action_path = "Shield"
        recommended_route = "shield"
        execution_tier = "T0"
    elif score_int >= settings.MID_SCORE_THRESHOLD:
        action_path = "Titan"
        recommended_route = "titan"
        execution_tier = "T1"
    else:
        action_path = "Nurture"
        recommended_route = "nurture"
        execution_tier = "T2"

    if signals.get("pricing_page_visit") or signals.get("g2_intent"):
        signal_tier = "S1"
    elif signals.get("job_change") or signals.get("tech_install"):
        signal_tier = "S2"
    else:
        signal_tier = "S3"

    confidence_score = round(min(0.99, 0.45 + (score_int / 200.0) + (len(evidence_fields) * 0.03)), 4)

    return {
        "score": score_int,
        "action_path": action_path,
        "recommended_route": recommended_route,
        "execution_tier": execution_tier,
        "signal_tier": signal_tier,
        "reason_codes": sorted(set(reason_codes)),
        "evidence_fields": sorted(set(evidence_fields)),
        "confidence_score": confidence_score,
    }
