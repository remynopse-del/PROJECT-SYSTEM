import sqlite3
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "cloudflare" / "migrations"


@pytest.fixture
def database():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript((MIGRATIONS / "0004_world_ticks.sql").read_text(encoding="utf-8"))
    connection.executescript((MIGRATIONS / "0005_world_authoring.sql").read_text(encoding="utf-8"))
    yield connection
    connection.close()


def insert_world(database):
    database.execute(
        """INSERT INTO system_worlds
           (world_id, owner_id, status, snapshot_json, tick_interval_seconds,
            last_tick, last_event_hash, next_tick_at, created_at, updated_at)
           VALUES (?, ?, 'paused', ?, 3600, -1, 'GENESIS', ?, ?, ?)""",
        ("world-1", "owner-1", '{"schema_version":1}', "2026-12-23T01:00:00Z",
         "2026-12-23T00:00:00Z", "2026-12-23T00:00:00Z"),
    )


def test_revision_defaults_to_zero_for_existing_worlds(database):
    insert_world(database)
    assert database.execute(
        "SELECT snapshot_revision FROM system_worlds WHERE world_id = 'world-1'"
    ).fetchone() == (0,)


def test_revision_can_increment_and_rejects_negative_values(database):
    insert_world(database)
    database.execute(
        "UPDATE system_worlds SET snapshot_revision = snapshot_revision + 1 WHERE world_id = 'world-1'"
    )
    assert database.execute(
        "SELECT snapshot_revision FROM system_worlds WHERE world_id = 'world-1'"
    ).fetchone() == (1,)
    with pytest.raises(sqlite3.IntegrityError):
        database.execute(
            "UPDATE system_worlds SET snapshot_revision = -1 WHERE world_id = 'world-1'"
        )


def test_revision_migration_preserves_existing_world_and_event_tables(database):
    insert_world(database)
    assert database.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'system_world_tick_events'"
    ).fetchone() == (1,)
    assert database.execute(
        "SELECT world_id, status, last_tick FROM system_worlds"
    ).fetchone() == ("world-1", "paused", -1)
