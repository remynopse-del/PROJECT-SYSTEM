-- Read-only, complete-snapshot projection of human-approved Python ledger records.
-- A single active snapshot pointer makes replacement/revocation atomic.
CREATE TABLE IF NOT EXISTS system_knowledge_control (
  singleton_id INTEGER PRIMARY KEY CHECK (singleton_id = 1),
  active_snapshot_id TEXT,
  generated_at TEXT NOT NULL
);
INSERT OR IGNORE INTO system_knowledge_control
  (singleton_id, active_snapshot_id, generated_at)
VALUES (1, NULL, '1970-01-01T00:00:00.000Z');

CREATE TABLE IF NOT EXISTS system_knowledge_claims (
  snapshot_id TEXT NOT NULL,
  claim_id TEXT NOT NULL,
  text TEXT NOT NULL CHECK (length(text) BETWEEN 1 AND 4000),
  classification TEXT NOT NULL CHECK (classification IN (
    'verified', 'documented', 'scientific_theory', 'hypothesis',
    'anecdotal', 'disputed', 'fictional', 'unknown'
  )),
  confidence REAL CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1),
  rationale TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  review_status TEXT NOT NULL CHECK (review_status = 'approved'),
  reviewed_at TEXT NOT NULL,
  reviewed_by TEXT NOT NULL,
  sources_json TEXT NOT NULL CHECK (json_valid(sources_json) AND json_type(sources_json) = 'array'),
  PRIMARY KEY (snapshot_id, claim_id)
);
CREATE INDEX IF NOT EXISTS system_knowledge_claims_snapshot_idx
  ON system_knowledge_claims(snapshot_id, classification);

-- Store the exact evidence cards used for each assistant answer so history
-- reopens with the same provenance rather than silently showing new sources.
ALTER TABLE system_conversation_messages
  ADD COLUMN evidence_json TEXT NOT NULL DEFAULT '[]'
  CHECK (json_valid(evidence_json) AND json_type(evidence_json) = 'array');
