import pytest

from project_system.world_tick import WorldTickRequest
from project_system.world_tick_journal import WorldTickJournal
from project_system.world_tick_runtime import WorldTickRuntime


def make_request(tick):
    return WorldTickRequest(
        world_seed=41,
        tick=tick,
        hour=8,
        location="Northern Forest",
        recent_encounters={},
    )


def initial_state():
    return {
        "world_id": "forest",
        "world_seed": 41,
        "tick": -1,
        "habitats": [],
        "recent_encounters": {},
        "player": {"level": 1},
    }


def test_runtime_advances_and_persists_sequential_ticks(tmp_path):
    journal = WorldTickJournal(tmp_path / "world.sqlite")
    runtime = WorldTickRuntime(journal)
    original = initial_state()

    first = runtime.advance("forest", make_request(0), original)
    second = runtime.advance("forest", make_request(1), first.state)

    assert first.report.tick == 0
    assert first.state["tick"] == 0
    assert second.state["tick"] == 1
    assert second.state["player"] == {"level": 1}
    assert journal.load_state("forest") == second.state
    assert [event["tick"] for event in journal.list_events("forest")] == [0, 1]
    assert journal.verify("forest")
    assert original["tick"] == -1


def test_runtime_retry_is_idempotent_when_given_same_pre_tick_state(tmp_path):
    journal = WorldTickJournal(tmp_path / "world.sqlite")
    runtime = WorldTickRuntime(journal)
    state = initial_state()

    first = runtime.advance("forest", make_request(0), state)
    retried = runtime.advance("forest", make_request(0), state)

    assert retried.commit["replayed"] is True
    assert retried.commit["event_hash"] == first.commit["event_hash"]
    assert journal.load_state("forest") == first.state
    assert len(journal.list_events("forest")) == 1


def test_runtime_rejects_wrong_tick_world_or_seed(tmp_path):
    runtime = WorldTickRuntime(WorldTickJournal(tmp_path / "world.sqlite"))

    with pytest.raises(ValueError, match="exactly one greater"):
        runtime.advance("forest", make_request(2), initial_state())

    wrong_world = {**initial_state(), "world_id": "village"}
    with pytest.raises(ValueError, match="World state ID"):
        runtime.advance("forest", make_request(0), wrong_world)

    wrong_seed = {**initial_state(), "world_seed": 99}
    with pytest.raises(ValueError, match="seed"):
        runtime.advance("forest", make_request(0), wrong_seed)

    wrong_version = {**initial_state(), "schema_version": 2}
    with pytest.raises(ValueError, match="schema version"):
        runtime.advance("forest", make_request(0), wrong_version)
