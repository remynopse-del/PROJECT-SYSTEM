-- Durable, owner-scoped world snapshots and a lease-based tick commit ledger.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS system_worlds (
  world_id TEXT PRIMARY KEY,
  owner_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('paused', 'active')),
  snapshot_json TEXT NOT NULL CHECK (json_valid(snapshot_json) AND json_type(snapshot_json) = 'object'),
  tick_interval_seconds INTEGER NOT NULL CHECK (tick_interval_seconds BETWEEN 300 AND 86400),
  last_tick INTEGER NOT NULL DEFAULT -1 CHECK (last_tick >= -1),
  last_event_hash TEXT NOT NULL DEFAULT 'GENESIS',
  next_tick_at TEXT NOT NULL,
  lease_owner TEXT,
  lease_until TEXT,
  failure_count INTEGER NOT NULL DEFAULT 0 CHECK (failure_count >= 0),
  last_error TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS system_worlds_owner_idx
  ON system_worlds(owner_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS system_worlds_due_idx
  ON system_worlds(status, next_tick_at, lease_until);

CREATE TABLE IF NOT EXISTS system_world_tick_events (
  world_id TEXT NOT NULL REFERENCES system_worlds(world_id) ON DELETE CASCADE,
  tick INTEGER NOT NULL CHECK (tick >= 0),
  request_hash TEXT NOT NULL,
  report_json TEXT NOT NULL CHECK (json_valid(report_json) AND json_type(report_json) = 'object'),
  state_hash TEXT NOT NULL,
  previous_hash TEXT NOT NULL,
  event_hash TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY (world_id, tick)
);

CREATE INDEX IF NOT EXISTS system_world_tick_events_created_idx
  ON system_world_tick_events(world_id, created_at DESC);

-- Enforce the per-owner world cap inside the database to avoid concurrent-create races.
CREATE TRIGGER IF NOT EXISTS system_worlds_owner_limit
BEFORE INSERT ON system_worlds
WHEN (SELECT COUNT(*) FROM system_worlds WHERE owner_id = NEW.owner_id) >= 3
BEGIN
  SELECT RAISE(ABORT, 'world limit reached');
END;
