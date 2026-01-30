-- db/init.sql
-- Minimal schema for Level 2 "Durable, Small & Hard" MAS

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

-- Idempotency + send log
CREATE TABLE IF NOT EXISTS sent_log (
  id BIGSERIAL PRIMARY KEY,
  person_key TEXT NOT NULL,
  campaign_id TEXT NOT NULL,
  channel TEXT NOT NULL,
  date_bucket DATE NOT NULL,
  idempotency_key TEXT NOT NULL UNIQUE,
  provider TEXT NOT NULL,
  provider_message_id TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sent_log_person ON sent_log(person_key);

-- Scoring weights (simple, governed updates)
CREATE TABLE IF NOT EXISTS scoring_weights (
  key TEXT PRIMARY KEY,
  weight NUMERIC NOT NULL
);

-- Seed weights if empty
INSERT INTO scoring_weights(key, weight)
VALUES
  ('job_change', 20),
  ('funding', 30),
  ('tech_install', 25),
  ('website_visit', 35),
  ('title_bonus', 10)
ON CONFLICT (key) DO NOTHING;
