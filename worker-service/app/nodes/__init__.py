# worker-service/app/nodes/__init__.py
from __future__ import annotations
from ..redis_client import get_redis

def _redis():
    return get_redis()
