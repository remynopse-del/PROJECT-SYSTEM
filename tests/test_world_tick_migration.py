import sqlite3
from pathlib import Path

import pytest


MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "cloudflare"
    / "migrations"
    / "0004_world_ticks.sql"
)


@pytest.fixture
def database():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(MIGRATION.read_text(encoding="utf-8"))
    yield connection
    connection.close()


def insert_world(database, world_id="world-1", **overrides):
    values = {
        "world_id": world_id,
        "owner_id": "owner-1",
        "status": "paused",
        "snapshot_json": '{"schema_version":1,"tick":-1}',
        "tick_interval_seconds": 3600,
        "last_tick": -1,
        "last_event_hash": "GENESIS",
        "next_tick_at": "2026-12-23T01:00:00Z",
        "created_at": "2026-12-23T00:00:00Z",
        "updated_at": "2026-12-23T00:00:00Z",
    }
    values.update(overrides)
    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)
    database.execute(
        f"INSERT INTO system_worlds ({columns}) VALUES ({placeholders})",
        tuple(values.values()),
    )


def test_migration_creates_world_and_tick_event_tables(database):
    insert_world(database)
    database.execute(
        """INSERT INTO system_world_tick_events
           (world_id, tick, request_hash, report_json, state_hash,
            previous_hash, event_hash, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        ("world-1", 0, "request", '{"tick":0}', "state", "GENESIS", "event",
         "2026-12-23T01:00:00Z"),
    )

    assert database.execute(
        "SELECT world_id, last_tick FROM system_worlds"
    ).fetchone() == ("world-1", -1)
    assert database.execute(
        "SELECT tick, report_json FROM system_world_tick_events"
    ).fetchone() == (0, '{"tick":0}')


def test_world_constraints_reject_bad_status_interval_and_json(database):
    with pytest.raises(sqlite3.IntegrityError):
        insert_world(database, status="running")
    with pytest.raises(sqlite3.IntegrityError):
        insert_world(database, tick_interval_seconds=299)
    with pytest.raises(sqlite3.IntegrityError):
        insert_world(database, snapshot_json="not-json")


def test_owner_world_limit_is_enforced_by_database_trigger(database):
    insert_world(database, "world-1")
    insert_world(database, "world-2")
    insert_world(database, "world-3")
    with pytest.raises(sqlite3.IntegrityError, match="world limit reached"):
        insert_world(database, "world-4")


def test_event_constraints_reject_bad_json_and_duplicate_ticks(database):
    insert_world(database)
    statement = """INSERT INTO system_world_tick_events
        (world_id, tick, request_hash, report_json, state_hash,
         previous_hash, event_hash, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
    values = ("world-1", 0, "request", '{"tick":0}', "state", "GENESIS", "event", "now")
    database.execute(statement, values)

    with pytest.raises(sqlite3.IntegrityError):
        database.execute(statement, values)
    with pytest.raises(sqlite3.IntegrityError):
        database.execute(
            statement,
            ("world-1", 1, "request", "not-json", "state", "event", "event-2", "now"),
        )


def test_deleting_world_cascades_tick_history(database):
    insert_world(database)
    database.execute(
        """INSERT INTO system_world_tick_events
           (world_id, tick, request_hash, report_json, state_hash,
            previous_hash, event_hash, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        ("world-1", 0, "request", '{"tick":0}', "state", "GENESIS", "event", "now"),
    )
    database.execute("DELETE FROM system_worlds WHERE world_id = ?", ("world-1",))

    assert database.execute("SELECT COUNT(*) FROM system_world_tick_events").fetchone()[0] == 0
