# Radar Repurpose Plan

Date: 2026-02-07
Status: v1 implemented baseline

## Objective

Convert AgentSDR into Radar, a decision-only Lead Intelligence Engine that publishes route recommendations to Titan.

## Boundary

1. Radar owns:
   - enrichment
   - scoring
   - route recommendation
   - explainability metadata
2. Titan owns:
   - execution gating
   - lock/cooldown safety
   - dispatch/retry/DLQ

## Keep

1. Docker stack (`redis`, `postgres`, `ingest-service`, `worker-service`).
2. Durable job queue + retry loop.
3. LangGraph-based decision flow.
4. Existing enrichment adapter with mock/webhook mode.

## Remove From Active Path

1. Outbound send adapters.
2. Draft composition node.
3. Direct handoff/sending nodes.

## Added in this repurpose

1. `RadarDecision` contract model.
2. Decision persistence table (`radar_decisions`).
3. Decision publication to Redis stream (`stream:radar_decisions`).
4. Feedback ingestion endpoint (`POST /feedback`).
5. Feedback table (`radar_feedback`).
6. Hashed contact identity support (`contact_hash`).

## Core Flow

1. `POST /webhooks/signal` -> enqueue job.
2. Worker processes job:
   - resolve identity
   - guardrail check
   - enrichment
   - scoring
   - policy gate
   - decision build
   - decision publish
3. Titan consumes `stream:radar_decisions`.
4. Titan sends outcome/execution feedback back to `POST /feedback`.

## Next Steps

1. Add automated tests for decision contract and idempotency gate.
2. Add Redis stream consumer-group smoke script for Titan integration.
3. Add scoring calibration CLI and feedback-driven weight update job.
