"""SQLite persistence for claims, sources, and provenance links."""
import sqlite3
from pathlib import Path
from .models import Claim
from .sources import Source


class KnowledgeStore:
    def __init__(self, database: str | Path):
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self.initialise()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialise(self) -> None:
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS claims (
                    claim_id TEXT PRIMARY KEY, text TEXT NOT NULL,
                    classification TEXT NOT NULL, confidence REAL,
                    rationale TEXT NOT NULL, created_at TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS sources (
                    source_id TEXT PRIMARY KEY, title TEXT NOT NULL,
                    url TEXT, publisher TEXT, published_at TEXT,
                    accessed_at TEXT NOT NULL, access_notes TEXT NOT NULL DEFAULT ''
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

    def add_source(self, source: Source) -> None:
        with self._connect() as db:
            db.execute(
                """INSERT INTO sources
                (source_id, title, url, publisher, published_at, accessed_at, access_notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (source.source_id, source.title, source.url, source.publisher,
                 source.published_at, source.accessed_at, source.access_notes),
            )

    def list_sources(self) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT * FROM sources ORDER BY accessed_at DESC, source_id"
            ).fetchall()
        return [dict(row) for row in rows]

    def link_source(self, claim_id: str, source_id: str, relationship: str) -> None:
        if relationship not in {"supports", "contradicts", "context"}:
            raise ValueError("Relationship must be supports, contradicts, or context")
        with self._connect() as db:
            db.execute(
                "INSERT INTO claim_sources (claim_id, source_id, relationship) VALUES (?, ?, ?)",
                (claim_id, source_id, relationship),
            )

    def sources_for_claim(self, claim_id: str) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                """SELECT s.*, cs.relationship FROM sources s
                JOIN claim_sources cs ON cs.source_id = s.source_id
                WHERE cs.claim_id = ? ORDER BY s.title""", (claim_id,)
            ).fetchall()
        return [dict(row) for row in rows]
