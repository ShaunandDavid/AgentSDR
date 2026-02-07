# ingest-service/app/settings.py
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

SHIELD_LOCK_PREFIX = _get("SHIELD_LOCK_PREFIX", "lock:contact:")
SHIELD_LOCK_TTL_SECONDS = int(_get("SHIELD_LOCK_TTL_SECONDS", "86400"))  # 24h default
