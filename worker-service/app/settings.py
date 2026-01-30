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

REDIS_URL = _get("REDIS_URL", "redis://redis:6379/0")
POSTGRES_DSN = _get("POSTGRES_DSN", "postgresql://xenteck:xenteck@postgres:5432/xenteck")

JOB_QUEUE_KEY = _get("JOB_QUEUE_KEY", "sdr_job_queue")
JOB_PROCESSING_KEY = _get("JOB_PROCESSING_KEY", "sdr_job_processing")
JOB_DELAYED_ZSET = _get("JOB_DELAYED_ZSET", "sdr_job_delayed")

MAX_JOB_ATTEMPTS = int(_get("MAX_JOB_ATTEMPTS", "5"))

SPEAR_LOCK_TTL_SECONDS = int(_get("SPEAR_LOCK_TTL_SECONDS", "1800"))  # 30m
SHIELD_LOCK_PREFIX = _get("SHIELD_LOCK_PREFIX", "lock:shield:")
SPEAR_LOCK_PREFIX = _get("SPEAR_LOCK_PREFIX", "lock:spear:")

DEFAULT_CAMPAIGN_ID = _get("DEFAULT_CAMPAIGN_ID", "default")
HIGH_SCORE_THRESHOLD = int(_get("HIGH_SCORE_THRESHOLD", "85"))
MID_SCORE_THRESHOLD = int(_get("MID_SCORE_THRESHOLD", "50"))

# Providers
ENRICH_PROVIDER = _get("ENRICH_PROVIDER", "mock")    # mock | webhook
ENRICH_WEBHOOK_URL = _get("ENRICH_WEBHOOK_URL", "")
SEND_PROVIDER = _get("SEND_PROVIDER", "mock")        # mock | webhook
SEND_WEBHOOK_URL = _get("SEND_WEBHOOK_URL", "")

# LLM
LLM_PROVIDER = _get("LLM_PROVIDER", "mock")          # mock | openai | anthropic
OPENAI_API_KEY = _get("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = _get("ANTHROPIC_API_KEY", "")
OPENAI_MODEL = _get("OPENAI_MODEL", "gpt-4o")
ANTHROPIC_MODEL = _get("ANTHROPIC_MODEL", "claude-3-5-sonnet-20240620")

# Optional: for High-score handoff
SHIELD_HANDOFF_URL = _get("SHIELD_HANDOFF_URL", "")
