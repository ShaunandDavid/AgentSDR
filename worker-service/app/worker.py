# worker-service/app/worker.py
from __future__ import annotations
import time
import traceback
from fastapi import FastAPI
from .redis_client import get_redis
from .db import get_conn
from .graph import APP
from . import settings

app = FastAPI(title="XenTeck Level 2 - Worker Service")

@app.get("/health")
def health():
    return {"ok": True}

def _now_ts() -> int:
    return int(time.time())

def _move_due_delayed(r):
    now = _now_ts()
    due = r.zrangebyscore(settings.JOB_DELAYED_ZSET, 0, now, start=0, num=50)
    if not due:
        return 0
    moved = 0
    for job_id in due:
        # Remove then queue
        if r.zrem(settings.JOB_DELAYED_ZSET, job_id):
            r.lpush(settings.JOB_QUEUE_KEY, job_id)
            moved += 1
    return moved

def _job_get(job_id: str) -> dict:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT payload, status, attempts FROM jobs WHERE id=%s", (job_id,))
            row = cur.fetchone()
            if not row:
                return {}
            payload, status, attempts = row
    return {"payload": payload, "status": status, "attempts": attempts}

def _job_set_status(job_id: str, status: str, last_error: str | None = None):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE jobs SET status=%s, last_error=%s, updated_at=NOW() WHERE id=%s",
                (status, last_error, job_id)
            )

def _job_inc_attempt(job_id: str, err: str):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE jobs SET attempts=attempts+1, last_error=%s, updated_at=NOW() WHERE id=%s",
                (err, job_id)
            )

def _ack_processing(r, job_id: str):
    # Remove a single occurrence from processing list
    r.lrem(settings.JOB_PROCESSING_KEY, 1, job_id)

def _requeue_with_backoff(r, job_id: str, attempt: int):
    # Exponential-ish backoff: 30s, 60s, 120s, 240s...
    delay = min(30 * (2 ** max(0, attempt - 1)), 15 * 60)
    due = _now_ts() + delay
    r.zadd(settings.JOB_DELAYED_ZSET, {job_id: due})

def start_worker_forever():
    r = get_redis()

    # Safety: if container restarted, move anything stuck in processing back to queue.
    # Idempotency prevents duplicate sends.
    while True:
        stuck = r.rpop(settings.JOB_PROCESSING_KEY)
        if not stuck:
            break
        r.lpush(settings.JOB_QUEUE_KEY, stuck)

    print("[worker] started")

    while True:
        try:
            _move_due_delayed(r)

            job_id = r.brpoplpush(settings.JOB_QUEUE_KEY, settings.JOB_PROCESSING_KEY, timeout=5)
            if not job_id:
                continue

            meta = _job_get(job_id)
            if not meta:
                _ack_processing(r, job_id)
                continue

            if meta["status"] == "COMPLETED":
                _ack_processing(r, job_id)
                continue

            payload = meta["payload"] or {}
            attempts = int(meta["attempts"] or 0)

            if attempts >= settings.MAX_JOB_ATTEMPTS:
                _job_set_status(job_id, "DEAD", last_error=meta.get("last_error"))
                _ack_processing(r, job_id)
                continue

            _job_set_status(job_id, "RUNNING")

            # Invoke the MAS graph
            state = {
                "job_id": job_id,
                "trace_id": payload.get("trace_id"),
                "tenant_id": payload.get("tenant_id", settings.DEFAULT_TENANT_ID),
                "source": payload.get("source", "unknown"),
                "event_type": payload.get("event_type", "unknown"),
                "raw": payload,
            }
            APP.invoke(state)

            _job_set_status(job_id, "COMPLETED")
            _ack_processing(r, job_id)

        except Exception as e:
            err = f"{type(e).__name__}: {e}"
            tb = traceback.format_exc()
            print("[worker] error", err)
            print(tb)

            # If we know job_id, increment attempts and delay retry
            try:
                if 'job_id' in locals() and job_id:
                    _job_inc_attempt(job_id, err)
                    _requeue_with_backoff(r, job_id, attempts + 1)
                    _ack_processing(r, job_id)
            except Exception:
                pass

if __name__ == "__main__":
    # Run worker loop + keep health endpoint available
    import threading
    import uvicorn

    t = threading.Thread(target=start_worker_forever, daemon=True)
    t.start()

    uvicorn.run(app, host="0.0.0.0", port=8001)
