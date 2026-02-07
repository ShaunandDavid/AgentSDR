# worker-service/app/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

def _get(name: str, default: str | None = None) -> str:
    v = os.getenv(name)
    if v is None or v == "":
        if default is None:
            return ""
        return default
    return v

LOG_LEVEL = _get("LOG_LEVEL", "INFO")
DEFAULT_TENANT_ID = _get("DEFAULT_TENANT_ID", "default")

REDIS_URL = _get("REDIS_URL", "redis://redis:6379/0")
POSTGRES_DSN = _get("POSTGRES_DSN", "postgresql://xenteck:xenteck@postgres:5432/xenteck")

JOB_QUEUE_KEY = _get("JOB_QUEUE_KEY", "sdr_job_queue")
JOB_PROCESSING_KEY = _get("JOB_PROCESSING_KEY", "sdr_job_processing")
JOB_DELAYED_ZSET = _get("JOB_DELAYED_ZSET", "sdr_job_delayed")

MAX_JOB_ATTEMPTS = int(_get("MAX_JOB_ATTEMPTS", "5"))

SPEAR_LOCK_TTL_SECONDS = int(_get("SPEAR_LOCK_TTL_SECONDS", "1800"))  # 30m
SHIELD_LOCK_PREFIX = _get("SHIELD_LOCK_PREFIX", "lock:contact:")

DEFAULT_CAMPAIGN_ID = _get("DEFAULT_CAMPAIGN_ID", "default")
HIGH_SCORE_THRESHOLD = int(_get("HIGH_SCORE_THRESHOLD", "85"))
MID_SCORE_THRESHOLD = int(_get("MID_SCORE_THRESHOLD", "50"))
DECISION_TTL_SECONDS = int(_get("DECISION_TTL_SECONDS", "3600"))
RADAR_DECISIONS_STREAM = _get("RADAR_DECISIONS_STREAM", "stream:radar_decisions")
RULESET_VERSION = _get("RULESET_VERSION", "radar-rules-v1")
MODEL_VERSION = _get("MODEL_VERSION", "heuristic-v1")

# Providers
ENRICH_PROVIDER = _get("ENRICH_PROVIDER", "mock")    # mock | webhook
ENRICH_WEBHOOK_URL = _get("ENRICH_WEBHOOK_URL", "")
