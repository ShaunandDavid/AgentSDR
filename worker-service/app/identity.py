# worker-service/app/identity.py
from __future__ import annotations
import hashlib
import uuid
from datetime import datetime, timezone

from publicsuffix2 import get_sld

def normalize_email(email: str) -> str:
    e = (email or "").strip().lower()
    if not e:
        return ""
    local, _, domain = e.partition("@")
    if "+" in local:
        local = local.split("+", 1)[0]
    return f"{local}@{domain}"

def extract_account_key_from_email(email: str) -> str:
    _, _, domain = email.partition("@")
    sld = get_sld(domain) or domain
    return sld.lower()


def to_contact_hash(email_or_key: str) -> str:
    value = (email_or_key or "").strip().lower()
    return hashlib.sha256(value.encode("utf-8")).hexdigest() if value else ""


def make_trace_id() -> str:
    return str(uuid.uuid4())


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
