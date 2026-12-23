"""SQLite integration tests for the D1 player-action/tick commit guards.

These exercise the same SQL predicates used by the Worker batch against SQLite.
They do not replace a Cloudflare Workers runtime test, but verify the D1-compatible
transaction and conditional-update semantics without credentials or production data.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1] / "cloudflare" / "migrations"
NOW = "2026-12-23T03:00:00.000Z"
LEASE = "2026-12-23T03:05:00.000Z"
WORLD_ID = "123e4567-e89b-42d3-a456-426614174000"
WORKER_ID = "test-worker"


@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    for migration in ("0004_world_ticks.sql", "0005_world_authoring.sql", "0006_player_action_queue.sql"):
        connection.executescript((ROOT / migration).read_text(encoding="utf-8"))
    connection.execute(
        """INSERT INTO system_worlds
           (world_id, owner_id, status, snapshot_json, tick_interval_seconds,
            last_tick, last_event_hash, next_tick_at, lease_owner, lease_until,
            created_at, updated_at)
           VALUES (?, 'owner-a', 'active', '{"schema_version":1,"world_seed":7}',
                   3600, -1, 'GENESIS', ?, ?, ?, ?, ?)""",
        (WORLD_ID, NOW, WORKER_ID, LEASE, NOW, NOW),
    )
    yield connection
    connection.close()


def add_action(connection, action_id, key, *, owner="owner-a", world=WORLD_ID,
               expires=LEASE, tags='{"tags":["player:observed"]}'):
    connection.execute(
        """INSERT INTO system_world_actions
           (action_id, world_id, owner_id, idempotency_key, payload_json,
            status, created_at, expires_at)
           VALUES (?, ?, ?, ?, ?, 'queued', ?, ?)""",
        (action_id, world, owner, key, tags, NOW, expires),
    )


def commit_like_worker(connection, action_ids, *, commit_time=NOW):
    """Run the Worker batch SQL in one SQLite transaction and report row counts."""
    tick = 0
    request_hash = "request-hash"
    state_hash = "state-hash"
    event_hash = "event-hash"
    previous_hash = "GENESIS"
    worker_id = WORKER_ID
    placeholders = ",".join("?" for _ in action_ids)
    counts = []

    with connection:
        event = connection.execute(
            """INSERT INTO system_world_tick_events
               (world_id, tick, request_hash, report_json, state_hash,
                previous_hash, event_hash, created_at)
               SELECT ?, ?, ?, '{"tick":0}', ?, ?, ?, ?
               WHERE EXISTS (
                 SELECT 1 FROM system_worlds
                 WHERE world_id = ? AND status = 'active' AND last_tick = ?
                   AND lease_owner = ? AND lease_until > ?
               )""",
            (WORLD_ID, tick, request_hash, state_hash, previous_hash, event_hash,
             commit_time, WORLD_ID, tick - 1, worker_id, commit_time),
        )
        counts.append(event.rowcount)

        action_set_guard = (
            "AND (SELECT COUNT(*) FROM system_world_actions WHERE world_id = ? "
            f"AND action_id IN ({placeholders}) AND expires_at > ? "
            "AND (status = 'queued' OR (status = 'consumed' AND consumed_tick = ?))) = ?"
        ) if action_ids else ""
        for action_id in action_ids:
            sql = (
                "UPDATE system_world_actions SET status = 'consumed', consumed_tick = ?, consumed_at = ? "
                "WHERE world_id = ? AND action_id = ? AND status = 'queued' AND expires_at > ? "
                "AND EXISTS (SELECT 1 FROM system_worlds WHERE world_id = ? AND status = 'active' "
                "AND last_tick = ? AND lease_owner = ? AND lease_until > ?) "
                + action_set_guard
            )
            params = [tick, commit_time, WORLD_ID, action_id, commit_time,
                      WORLD_ID, tick - 1, worker_id, commit_time]
            if action_ids:
                params.extend([WORLD_ID, *action_ids, commit_time, tick, len(action_ids)])
            result = connection.execute(sql, params)
            counts.append(result.rowcount)

        consumed_guard = (
            f"AND (SELECT COUNT(*) FROM system_world_actions WHERE world_id = ? "
            f"AND status = 'consumed' AND consumed_tick = ? AND action_id IN ({placeholders})) = ?"
        ) if action_ids else ""
        sql = (
            "UPDATE system_worlds SET last_tick = ?, last_event_hash = ?, lease_owner = NULL, "
            "lease_until = NULL, updated_at = ? WHERE world_id = ? AND status = 'active' "
            "AND last_tick = ? AND lease_owner = ? AND lease_until > ? "
            "AND EXISTS (SELECT 1 FROM system_world_tick_events WHERE world_id = ? "
            "AND tick = ? AND event_hash = ?) " + consumed_guard
        )
        params = [tick, event_hash, commit_time, WORLD_ID, tick - 1, worker_id,
                  commit_time, WORLD_ID, tick, event_hash]
        if action_ids:
            params.extend([WORLD_ID, tick, *action_ids, len(action_ids)])
        world_update = connection.execute(sql, params)
        counts.append(world_update.rowcount)

        cleanup = connection.execute(
            """DELETE FROM system_world_tick_events WHERE world_id = ? AND tick = ?
               AND NOT EXISTS (SELECT 1 FROM system_worlds
                 WHERE world_id = ? AND last_tick = ? AND last_event_hash = ?)""",
            (WORLD_ID, tick, WORLD_ID, tick, event_hash),
        )
        counts.append(cleanup.rowcount)

    return counts


def action_states(connection):
    return connection.execute(
        "SELECT action_id, status, consumed_tick FROM system_world_actions ORDER BY sequence"
    ).fetchall()


def test_lease_loss_before_batch_leaves_all_actions_queued(db):
    ids = ["123e4567-e89b-42d3-a456-426614174001",
           "123e4567-e89b-42d3-a456-426614174002"]
    for index, action_id in enumerate(ids):
        add_action(db, action_id, f"key-{index}")
    db.execute("UPDATE system_worlds SET lease_until = ?", ("2026-12-23T02:59:59.000Z",))

    counts = commit_like_worker(db, ids)

    assert counts[0] == 0  # guarded event insert
    assert counts[1:3] == [0, 0]  # every action update checks the current lease
    assert counts[3] == 0  # world snapshot did not advance
    assert counts[4] == 0  # no event to clean up
    assert [row[1] for row in action_states(db)] == ["queued", "queued"]
    assert db.execute("SELECT last_tick FROM system_worlds").fetchone()[0] == -1


def test_one_stale_action_prevents_partial_consumption(db):
    first = "123e4567-e89b-42d3-a456-426614174001"
    second = "123e4567-e89b-42d3-a456-426614174002"
    add_action(db, first, "first")
    add_action(db, second, "second")
    db.execute(
        "UPDATE system_world_actions SET status = 'expired' WHERE action_id = ?", (second,)
    )

    counts = commit_like_worker(db, [first, second])

    assert counts[0] == 1  # temporary event is inserted
    assert counts[1:3] == [0, 0]  # set-wide guard blocks every action update
    assert counts[3] == 0  # world cannot advance without all actions
    assert counts[4] == 1  # temporary event is removed
    assert action_states(db) == [(first, "queued", None), (second, "expired", None)]
    assert db.execute("SELECT COUNT(*) FROM system_world_tick_events").fetchone()[0] == 0
    assert db.execute("SELECT last_tick FROM system_worlds").fetchone()[0] == -1


def test_valid_batch_consumes_all_actions_and_advances_tick_once(db):
    ids = ["123e4567-e89b-42d3-a456-426614174001",
           "123e4567-e89b-42d3-a456-426614174002"]
    for index, action_id in enumerate(ids):
        add_action(db, action_id, f"key-{index}")

    counts = commit_like_worker(db, ids)

    assert counts == [1, 1, 1, 1, 0]
    assert [(row[1], row[2]) for row in action_states(db)] == [
        ("consumed", 0), ("consumed", 0)
    ]
    assert db.execute("SELECT last_tick FROM system_worlds").fetchone()[0] == 0
    assert db.execute("SELECT COUNT(*) FROM system_world_tick_events").fetchone()[0] == 1


def test_owner_scoped_action_lookup_does_not_leak_other_owners(db):
    other_world = "123e4567-e89b-42d3-a456-426614174099"
    db.execute(
        """INSERT INTO system_worlds
           (world_id, owner_id, status, snapshot_json, tick_interval_seconds,
            last_tick, last_event_hash, next_tick_at, created_at, updated_at)
           VALUES (?, 'owner-b', 'paused', '{"schema_version":1}', 3600,
                   -1, 'GENESIS', ?, ?, ?)""",
        (other_world, NOW, NOW, NOW),
    )
    add_action(db, "123e4567-e89b-42d3-a456-426614174001", "a-key")
    add_action(db, "123e4567-e89b-42d3-a456-426614174002", "b-key",
               owner="owner-b", world=other_world)

    rows = db.execute(
        "SELECT action_id FROM system_world_actions WHERE owner_id = ? AND world_id = ?",
        ("owner-a", WORLD_ID),
    ).fetchall()

    assert rows == [("123e4567-e89b-42d3-a456-426614174001",)]
