# worker-service/app/adapters/enrich.py
from __future__ import annotations
import httpx
from .. import settings

def enrich_primary(state: dict) -> dict:
    provider = settings.ENRICH_PROVIDER
    if provider == "webhook":
        if not settings.ENRICH_WEBHOOK_URL:
            raise RuntimeError("ENRICH_WEBHOOK_URL is not set.")
        payload = {"person_key": state.get("person_key"), "account_key": state.get("account_key"), "raw": state.get("raw")}
        with httpx.Client(timeout=15) as client:
            r = client.post(settings.ENRICH_WEBHOOK_URL, json=payload)
            r.raise_for_status()
            return r.json()
    # mock primary
    return {
        "company_summary": "Mock enrichment: company summary goes here.",
        "recent_signals": state.get("raw", {}).get("signals", {}),
        "dossier": {
            "pain_guess": "Slow follow-up causes lead leakage.",
            "opener": "Saw your recent growth signals and wanted to share a quick fix."
        }
    }

def enrich_fallback(state: dict) -> dict:
    # Always available fallback
    return {
        "company_summary": "Fallback enrichment: minimal dossier.",
        "recent_signals": state.get("raw", {}).get("signals", {}),
        "dossier": {
            "pain_guess": "Missed leads due to speed + process gaps.",
            "opener": "Quick idea to stop leads falling through cracks."
        }
    }
