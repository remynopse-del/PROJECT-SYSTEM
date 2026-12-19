"""Small local SQLite store for claims and source provenance."""
import sqlite3
from pathlib import Path
from .models import Claim


class KnowledgeStore:
    def __init__(self, database: str | Path):
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self.initialise()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        return connection

    def initialise(self) -> None:
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS claims (
                    claim_id TEXT PRIMARY KEY,
                    text TEXT NOT NULL,
                    classification TEXT NOT NULL,
                    confidence REAL,
                    rationale TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS sources (
                    source_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    url TEXT,
                    publisher TEXT,
                    published_at TEXT,
                    accessed_at TEXT NOT NULL,
                    access_notes TEXT NOT NULL DEFAULT ''
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS claim_sources (
                    claim_id TEXT NOT NULL REFERENCES claims(claim_id),
                    source_id TEXT NOT NULL REFERENCES sources(source_id),
                    relationship TEXT NOT NULL CHECK (
                        relationship IN ('supports', 'contradicts', 'context')
                    ),
                    PRIMARY KEY (claim_id, source_id, relationship)
                )
            """)

    def add_claim(self, claim: Claim) -> None:
        with self._connect() as db:
            db.execute(
                """INSERT INTO claims
                (claim_id, text, classification, confidence, rationale, created_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (claim.claim_id, claim.text, claim.classification.value,
                 claim.confidence, claim.rationale, claim.created_at),
            )

    def list_claims(self) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT * FROM claims ORDER BY created_at, claim_id"
            ).fetchall()
        return [dict(row) for row in rows]
