-- Durable owner-scoped, idempotent player context actions.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS system_world_actions (
  sequence INTEGER PRIMARY KEY AUTOINCREMENT,
  action_id TEXT NOT NULL UNIQUE,
  world_id TEXT NOT NULL REFERENCES system_worlds(world_id) ON DELETE CASCADE,
  owner_id TEXT NOT NULL,
  idempotency_key TEXT NOT NULL,
  payload_json TEXT NOT NULL CHECK (
    json_valid(payload_json) AND json_type(payload_json) = 'object'
  ),
  status TEXT NOT NULL CHECK (status IN ('queued', 'consumed', 'expired')),
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  consumed_tick INTEGER,
  consumed_at TEXT,
  UNIQUE(owner_id, world_id, idempotency_key),
  CHECK (
    (status = 'consumed' AND consumed_tick IS NOT NULL AND consumed_at IS NOT NULL)
    OR (status != 'consumed' AND consumed_tick IS NULL AND consumed_at IS NULL)
  )
);

CREATE INDEX IF NOT EXISTS system_world_actions_queue_idx
  ON system_world_actions(world_id, status, sequence);
CREATE INDEX IF NOT EXISTS system_world_actions_owner_idx
  ON system_world_actions(owner_id, created_at);

CREATE TRIGGER IF NOT EXISTS system_world_actions_world_limit
BEFORE INSERT ON system_world_actions
WHEN NEW.status = 'queued'
  AND NOT EXISTS (
    SELECT 1 FROM system_world_actions
    WHERE owner_id = NEW.owner_id AND world_id = NEW.world_id
      AND idempotency_key = NEW.idempotency_key
  )
  AND (SELECT COUNT(*) FROM system_world_actions
       WHERE world_id = NEW.world_id AND status = 'queued') >= 20
BEGIN
  SELECT RAISE(ABORT, 'queued action limit reached for world');
END;

CREATE TRIGGER IF NOT EXISTS system_world_actions_owner_limit
BEFORE INSERT ON system_world_actions
WHEN NEW.status = 'queued'
  AND NOT EXISTS (
    SELECT 1 FROM system_world_actions
    WHERE owner_id = NEW.owner_id AND world_id = NEW.world_id
      AND idempotency_key = NEW.idempotency_key
  )
  AND (SELECT COUNT(*) FROM system_world_actions
       WHERE owner_id = NEW.owner_id AND status = 'queued') >= 100
BEGIN
  SELECT RAISE(ABORT, 'queued action limit reached for owner');
END;
