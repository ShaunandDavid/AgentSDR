# worker-service/app/checkpoint.py
from __future__ import annotations
import json
from .db import get_conn

def save_checkpoint(job_id: str, node: str, state: dict):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO job_checkpoints(job_id, node, state) VALUES (%s, %s, %s::jsonb)",
                (job_id, node, json.dumps(state))
            )
