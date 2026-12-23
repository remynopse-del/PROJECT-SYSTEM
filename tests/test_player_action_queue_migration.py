import sqlite3
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1] / "cloudflare" / "migrations"


@pytest.fixture
def database():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript((ROOT / "0004_world_ticks.sql").read_text(encoding="utf-8"))
    connection.executescript((ROOT / "0006_player_action_queue.sql").read_text(encoding="utf-8"))
    connection.execute(
        """INSERT INTO system_worlds
           (world_id, owner_id, status, snapshot_json, tick_interval_seconds,
            last_tick, last_event_hash, next_tick_at, created_at, updated_at)
           VALUES ('world-1', 'owner-1', 'paused', '{"schema_version":1}', 3600,
                   -1, 'GENESIS', '2026-12-23T01:00:00Z',
                   '2026-12-23T00:00:00Z', '2026-12-23T00:00:00Z')"""
    )
    yield connection
    connection.close()


def add_action(db, action_id, key, owner="owner-1", world="world-1", tags='{"tags":["player:looked"]}'):
    db.execute(
        """INSERT INTO system_world_actions
           (action_id, world_id, owner_id, idempotency_key, payload_json,
            status, created_at, expires_at)
           VALUES (?, ?, ?, ?, ?, 'queued', '2026-12-23T00:00:00Z',
                   '2026-12-30T00:00:00Z')""",
        (action_id, world, owner, key, tags),
    )


def test_action_rows_are_persisted_in_fifo_order(database):
    add_action(database, "action-1", "key-1")
    add_action(database, "action-2", "key-2")
    rows = database.execute(
        "SELECT action_id, sequence FROM system_world_actions ORDER BY sequence"
    ).fetchall()
    assert [row[0] for row in rows] == ["action-1", "action-2"]
    assert rows[0][1] < rows[1][1]


def test_idempotency_key_is_unique_per_owner_and_world(database):
    add_action(database, "action-1", "same-key")
    with pytest.raises(sqlite3.IntegrityError):
        add_action(database, "action-2", "same-key")


def test_world_and_owner_queue_caps_are_database_enforced(database):
    for index in range(20):
        add_action(database, f"action-{index}", f"key-{index}")
    with pytest.raises(sqlite3.IntegrityError, match="queued action limit"):
        add_action(database, "action-over", "key-over")


def test_consumed_action_requires_tick_and_timestamp(database):
    with pytest.raises(sqlite3.IntegrityError):
        database.execute(
            """INSERT INTO system_world_actions
               (action_id, world_id, owner_id, idempotency_key, payload_json,
                status, created_at, expires_at)
               VALUES ('bad', 'world-1', 'owner-1', 'bad', '{"tags":["x"]}',
                       'consumed', 'now', 'later')"""
        )


def test_world_delete_cascades_action_history(database):
    add_action(database, "action-1", "key-1")
    database.execute("DELETE FROM system_worlds WHERE world_id = 'world-1'")
    assert database.execute("SELECT COUNT(*) FROM system_world_actions").fetchone()[0] == 0
