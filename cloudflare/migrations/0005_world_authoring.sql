-- Optimistic-concurrency revision for owner-authored paused-world snapshots.
ALTER TABLE system_worlds
  ADD COLUMN snapshot_revision INTEGER NOT NULL DEFAULT 0
  CHECK (snapshot_revision >= 0);
