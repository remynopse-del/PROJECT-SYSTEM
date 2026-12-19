"""Metadata-only intake and chapter coverage for authorised LitRPG sources.

Email attachment discovery is not proof of processing permission. New chapters start
in awaiting_permission and cannot enter extraction until an explicit basis is recorded.
"""
from __future__ import annotations

import hashlib
import sqlite3
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class IntakeStatus(str, Enum):
    DISCOVERED = "discovered"
    AWAITING_PERMISSION = "awaiting_permission"
    AUTHORISED = "authorised"
    PROCESSING = "processing"
    PROCESSED = "processed"
    REVIEWED = "reviewed"
    REJECTED = "rejected"


@dataclass(frozen=True, slots=True)
class BookRecord:
    book_id: str
    title: str
    author: str
    edition: str
    origin: str = "user_upload"


@dataclass(frozen=True, slots=True)
class ChapterRecord:
    book_id: str
    chapter_ref: str
    filename: str
    status: str
    permission_basis: str | None
    permission_details: str
    checksum_sha256: str | None
    updated_at: str


def sha256_file(path: str | Path) -> str:
    """Return a streaming SHA-256 checksum without retaining file contents."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class BookIntakeManifest:
    """Track book metadata, permission decisions, and chapter-level coverage."""

    def __init__(self, database: str | Path):
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS intake_books (
                book_id TEXT PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL,
                edition TEXT NOT NULL, origin TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
            db.execute("""CREATE TABLE IF NOT EXISTS intake_chapters (
                book_id TEXT NOT NULL REFERENCES intake_books(book_id),
                chapter_ref TEXT NOT NULL, filename TEXT NOT NULL,
                status TEXT NOT NULL, permission_basis TEXT,
                permission_details TEXT NOT NULL DEFAULT '', checksum_sha256 TEXT,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (book_id, chapter_ref))""")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def add_book(self, book: BookRecord) -> bool:
        if any(not value.strip() for value in (book.book_id, book.title, book.author, book.edition, book.origin)):
            raise ValueError("Book ID, title, author, edition, and origin are required")
        with self._connect() as db:
            cursor = db.execute(
                "INSERT OR IGNORE INTO intake_books (book_id, title, author, edition, origin) VALUES (?, ?, ?, ?, ?)",
                (book.book_id, book.title, book.author, book.edition, book.origin),
            )
        return cursor.rowcount == 1

    def add_chapter(self, book_id: str, chapter_ref: str, filename: str,
                    checksum_sha256: str | None = None) -> bool:
        if any(not value.strip() for value in (book_id, chapter_ref, filename)):
            raise ValueError("Book ID, chapter reference, and filename are required")
        if checksum_sha256 is not None:
            checksum_sha256 = checksum_sha256.lower()
            if len(checksum_sha256) != 64 or any(c not in "0123456789abcdef" for c in checksum_sha256):
                raise ValueError("Checksum must be a 64-character SHA-256 hex digest")
        with self._connect() as db:
            cursor = db.execute("""INSERT OR IGNORE INTO intake_chapters
                (book_id, chapter_ref, filename, status, checksum_sha256)
                VALUES (?, ?, ?, ?, ?)""",
                (book_id, chapter_ref, filename, IntakeStatus.AWAITING_PERMISSION.value, checksum_sha256))
        return cursor.rowcount == 1

    def set_status(self, book_id: str, chapter_ref: str, status: IntakeStatus,
                   permission_basis: str | None = None,
                   permission_details: str = "") -> None:
        if not isinstance(status, IntakeStatus):
            raise ValueError("Status must be an IntakeStatus value")
        if status in {IntakeStatus.AUTHORISED, IntakeStatus.PROCESSING,
                      IntakeStatus.PROCESSED, IntakeStatus.REVIEWED} and not permission_basis:
            raise ValueError("An explicit permission basis is required before extraction")
        if permission_basis in {"open_license", "explicit_permission"} and not permission_details.strip():
            raise ValueError("Open-license or explicit permission requires details")
        with self._connect() as db:
            row = db.execute("""SELECT status, permission_basis FROM intake_chapters
                WHERE book_id = ? AND chapter_ref = ?""", (book_id, chapter_ref)).fetchone()
            if row is None:
                raise KeyError(f"Unknown chapter: {book_id}/{chapter_ref}")
            if row["status"] == IntakeStatus.REJECTED.value and status != IntakeStatus.REJECTED:
                raise ValueError("Rejected chapters cannot be reactivated; create a new reviewed intake record")
            if status in {IntakeStatus.PROCESSING, IntakeStatus.PROCESSED, IntakeStatus.REVIEWED}:
                if row["permission_basis"] is None and permission_basis is None:
                    raise ValueError("Chapter has no recorded permission decision")
            db.execute("""UPDATE intake_chapters SET status = ?,
                permission_basis = COALESCE(?, permission_basis),
                permission_details = CASE WHEN ? = '' THEN permission_details ELSE ? END,
                updated_at = CURRENT_TIMESTAMP
                WHERE book_id = ? AND chapter_ref = ?""",
                (status.value, permission_basis, permission_details, permission_details, book_id, chapter_ref))

    def chapters(self, book_id: str | None = None) -> list[ChapterRecord]:
        with self._connect() as db:
            if book_id is None:
                rows = db.execute("SELECT * FROM intake_chapters ORDER BY book_id, chapter_ref").fetchall()
            else:
                rows = db.execute("SELECT * FROM intake_chapters WHERE book_id = ? ORDER BY chapter_ref",
                                  (book_id,)).fetchall()
        return [ChapterRecord(**dict(row) | {}) for row in rows]

    def coverage(self, book_id: str) -> dict[str, int]:
        with self._connect() as db:
            rows = db.execute("""SELECT status, COUNT(*) AS count FROM intake_chapters
                WHERE book_id = ? GROUP BY status""", (book_id,)).fetchall()
        result = {status.value: 0 for status in IntakeStatus}
        result.update({row["status"]: row["count"] for row in rows})
        result["total"] = sum(result.values())
        return result
