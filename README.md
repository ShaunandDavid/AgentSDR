# XenTeck Radar (Lead Intelligence Engine)

Radar is Product C in the XenTeck portfolio. It is the **decision engine** that scores leads and publishes route recommendations to Titan.

Scope:
1. Ingest lead signals.
2. Enrich and score.
3. Publish `RadarDecision` records to Redis Stream `stream:radar_decisions`.
4. Accept feedback from Titan to improve scoring later.

Radar does **not** send outreach messages in v1.

## Stack

1. FastAPI ingest service.
2. FastAPI worker service with LangGraph pipeline.
3. Redis (job queue + decisions stream).
4. Postgres (durable jobs, checkpoints, decisions, feedback).

## Quick Start

1. Copy env template:
   - `cp .env.example .env`
2. Start services:
   - `docker compose up --build`

## API Endpoints

Ingest (`:8000`):
1. `POST /webhooks/signal` - ingest lead signal and enqueue decision job.
2. `POST /shield/lock` - set inbound lock key (shared identity scheme).
3. `POST /feedback` - ingest Titan feedback (outcome/execution).
4. `GET /health`

Worker (`:8001`):
1. `GET /health`

## Sample cURL

```bash
curl -X POST http://localhost:8000/webhooks/signal \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id":"default",
    "source":"clay",
    "event_type":"job_change",
    "email":"john+test@acme.com",
    "signals":{"job_change":true,"funding":false,"tech_install":true},
    "raw":{"title":"VP Operations"}
  }'
```

Then inspect decisions in Redis stream `stream:radar_decisions`.

## Contract

Radar emits `RadarDecision` with:
1. `decision_id`, `idempotency_key`, `trace_id`
2. `score`, `signal_tier`, `execution_tier`, `recommended_route`
3. `reason_codes`, `evidence_fields`, `ruleset_version`, `model_version`
4. `expires_at`, `created_at`

See `docs/RADAR_REPURPOSE_PLAN.md` for the repurpose map.
