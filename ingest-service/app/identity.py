# ingest-service/app/identity.py
from __future__ import annotations
import hashlib
import re
from publicsuffix2 import get_sld

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def normalize_email(email: str) -> str:
    e = (email or "").strip().lower()
    if not e:
        return ""
    # Strip plus aliases (john+tag@domain.com -> john@domain.com)
    local, _, domain = e.partition("@")
    if "+" in local:
        local = local.split("+", 1)[0]
    return f"{local}@{domain}"

def extract_account_key_from_email(email: str) -> str:
    # Use second-level domain (acme.com) when possible
    _, _, domain = email.partition("@")
    sld = get_sld(domain) or domain
    return sld.lower()

def resolve_keys(payload: dict) -> tuple[str, str, str, str]:
    raw_email = (payload.get("email") or payload.get("person", {}).get("email") or "").strip()
    email = normalize_email(raw_email)
    if email and not EMAIL_RE.match(email):
        # Allow invalid formats to fail fast at ingest validation if you want; here we just blank it.
        email = ""
    account_key = ""
    if email:
        account_key = extract_account_key_from_email(email)
    else:
        # Fallback: try domain field
        domain = (payload.get("domain") or payload.get("company", {}).get("domain") or "").strip().lower()
        account_key = get_sld(domain) or domain

    person_key = email if email else ""
    domain = account_key
    return person_key, account_key, email, domain


def to_contact_hash(email_or_key: str) -> str:
    value = (email_or_key or "").strip().lower()
    return hashlib.sha256(value.encode("utf-8")).hexdigest() if value else ""
