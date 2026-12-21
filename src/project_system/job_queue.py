"""Durable, provider-neutral job queue backed by SQLite.

The SQLite adapter is intended for local development and contract testing.
Cloud adapters must preserve the same lease, idempotency and retry semantics.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping
from uuid import uuid4


ACTIVE_STATUSES = ("queued", "running")
TERMINAL_STATUSES = ("completed", "dead_letter", "cancelled")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def _json(value: Mapping[str, Any] | None) -> str:
    return json.dumps(dict(value or {}), sort_keys=True, separators=(",", ":"), allow_nan=False)


@dataclass(frozen=True, slots=True)
class Job:
    """A durable job record returned by the queue."""

    job_id: str
    idempotency_key: str
    job_type: str
    payload: dict[str, Any]
    status: str
    attempt_count: int
    max_attempts: int
    created_at: str
    updated_at: str
    lease_owner: str | None
    lease_until: str | None
    result: dict[str, Any] | None
    last_error: str | None


class SQLiteJobQueue:
    """SQLite implementation of a lease-based, idempotent job queue."""

    def __init__(self, database: str | Path) -> None:
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self.initialise()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=30)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA busy_timeout = 30000")
        return db

    def initialise(self) -> None:
        with self._connect() as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS system_jobs (
                    job_id TEXT PRIMARY KEY,
                    idempotency_key TEXT NOT NULL UNIQUE,
                    job_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (
                        status IN ('queued', 'running', 'completed', 'dead_letter', 'cancelled')
                    ),
                    attempt_count INTEGER NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
                    max_attempts INTEGER NOT NULL CHECK (max_attempts >= 1),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    lease_owner TEXT,
                    lease_until TEXT,
                    result_json TEXT,
                    last_error TEXT
                )"""
            )
            db.execute(
                """CREATE INDEX IF NOT EXISTS system_jobs_claim_idx
                ON system_jobs(status, created_at, lease_until)"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS system_queue_control (
                    singleton_id INTEGER PRIMARY KEY CHECK (singleton_id = 1),
                    paused INTEGER NOT NULL DEFAULT 0 CHECK (paused IN (0, 1)),
                    pause_reason TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                )"""
            )
            db.execute(
                """INSERT OR IGNORE INTO system_queue_control
                (singleton_id, paused, pause_reason, updated_at) VALUES (1, 0, '', ?)""",
                (_stamp(_now()),),
            )

    @staticmethod
    def _job(row: sqlite3.Row) -> Job:
        return Job(
            job_id=row["job_id"],
            idempotency_key=row["idempotency_key"],
            job_type=row["job_type"],
            payload=json.loads(row["payload_json"]),
            status=row["status"],
            attempt_count=row["attempt_count"],
            max_attempts=row["max_attempts"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            lease_owner=row["lease_owner"],
            lease_until=row["lease_until"],
            result=json.loads(row["result_json"]) if row["result_json"] else None,
            last_error=row["last_error"],
        )

    def enqueue(
        self,
        job_type: str,
        payload: Mapping[str, Any],
        idempotency_key: str,
        *,
        max_attempts: int = 3,
    ) -> Job:
        """Add a job, returning the existing record for duplicate idempotency keys."""
        if not isinstance(job_type, str) or not job_type.strip():
            raise ValueError("Job type cannot be empty")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency key cannot be empty")
        if not isinstance(max_attempts, int) or isinstance(max_attempts, bool) or max_attempts < 1:
            raise ValueError("max_attempts must be a positive integer")
        payload_json = _json(payload)
        now = _stamp(_now())
        job_id = str(uuid4())
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                """INSERT OR IGNORE INTO system_jobs (
                    job_id, idempotency_key, job_type, payload_json, status,
                    attempt_count, max_attempts, created_at, updated_at
                ) VALUES (?, ?, ?, ?, 'queued', 0, ?, ?, ?)""",
                (job_id, idempotency_key.strip(), job_type.strip(), payload_json,
                 max_attempts, now, now),
            )
            row = db.execute(
                "SELECT * FROM system_jobs WHERE idempotency_key = ?",
                (idempotency_key.strip(),),
            ).fetchone()
        assert row is not None
        return self._job(row)

    def set_paused(self, paused: bool, reason: str = "") -> None:
        """Persist a global pause, for example after a provider quota is exhausted."""
        if not isinstance(paused, bool):
            raise ValueError("paused must be a boolean")
        if not isinstance(reason, str):
            raise ValueError("pause reason must be a string")
        with self._connect() as db:
            db.execute(
                """UPDATE system_queue_control
                SET paused = ?, pause_reason = ?, updated_at = ?
                WHERE singleton_id = 1""",
                (int(paused), reason.strip() if paused else "", _stamp(_now())),
            )

    def pause_state(self) -> dict[str, Any]:
        """Return the persisted queue pause state."""
        with self._connect() as db:
            row = db.execute(
                "SELECT paused, pause_reason, updated_at FROM system_queue_control WHERE singleton_id = 1"
            ).fetchone()
        assert row is not None
        return {"paused": bool(row["paused"]), "reason": row["pause_reason"], "updated_at": row["updated_at"]}

    def claim(self, worker_id: str, *, lease_seconds: int = 300) -> Job | None:
        """Claim the oldest available job with an expiring worker lease."""
        if not isinstance(worker_id, str) or not worker_id.strip():
            raise ValueError("Worker ID cannot be empty")
        if not isinstance(lease_seconds, int) or isinstance(lease_seconds, bool) or lease_seconds < 1:
            raise ValueError("lease_seconds must be a positive integer")
        now_dt = _now()
        now = _stamp(now_dt)
        lease_until = _stamp(now_dt + timedelta(seconds=lease_seconds))
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            control = db.execute(
                "SELECT paused FROM system_queue_control WHERE singleton_id = 1"
            ).fetchone()
            if control is not None and control["paused"]:
                return None
            db.execute(
                """UPDATE system_jobs SET status = 'dead_letter', lease_owner = NULL,
                lease_until = NULL, updated_at = ?,
                last_error = COALESCE(last_error, 'Lease expired after final attempt')
                WHERE status = 'running' AND lease_until <= ?
                AND attempt_count >= max_attempts""",
                (now, now),
            )
            row = db.execute(
                """SELECT * FROM system_jobs
                WHERE attempt_count < max_attempts AND (
                    status = 'queued' OR (status = 'running' AND lease_until <= ?)
                )
                ORDER BY created_at, job_id LIMIT 1""",
                (now,),
            ).fetchone()
            if row is None:
                return None
            db.execute(
                """UPDATE system_jobs SET status = 'running', attempt_count = attempt_count + 1,
                lease_owner = ?, lease_until = ?, updated_at = ?
                WHERE job_id = ?""",
                (worker_id.strip(), lease_until, now, row["job_id"]),
            )
            claimed = db.execute(
                "SELECT * FROM system_jobs WHERE job_id = ?", (row["job_id"],)
            ).fetchone()
        assert claimed is not None
        return self._job(claimed)

    def heartbeat(self, job_id: str, worker_id: str, *, lease_seconds: int = 300) -> bool:
        """Extend a lease only when the caller still owns an unexpired claim."""
        if lease_seconds < 1:
            raise ValueError("lease_seconds must be positive")
        now_dt = _now()
        with self._connect() as db:
            cursor = db.execute(
                """UPDATE system_jobs SET lease_until = ?, updated_at = ?
                WHERE job_id = ? AND status = 'running' AND lease_owner = ? AND lease_until > ?""",
                (_stamp(now_dt + timedelta(seconds=lease_seconds)), _stamp(now_dt),
                 job_id, worker_id, _stamp(now_dt)),
            )
        return cursor.rowcount == 1

    def complete(self, job_id: str, worker_id: str, result: Mapping[str, Any] | None = None) -> Job:
        """Complete a job if the caller owns its active lease."""
        now = _stamp(_now())
        with self._connect() as db:
            db.execute(
                """UPDATE system_jobs SET status = 'completed', result_json = ?,
                lease_owner = NULL, lease_until = NULL, updated_at = ?
                WHERE job_id = ? AND status = 'running' AND lease_owner = ? AND lease_until > ?""",
                (_json(result), now, job_id, worker_id, now),
            )
            row = db.execute("SELECT * FROM system_jobs WHERE job_id = ?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(f"Unknown job: {job_id}")
        if row["status"] != "completed":
            raise ValueError("Job is not held by this worker or its lease has expired")
        return self._job(row)

    def fail(self, job_id: str, worker_id: str, error: str) -> Job:
        """Release a failed job for retry, or dead-letter it at the retry ceiling."""
        if not isinstance(error, str) or not error.strip():
            raise ValueError("Error description cannot be empty")
        now = _stamp(_now())
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM system_jobs WHERE job_id = ?", (job_id,)).fetchone()
            if row is None:
                raise KeyError(f"Unknown job: {job_id}")
            if row["status"] != "running" or row["lease_owner"] != worker_id or not row["lease_until"] or row["lease_until"] <= now:
                raise ValueError("Job is not held by this worker or its lease has expired")
            status = "dead_letter" if row["attempt_count"] >= row["max_attempts"] else "queued"
            db.execute(
                """UPDATE system_jobs SET status = ?, lease_owner = NULL, lease_until = NULL,
                last_error = ?, updated_at = ? WHERE job_id = ?""",
                (status, error.strip(), now, job_id),
            )
            updated = db.execute("SELECT * FROM system_jobs WHERE job_id = ?", (job_id,)).fetchone()
        assert updated is not None
        return self._job(updated)

    def cancel(self, job_id: str) -> Job:
        """Cancel a queued or running job and invalidate its lease."""
        now = _stamp(_now())
        with self._connect() as db:
            cursor = db.execute(
                """UPDATE system_jobs SET status = 'cancelled', lease_owner = NULL,
                lease_until = NULL, updated_at = ?
                WHERE job_id = ? AND status IN ('queued', 'running')""",
                (now, job_id),
            )
            row = db.execute("SELECT * FROM system_jobs WHERE job_id = ?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(f"Unknown job: {job_id}")
        if cursor.rowcount != 1:
            raise ValueError("Only queued or running jobs can be cancelled")
        return self._job(row)

    def get(self, job_id: str) -> Job:
        """Fetch one job by identifier."""
        with self._connect() as db:
            row = db.execute("SELECT * FROM system_jobs WHERE job_id = ?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(f"Unknown job: {job_id}")
        return self._job(row)

    def list_jobs(self, status: str | None = None, *, limit: int = 100) -> list[Job]:
        """List recent jobs, optionally filtered by status."""
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        if status is not None and status not in (*ACTIVE_STATUSES, *TERMINAL_STATUSES):
            raise ValueError("Unknown job status")
        with self._connect() as db:
            if status is None:
                rows = db.execute(
                    "SELECT * FROM system_jobs ORDER BY created_at DESC, job_id LIMIT ?", (limit,)
                ).fetchall()
            else:
                rows = db.execute(
                    "SELECT * FROM system_jobs WHERE status = ? ORDER BY created_at DESC, job_id LIMIT ?",
                    (status, limit),
                ).fetchall()
        return [self._job(row) for row in rows]
