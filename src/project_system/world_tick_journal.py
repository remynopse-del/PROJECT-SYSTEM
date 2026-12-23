"""Atomic SQLite journal for deterministic world-tick results.

The journal is deliberately independent of the simulation engine: callers
serialize their validated tick request, report, and complete next-state
snapshot to JSON-compatible mappings before committing them together.
"""
from __future__ import annotations

import hashlib
from contextlib import closing
import json
import sqlite3
from pathlib import Path
from typing import Any, Mapping


class WorldTickJournalError(ValueError):
    """A world tick cannot be committed or its history is inconsistent."""


class WorldTickJournal:
    """Persist one ordered, idempotent, hash-chained event stream per world."""

    def __init__(self, database: str | Path) -> None:
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self._initialise()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    @staticmethod
    def _canonical(value: Any) -> str:
        try:
            return json.dumps(
                value, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False,
            )
        except (TypeError, ValueError) as exc:
            raise WorldTickJournalError("Tick data must be finite JSON-compatible values") from exc

    @staticmethod
    def _hash(value: Any) -> str:
        encoded = WorldTickJournal._canonical(value).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def _initialise(self) -> None:
        with closing(self._connect()) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS world_tick_events (
                    world_id TEXT NOT NULL,
                    tick INTEGER NOT NULL CHECK (tick >= 0),
                    request_hash TEXT NOT NULL,
                    report_json TEXT NOT NULL CHECK (json_valid(report_json)),
                    state_json TEXT NOT NULL CHECK (json_valid(state_json)),
                    previous_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL,
                    PRIMARY KEY (world_id, tick)
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS world_tick_heads (
                    world_id TEXT PRIMARY KEY,
                    last_tick INTEGER NOT NULL CHECK (last_tick >= 0),
                    event_hash TEXT NOT NULL,
                    state_json TEXT NOT NULL CHECK (json_valid(state_json))
                )
            """)

    def commit(
        self,
        world_id: str,
        tick: int,
        request: Mapping[str, Any],
        report: Mapping[str, Any],
        state: Mapping[str, Any],
    ) -> dict[str, Any]:
        """Atomically append a tick and replace its world snapshot.

        Ticks begin at zero and must be contiguous. Retrying an identical
        commit is safe; reusing a tick with different content is a conflict.
        """
        if not isinstance(world_id, str) or not world_id.strip():
            raise WorldTickJournalError("World ID must be a non-empty string")
        if isinstance(tick, bool) or not isinstance(tick, int) or tick < 0:
            raise WorldTickJournalError("Tick must be a non-negative integer")
        if not all(isinstance(item, Mapping) for item in (request, report, state)):
            raise WorldTickJournalError("Request, report, and state must be mappings")
        if report.get("tick") != tick:
            raise WorldTickJournalError("Report tick must match the committed tick")

        request_hash = self._hash(request)
        report_json = self._canonical(report)
        state_json = self._canonical(state)

        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                existing = db.execute(
                    """SELECT request_hash, report_json, state_json, previous_hash, event_hash
                       FROM world_tick_events WHERE world_id = ? AND tick = ?""",
                    (world_id, tick),
                ).fetchone()
                if existing is not None:
                    if (existing["request_hash"], existing["report_json"], existing["state_json"]) != (
                        request_hash, report_json, state_json
                    ):
                        raise WorldTickJournalError(
                            "Tick already exists with different request, report, or state"
                        )
                    db.execute("COMMIT")
                    return {
                        "world_id": world_id, "tick": tick,
                        "request_hash": request_hash,
                        "previous_hash": existing["previous_hash"],
                        "event_hash": existing["event_hash"],
                        "report": json.loads(report_json),
                        "state": json.loads(state_json),
                        "replayed": True,
                    }

                head = db.execute(
                    "SELECT last_tick, event_hash FROM world_tick_heads WHERE world_id = ?",
                    (world_id,),
                ).fetchone()
                expected_tick = 0 if head is None else int(head["last_tick"]) + 1
                if tick != expected_tick:
                    raise WorldTickJournalError(
                        f"Expected next tick {expected_tick}; received {tick}"
                    )
                previous_hash = "GENESIS" if head is None else str(head["event_hash"])
                unsigned = {
                    "world_id": world_id,
                    "tick": tick,
                    "request_hash": request_hash,
                    "report": json.loads(report_json),
                    "state": json.loads(state_json),
                    "previous_hash": previous_hash,
                }
                event_hash = self._hash(unsigned)
                db.execute(
                    """INSERT INTO world_tick_events
                       (world_id, tick, request_hash, report_json, state_json,
                        previous_hash, event_hash)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (world_id, tick, request_hash, report_json, state_json,
                     previous_hash, event_hash),
                )
                db.execute(
                    """INSERT INTO world_tick_heads (world_id, last_tick, event_hash, state_json)
                       VALUES (?, ?, ?, ?)
                       ON CONFLICT(world_id) DO UPDATE SET
                         last_tick = excluded.last_tick,
                         event_hash = excluded.event_hash,
                         state_json = excluded.state_json""",
                    (world_id, tick, event_hash, state_json),
                )
                db.execute("COMMIT")
            except Exception:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise

        return {
            "world_id": world_id, "tick": tick, "request_hash": request_hash,
            "previous_hash": previous_hash, "event_hash": event_hash,
            "report": json.loads(report_json), "state": json.loads(state_json),
            "replayed": False,
        }

    def load_state(self, world_id: str) -> dict[str, Any] | None:
        """Return the latest committed snapshot, or None for a new world."""
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT state_json FROM world_tick_heads WHERE world_id = ?",
                (world_id,),
            ).fetchone()
        return None if row is None else json.loads(row["state_json"])

    def list_events(
        self, world_id: str, *, after_tick: int = -1, limit: int = 100
    ) -> list[dict[str, Any]]:
        if after_tick < -1 or not 1 <= limit <= 1000:
            raise WorldTickJournalError("Event cursor or page size is invalid")
        with closing(self._connect()) as db:
            rows = db.execute(
                """SELECT tick, request_hash, report_json, state_json,
                          previous_hash, event_hash
                   FROM world_tick_events WHERE world_id = ? AND tick > ?
                   ORDER BY tick LIMIT ?""",
                (world_id, after_tick, limit),
            ).fetchall()
        return [{
            "tick": row["tick"], "request_hash": row["request_hash"],
            "report": json.loads(row["report_json"]),
            "state": json.loads(row["state_json"]),
            "previous_hash": row["previous_hash"], "event_hash": row["event_hash"],
        } for row in rows]

    def verify(self, world_id: str) -> bool:
        """Verify contiguous ticks, every event hash, and the latest state pointer."""
        previous_hash = "GENESIS"
        expected_tick = 0
        latest_state_json: str | None = None
        while True:
            events = self.list_events(world_id, after_tick=expected_tick - 1, limit=1000)
            for event in events:
                if event["tick"] != expected_tick or event["previous_hash"] != previous_hash:
                    return False
                unsigned = {
                    "world_id": world_id,
                    "tick": event["tick"],
                    "request_hash": event["request_hash"],
                    "report": event["report"],
                    "state": event["state"],
                    "previous_hash": event["previous_hash"],
                }
                calculated = self._hash(unsigned)
                if calculated != event["event_hash"]:
                    return False
                previous_hash = calculated
                latest_state_json = self._canonical(event["state"])
                expected_tick += 1
            if len(events) < 1000:
                break

        with closing(self._connect()) as db:
            head = db.execute(
                "SELECT last_tick, event_hash, state_json FROM world_tick_heads WHERE world_id = ?",
                (world_id,),
            ).fetchone()
        if expected_tick == 0:
            return head is None
        return bool(
            head is not None
            and head["last_tick"] == expected_tick - 1
            and head["event_hash"] == previous_hash
            and head["state_json"] == latest_state_json
        )
