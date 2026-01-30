# XenTeck Level 2 Agent SDR (Local-First Docker + VS Code)

This is the **final-state** (Durable + Small & Hard) MAS:
- FastAPI ingest service (validates + normalizes + enqueues jobs)
- Worker service (Redis durable queue + LangGraph state machine)
- Redis (queue + locks + breakers)
- Postgres (jobs + golden record + checkpoints + idempotency)

## Quick start

1) Create a `.env` file from `.env.example`
2) Start:
   docker compose up --build

### Ingest (port 8000)
- POST /webhooks/signal
- POST /shield/lock
- GET /health

### Worker (port 8001)
- GET /health

## Smoke test (example)

Lock a lead (simulate Shield):
curl -X POST http://localhost:8000/shield/lock \
  -H "Content-Type: application/json" \
  -d '{"email":"john+test@acme.com","ttl_seconds":86400}'

Send a signal:
curl -X POST http://localhost:8000/webhooks/signal \
  -H "Content-Type: application/json" \
  -d '{
    "source":"clay",
    "event_type":"job_change",
    "email":"john+test@acme.com",
    "signals":{"job_change":true,"funding":false,"tech_install":true},
    "raw":{"title":"VP Operations"}
  }'

Because Shield lock is active, the worker will terminate safely.

## Notes

- Default mode is **MOCK** for enrichment, LLM, and sending.
- To use real providers, set:
  - LLM_PROVIDER=openai or anthropic and set API keys
  - SEND_PROVIDER=webhook + SEND_WEBHOOK_URL
  - ENRICH_PROVIDER=webhook + ENRICH_WEBHOOK_URL
