# worker-service/app/adapters/llm.py
from __future__ import annotations
import json
from typing import Any, Dict
from .. import settings

def _mock(state: dict) -> Dict[str, Any]:
    pk = state.get("person_key", "there")
    domain = state.get("account_key", "your company")
    return {
        "subject": f"Quick fix to stop lead leakage at {domain}",
        "body": (
            "Hey —\n\n"
            "Noticed a couple growth signals and wanted to share a simple win: "
            "responding in under 60 seconds dramatically lifts contact + booking rates.\n\n"
            "We build a sub-5-second follow-up layer that catches inbound intent instantly "
            "and keeps your pipeline clean (no manual busywork).\n\n"
            "If I send a 60-second breakdown tailored to your setup, would you want it?"
        ),
        "cta": "Want me to send that quick breakdown?"
    }

def _openai(state: dict) -> Dict[str, Any]:
    # Uses openai python SDK (installed). Only called if LLM_PROVIDER=openai and OPENAI_API_KEY set.
    from openai import OpenAI
    if not settings.OPENAI_API_KEY:
        return _mock(state)

    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    dossier = state.get("enrichment", {}).get("dossier", {})
    domain = state.get("account_key", "")
    signals = (state.get("raw") or {}).get("signals") or {}

    system = "You are XenTeck's SDR copywriter. Output STRICT JSON only."
    user = {
        "task": "Draft a short, permission-based cold email (<= 90 words) that references the signals and dossier. No hype. 1 CTA question.",
        "company_domain": domain,
        "signals": signals,
        "dossier": dossier,
        "output_schema": {"subject": "string", "body": "string", "cta": "string"}
    }

    resp = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(user)}
        ],
        temperature=0.3
    )
    text = resp.choices[0].message.content or "{}"
    return json.loads(text)

def _anthropic(state: dict) -> Dict[str, Any]:
    # Uses anthropic python SDK (installed). Only called if LLM_PROVIDER=anthropic and ANTHROPIC_API_KEY set.
    import anthropic
    if not settings.ANTHROPIC_API_KEY:
        return _mock(state)

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    dossier = state.get("enrichment", {}).get("dossier", {})
    domain = state.get("account_key", "")
    signals = (state.get("raw") or {}).get("signals") or {}

    prompt = {
        "task": "Draft a short, permission-based cold email (<= 90 words). No hype. 1 CTA question. Output STRICT JSON only.",
        "company_domain": domain,
        "signals": signals,
        "dossier": dossier,
        "output_schema": {"subject": "string", "body": "string", "cta": "string"}
    }

    msg = client.messages.create(
        model=settings.ANTHROPIC_MODEL,
        max_tokens=400,
        temperature=0.3,
        system="You are XenTeck's SDR copywriter. Output STRICT JSON only.",
        messages=[{"role": "user", "content": json.dumps(prompt)}],
    )

    # msg.content is list; take first text block
    text = ""
    for block in msg.content:
        if getattr(block, "type", "") == "text":
            text += block.text
    if not text:
        return _mock(state)
    return json.loads(text)

def compose_email_json(state: dict) -> Dict[str, Any]:
    provider = settings.LLM_PROVIDER.lower().strip()
    if provider == "openai":
        return _openai(state)
    if provider == "anthropic":
        return _anthropic(state)
    return _mock(state)
