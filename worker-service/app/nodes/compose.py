# worker-service/app/nodes/compose.py
from __future__ import annotations
from ..adapters.llm import compose_email_json

def compose_draft(state: dict) -> dict:
    draft = compose_email_json(state)
    return {"draft": draft}
