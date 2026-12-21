PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS system_jobs (
  job_id TEXT PRIMARY KEY,
  idempotency_key TEXT NOT NULL UNIQUE,
  job_type TEXT NOT NULL CHECK (job_type IN ('research.metadata', 'research.review', 'system.healthcheck')),
  payload_json TEXT NOT NULL CHECK (json_valid(payload_json)),
  status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'completed', 'dead_letter', 'cancelled')),
  attempt_count INTEGER NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
  max_attempts INTEGER NOT NULL DEFAULT 3 CHECK (max_attempts BETWEEN 1 AND 10),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  lease_owner TEXT,
  lease_until TEXT,
  result_json TEXT CHECK (result_json IS NULL OR json_valid(result_json)),
  last_error TEXT
);

CREATE INDEX IF NOT EXISTS system_jobs_claim_idx
  ON system_jobs(status, created_at, lease_until);

CREATE TABLE IF NOT EXISTS system_queue_control (
  singleton_id INTEGER PRIMARY KEY CHECK (singleton_id = 1),
  paused INTEGER NOT NULL DEFAULT 0 CHECK (paused IN (0, 1)),
  pause_reason TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL
);

INSERT OR IGNORE INTO system_queue_control
  (singleton_id, paused, pause_reason, updated_at)
VALUES (1, 0, '', '1970-01-01T00:00:00.000Z');

CREATE TABLE IF NOT EXISTS system_usage_daily (
  usage_day TEXT PRIMARY KEY,
  api_requests INTEGER NOT NULL DEFAULT 0,
  jobs_claimed INTEGER NOT NULL DEFAULT 0,
  jobs_completed INTEGER NOT NULL DEFAULT 0,
  quota_paused INTEGER NOT NULL DEFAULT 0,
  dispatches_sent INTEGER NOT NULL DEFAULT 0,
  dispatch_failures INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS system_usage_daily (
  usage_day TEXT PRIMARY KEY,
  api_requests INTEGER NOT NULL DEFAULT 0,
  jobs_claimed INTEGER NOT NULL DEFAULT 0,
  jobs_completed INTEGER NOT NULL DEFAULT 0,
  quota_paused INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS system_sources (
  source_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  url TEXT,
  publisher TEXT NOT NULL DEFAULT '',
  published_at TEXT,
  accessed_at TEXT NOT NULL,
  provider TEXT NOT NULL CHECK (provider IN ('crossref', 'openalex', 'arxiv')),
  external_id TEXT NOT NULL,
  origin_id TEXT NOT NULL DEFAULT '',
  UNIQUE(provider, external_id)
);

CREATE INDEX IF NOT EXISTS system_sources_accessed_idx
  ON system_sources(accessed_at DESC);
