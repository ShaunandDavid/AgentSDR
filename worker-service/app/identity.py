# worker-service/app/identity.py
from __future__ import annotations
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
