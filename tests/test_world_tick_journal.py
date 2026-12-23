import sqlite3

import pytest

from project_system.world_tick_journal import WorldTickJournal, WorldTickJournalError


def commit(journal, tick=0, *, world_id="forest", value=1):
    request = {"world_id": world_id, "tick": tick, "action": "advance"}
    report = {"tick": tick, "quiet": True, "decisions": []}
    state = {"tick": tick, "food": value}
    return journal.commit(world_id, tick, request, report, state)


def test_commit_is_atomic_ordered_and_hash_chained(tmp_path):
    journal = WorldTickJournal(tmp_path / "world.sqlite")

    first = commit(journal, 0, value=10)
    second = commit(journal, 1, value=8)

    assert first["previous_hash"] == "GENESIS"
    assert second["previous_hash"] == first["event_hash"]
    assert journal.load_state("forest") == {"food": 8, "tick": 1}
    assert [event["tick"] for event in journal.list_events("forest")] == [0, 1]
    assert journal.verify("forest")


def test_identical_retry_is_idempotent_and_conflicting_retry_is_rejected(tmp_path):
    journal = WorldTickJournal(tmp_path / "world.sqlite")
    original = commit(journal)

    retried = commit(journal)

    assert retried["replayed"] is True
    assert retried["event_hash"] == original["event_hash"]
    assert len(journal.list_events("forest")) == 1
    with pytest.raises(WorldTickJournalError, match="different request"):
        commit(journal, value=99)


def test_ticks_must_be_contiguous_and_report_must_match_tick(tmp_path):
    journal = WorldTickJournal(tmp_path / "world.sqlite")

    with pytest.raises(WorldTickJournalError, match="Expected next tick 0"):
        commit(journal, 1)
    with pytest.raises(WorldTickJournalError, match="Report tick"):
        journal.commit("forest", 0, {"tick": 0}, {"tick": 1}, {"tick": 0})

    assert journal.load_state("forest") is None
    assert journal.list_events("forest") == []


def test_world_histories_are_isolated(tmp_path):
    journal = WorldTickJournal(tmp_path / "world.sqlite")

    commit(journal, world_id="forest", value=10)
    commit(journal, world_id="village", value=20)

    assert journal.load_state("forest") == {"food": 10, "tick": 0}
    assert journal.load_state("village") == {"food": 20, "tick": 0}
    assert journal.verify("forest")
    assert journal.verify("village")


def test_tampered_event_fails_hash_verification(tmp_path):
    path = tmp_path / "world.sqlite"
    journal = WorldTickJournal(path)
    commit(journal)

    with sqlite3.connect(path) as db:
        db.execute(
            "UPDATE world_tick_events SET report_json = ? WHERE world_id = ? AND tick = 0",
            ('{"decisions":["forged"],"quiet":true,"tick":0}', "forest"),
        )

    assert not journal.verify("forest")
