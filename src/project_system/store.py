"""SQLite persistence for claims, searchable text, sources, and provenance."""
import sqlite3
from datetime import datetime, timezone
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
            db.execute("""CREATE TABLE IF NOT EXISTS claims (
                claim_id TEXT PRIMARY KEY, text TEXT NOT NULL,
                classification TEXT NOT NULL, confidence REAL,
                rationale TEXT NOT NULL, created_at TEXT NOT NULL,
                review_status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (review_status IN ('pending', 'approved', 'rejected')),
                reviewed_at TEXT, reviewed_by TEXT)""")
            claim_columns = {row["name"] for row in db.execute("PRAGMA table_info(claims)")}
            for name, definition in (
                ("review_status", "TEXT NOT NULL DEFAULT 'pending'"),
                ("reviewed_at", "TEXT"),
                ("reviewed_by", "TEXT"),
            ):
                if name not in claim_columns:
                    db.execute(f"ALTER TABLE claims ADD COLUMN {name} {definition}")
            db.execute("""CREATE TABLE IF NOT EXISTS sources (
                source_id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT,
                publisher TEXT, published_at TEXT, accessed_at TEXT NOT NULL,
                access_notes TEXT NOT NULL DEFAULT '', provider TEXT NOT NULL DEFAULT '',
                external_id TEXT NOT NULL DEFAULT '', origin_id TEXT NOT NULL DEFAULT '')""")
            columns = {row["name"] for row in db.execute("PRAGMA table_info(sources)")}
            for name in ("provider", "external_id", "origin_id"):
                if name not in columns:
                    db.execute(f"ALTER TABLE sources ADD COLUMN {name} TEXT NOT NULL DEFAULT ''")
            db.execute("""CREATE TABLE IF NOT EXISTS claim_sources (
                claim_id TEXT NOT NULL REFERENCES claims(claim_id),
                source_id TEXT NOT NULL REFERENCES sources(source_id),
                relationship TEXT NOT NULL CHECK (
                    relationship IN ('supports', 'contradicts', 'context')),
                locator TEXT NOT NULL DEFAULT '',
                PRIMARY KEY (claim_id, source_id, relationship))""")
            relationship_columns = {row["name"] for row in db.execute("PRAGMA table_info(claim_sources)")}
            if "locator" not in relationship_columns:
                db.execute("ALTER TABLE claim_sources ADD COLUMN locator TEXT NOT NULL DEFAULT ''")
            db.execute("""CREATE TABLE IF NOT EXISTS claim_source_reviews (
                claim_id TEXT NOT NULL,
                source_id TEXT NOT NULL,
                relationship TEXT NOT NULL,
                assessment TEXT NOT NULL CHECK (
                    assessment IN ('supports', 'contradicts', 'context', 'insufficient')),
                rationale TEXT NOT NULL,
                reviewed_at TEXT NOT NULL,
                reviewed_by TEXT NOT NULL,
                PRIMARY KEY (claim_id, source_id, relationship),
                FOREIGN KEY (claim_id, source_id, relationship)
                    REFERENCES claim_sources(claim_id, source_id, relationship)
                    ON DELETE CASCADE)""")
            db.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS claims_fts
                USING fts5(claim_id UNINDEXED, text, classification)""")
            db.execute("""CREATE TRIGGER IF NOT EXISTS claims_ai AFTER INSERT ON claims BEGIN
                INSERT INTO claims_fts(claim_id, text, classification)
                VALUES (new.claim_id, new.text, new.classification);
            END""")
            db.execute("""CREATE TRIGGER IF NOT EXISTS claims_ad AFTER DELETE ON claims BEGIN
                DELETE FROM claims_fts WHERE claim_id = old.claim_id;
            END""")
            db.execute("""INSERT INTO claims_fts(claim_id, text, classification)
                SELECT c.claim_id, c.text, c.classification FROM claims c
                WHERE NOT EXISTS (SELECT 1 FROM claims_fts f WHERE f.claim_id = c.claim_id)""")

    def add_claim(self, claim: Claim) -> None:
        with self._connect() as db:
            db.execute("""INSERT INTO claims
                (claim_id, text, classification, confidence, rationale, created_at)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (claim.claim_id, claim.text, claim.classification.value,
                 claim.confidence, claim.rationale, claim.created_at))

    def list_claims(self) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("SELECT * FROM claims ORDER BY created_at, claim_id").fetchall()
        return [dict(row) for row in rows]

    def search_claims(self, query: str, limit: int = 20) -> list[dict]:
        if not query.strip():
            raise ValueError("Search query cannot be empty")
        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")
        with self._connect() as db:
            rows = db.execute("""SELECT c.* FROM claims_fts f
                JOIN claims c ON c.claim_id = f.claim_id
                WHERE claims_fts MATCH ? ORDER BY rank LIMIT ?""",
                (query, limit)).fetchall()
        return [dict(row) for row in rows]

    def search_reviewed_claims(self, query: str, limit: int = 20) -> list[dict]:
        """Search only claims explicitly approved after source-link inspection."""
        if not query.strip():
            raise ValueError("Search query cannot be empty")
        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100")
        with self._connect() as db:
            rows = db.execute("""SELECT c.* FROM claims_fts f
                JOIN claims c ON c.claim_id = f.claim_id
                WHERE claims_fts MATCH ? AND c.review_status = 'approved'
                ORDER BY rank LIMIT ?""", (query, limit)).fetchall()
        return [dict(row) for row in rows]

    def add_source(self, source: Source) -> bool:
        with self._connect() as db:
            cursor = db.execute("""INSERT OR IGNORE INTO sources
                (source_id, title, url, publisher, published_at, accessed_at,
                 access_notes, provider, external_id, origin_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (source.source_id, source.title, source.url, source.publisher,
                 source.published_at, source.accessed_at, source.access_notes,
                 source.provider, source.external_id, source.origin_id))
        return cursor.rowcount == 1

    def list_sources(self) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("SELECT * FROM sources ORDER BY accessed_at DESC, source_id").fetchall()
        return [dict(row) for row in rows]

    def link_source(self, claim_id: str, source_id: str, relationship: str, locator: str = "") -> None:
        if relationship not in {"supports", "contradicts", "context"}:
            raise ValueError("Relationship must be supports, contradicts, or context")
        if not isinstance(locator, str):
            raise ValueError("Source locator must be a string")
        with self._connect() as db:
            cursor = db.execute(
                "INSERT INTO claim_sources (claim_id, source_id, relationship, locator) VALUES (?, ?, ?, ?)",
                (claim_id, source_id, relationship, locator.strip()),
            )
            if cursor.rowcount == 1:
                db.execute(
                    "UPDATE claims SET review_status = 'pending', reviewed_at = NULL, reviewed_by = NULL "
                    "WHERE claim_id = ?",
                    (claim_id,),
                )

    def review_source_link(
        self, claim_id: str, source_id: str, relationship: str,
        assessment: str, rationale: str, reviewer: str,
    ) -> None:
        """Record a human inspection of one linked source locator; this is not automated verification."""
        if relationship not in {"supports", "contradicts", "context"}:
            raise ValueError("Relationship must be supports, contradicts, or context")
        if assessment not in {"supports", "contradicts", "context", "insufficient"}:
            raise ValueError("Assessment must be supports, contradicts, context, or insufficient")
        if assessment not in {relationship, "insufficient"}:
            raise ValueError("Assessment must match the linked relationship or be insufficient")
        if not isinstance(rationale, str) or not rationale.strip() or len(rationale.strip()) > 2000:
            raise ValueError("Review rationale must be non-empty and at most 2000 characters")
        if not isinstance(reviewer, str) or not reviewer.strip() or len(reviewer.strip()) > 200:
            raise ValueError("Reviewer must be non-empty and at most 200 characters")
        with self._connect() as db:
            linked = db.execute(
                """SELECT 1 FROM claim_sources
                   WHERE claim_id = ? AND source_id = ? AND relationship = ?""",
                (claim_id, source_id, relationship),
            ).fetchone()
            if linked is None:
                raise ValueError("The specified source relationship is not linked to this claim")
            db.execute(
                """INSERT INTO claim_source_reviews
                   (claim_id, source_id, relationship, assessment, rationale, reviewed_at, reviewed_by)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(claim_id, source_id, relationship) DO UPDATE SET
                     assessment = excluded.assessment, rationale = excluded.rationale,
                     reviewed_at = excluded.reviewed_at, reviewed_by = excluded.reviewed_by""",
                (claim_id, source_id, relationship, assessment, rationale.strip(),
                 datetime.now(timezone.utc).isoformat(), reviewer.strip()),
            )
            db.execute(
                "UPDATE claims SET review_status = 'pending', reviewed_at = NULL, reviewed_by = NULL "
                "WHERE claim_id = ?",
                (claim_id,),
            )

    def sources_for_claim(self, claim_id: str) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("""SELECT s.*, cs.relationship, cs.locator,
                    csr.assessment AS reviewed_assessment,
                    csr.rationale AS review_rationale,
                    csr.reviewed_at AS source_reviewed_at,
                    csr.reviewed_by AS source_reviewed_by
                FROM sources s
                JOIN claim_sources cs ON cs.source_id = s.source_id
                LEFT JOIN claim_source_reviews csr
                  ON csr.claim_id = cs.claim_id AND csr.source_id = cs.source_id
                 AND csr.relationship = cs.relationship
                WHERE cs.claim_id = ? ORDER BY s.title""", (claim_id,)).fetchall()
        return [dict(row) for row in rows]

    def set_claim_review(self, claim_id: str, status: str, reviewer: str) -> None:
        """Record retrieval eligibility only after every linked source locator was inspected."""
        if status not in {"pending", "approved", "rejected"}:
            raise ValueError("Review status must be pending, approved, or rejected")
        if not isinstance(reviewer, str) or not reviewer.strip() or len(reviewer.strip()) > 200:
            raise ValueError("Reviewer must be a non-empty name or identifier up to 200 characters")
        with self._connect() as db:
            exists = db.execute("SELECT 1 FROM claims WHERE claim_id = ?", (claim_id,)).fetchone()
            if exists is None:
                raise ValueError(f"Unknown claim ID: {claim_id}")
            if status == "approved":
                links = db.execute(
                    """SELECT cs.relationship, csr.assessment FROM claim_sources cs
                       LEFT JOIN claim_source_reviews csr
                         ON csr.claim_id = cs.claim_id AND csr.source_id = cs.source_id
                        AND csr.relationship = cs.relationship
                       WHERE cs.claim_id = ?""", (claim_id,)
                ).fetchall()
                if not links:
                    raise ValueError("A claim needs at least one linked source before approval")
                if any(link["assessment"] is None for link in links):
                    raise ValueError("Every linked source locator must be reviewed before approval")
                if any(
                    link["assessment"] not in {link["relationship"], "insufficient"}
                    for link in links
                ):
                    raise ValueError("Each source assessment must match its linked relationship")
                if not any(
                    link["relationship"] == "supports" and link["assessment"] == "supports"
                    for link in links
                ):
                    raise ValueError("At least one inspected supporting source must support the claim")
            reviewed_at = datetime.now(timezone.utc).isoformat()
            db.execute("""UPDATE claims SET review_status = ?, reviewed_at = ?, reviewed_by = ?
                WHERE claim_id = ?""", (status, reviewed_at, reviewer.strip(), claim_id))

    def evidence_summary_for_claim(self, claim_id: str) -> dict:
        sources = self.sources_for_claim(claim_id)
        supporting = [s for s in sources if s["relationship"] == "supports"]
        contradicting = [s for s in sources if s["relationship"] == "contradicts"]
        independent_origins = {s.get("origin_id") or s["source_id"] for s in supporting}
        reviewed = [s for s in sources if s.get("reviewed_assessment")]
        return {
            "sources": sources,
            "supporting_source_count": len(supporting),
            "independent_support_count": len(independent_origins),
            "contradicting_source_count": len(contradicting),
            "reviewed_link_count": len(reviewed),
            "unreviewed_link_count": len(sources) - len(reviewed),
        }
