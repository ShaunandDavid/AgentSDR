-- db/init.sql
-- Radar schema: decisioning and feedback (no direct outbound execution).

CREATE TABLE IF NOT EXISTS leads (
  person_key TEXT PRIMARY KEY,
  account_key TEXT NOT NULL,
  email TEXT,
  domain TEXT,
  raw JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS jobs (
  id UUID PRIMARY KEY,
  status TEXT NOT NULL,
  payload JSONB NOT NULL,
  attempts INT NOT NULL DEFAULT 0,
  last_error TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);

CREATE TABLE IF NOT EXISTS job_checkpoints (
  id BIGSERIAL PRIMARY KEY,
  job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
  node TEXT NOT NULL,
  state JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_job_checkpoints_job ON job_checkpoints(job_id);

CREATE TABLE IF NOT EXISTS suppression_list (
  person_key TEXT PRIMARY KEY,
  reason TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS competitor_domains (
  domain TEXT PRIMARY KEY,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS radar_decisions (
  decision_id UUID PRIMARY KEY,
  idempotency_key TEXT NOT NULL UNIQUE,
  trace_id UUID NOT NULL,
  job_id UUID REFERENCES jobs(id) ON DELETE SET NULL,
  tenant_id TEXT NOT NULL DEFAULT 'default',
  lead_id TEXT NOT NULL,
  contact_hash TEXT NOT NULL,
  score INT NOT NULL CHECK (score >= 0 AND score <= 100),
  signal_tier TEXT NOT NULL,
  execution_tier TEXT NOT NULL,
  recommended_route TEXT NOT NULL,
  reason_codes JSONB NOT NULL DEFAULT '[]'::jsonb,
  confidence_score NUMERIC NOT NULL,
  ruleset_version TEXT NOT NULL,
  model_version TEXT NOT NULL,
  evidence_fields JSONB NOT NULL DEFAULT '[]'::jsonb,
  strategy_context JSONB NOT NULL DEFAULT '{}'::jsonb,
  expires_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_radar_decisions_route ON radar_decisions(recommended_route);
CREATE INDEX IF NOT EXISTS idx_radar_decisions_created ON radar_decisions(created_at DESC);

CREATE TABLE IF NOT EXISTS radar_feedback (
  id BIGSERIAL PRIMARY KEY,
  decision_id UUID,
  trace_id UUID,
  tenant_id TEXT NOT NULL DEFAULT 'default',
  feedback_type TEXT NOT NULL,
  feedback_value TEXT NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_radar_feedback_decision ON radar_feedback(decision_id);
CREATE INDEX IF NOT EXISTS idx_radar_feedback_type ON radar_feedback(feedback_type, feedback_value);

CREATE TABLE IF NOT EXISTS scoring_weights (
  key TEXT PRIMARY KEY,
  weight NUMERIC NOT NULL
);

INSERT INTO scoring_weights(key, weight)
VALUES
  ('job_change', 20),
  ('funding', 30),
  ('tech_install', 25),
  ('website_visit', 35),
  ('title_bonus', 10),
  ('pricing_page_visit', 40),
  ('g2_intent', 30),
  ('hiring_velocity', 12)
ON CONFLICT (key) DO NOTHING;
