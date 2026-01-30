# ingest-service/app/models.py
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any, Dict, Optional

class LeadSignal(BaseModel):
    # Keep flexible: you can POST any structure; we only require an email OR domain.
    source: str = Field(default="unknown")
    event_type: str = Field(default="unknown")
    email: Optional[str] = None
    domain: Optional[str] = None
    person: Optional[Dict[str, Any]] = None
    company: Optional[Dict[str, Any]] = None
    signals: Optional[Dict[str, Any]] = None
    campaign_id: Optional[str] = None
    raw: Dict[str, Any] = Field(default_factory=dict)

class ShieldLockRequest(BaseModel):
    email: str
    ttl_seconds: int = 86400  # 24h
