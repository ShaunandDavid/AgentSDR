# worker-service/app/nodes/enrichment.py
from __future__ import annotations
import time
from .. import settings
from ..redis_client import get_redis
from ..adapters.enrich import enrich_primary, enrich_fallback

BREAKER_OPEN_KEY = "breaker:enrich_primary:open"
BREAKER_FAIL_KEY = "breaker:enrich_primary:failures"

def enrich_with_breaker(state: dict) -> dict:
    r = get_redis()

    if r.get(BREAKER_OPEN_KEY):
        enrichment = enrich_fallback(state)
        return {"enrichment": enrichment}

    try:
        enrichment = enrich_primary(state)
        r.delete(BREAKER_FAIL_KEY)
        return {"enrichment": enrichment}
    except Exception as e:
        failures = r.incr(BREAKER_FAIL_KEY)
        # Keep failure counter from becoming "forever" sticky
        r.expire(BREAKER_FAIL_KEY, 600)

        if int(failures) >= 3:
            r.setex(BREAKER_OPEN_KEY, 600, "1")

        enrichment = enrich_fallback(state)
        return {"enrichment": enrichment, "raw": {**(state.get("raw") or {}), "enrich_error": str(e)}}
