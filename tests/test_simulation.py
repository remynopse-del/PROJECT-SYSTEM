import json
import pytest
from project_system.simulation import Ruleset, SimulationError, WorldSimulation


def make_world(seed=42):
    world = WorldSimulation.create("test-world", seed, Ruleset(attribute_max=200))
    world.add_entity("hero", {"strength": 10, "vitality": 20})
    return world


def test_same_seed_and_actions_produce_same_events():
    left, right = make_world(123), make_world(123)
    for world in (left, right):
        world.act("hero", "skill_check", difficulty=55)
        world.act("hero", "adjust_attribute", attribute="strength", delta=3)
    assert [e.to_dict() for e in left.events] == [e.to_dict() for e in right.events]
    assert left.state.to_dict() == right.state.to_dict()


def test_replay_reconstructs_exact_state_and_history():
    world = make_world()
    world.act("hero", "skill_check", difficulty=50)
    world.act("hero", "adjust_attribute", attribute="strength", delta=5)
    replayed = world.replay()
    assert replayed.state.to_dict() == world.state.to_dict()
    assert [e.to_dict() for e in replayed.events] == [e.to_dict() for e in world.events]


def test_save_load_round_trip(tmp_path):
    world = make_world(987)
    world.act("hero", "skill_check", difficulty=70)
    world.act("hero", "adjust_attribute", attribute="vitality", delta=-2)
    save = tmp_path / "world.json"
    world.save(save)
    loaded = WorldSimulation.load(save)
    assert loaded.state.to_dict() == world.state.to_dict()
    assert [e.to_dict() for e in loaded.events] == [e.to_dict() for e in world.events]


def test_tampered_event_is_rejected(tmp_path):
    world = make_world()
    world.act("hero", "adjust_attribute", attribute="strength", delta=1)
    save = tmp_path / "world.json"
    world.save(save)
    payload = json.loads(save.read_text())
    payload["events"][0]["outcome"]["after"] = 999
    save.write_text(json.dumps(payload))
    with pytest.raises(SimulationError):
        WorldSimulation.load(save)


def test_attribute_bounds_and_invalid_actions_are_rejected():
    world = make_world()
    with pytest.raises(SimulationError):
        world.act("hero", "adjust_attribute", attribute="strength", delta=500)
    with pytest.raises(SimulationError):
        world.act("hero", "unknown_action")


def test_ruleset_version_must_match_state():
    world = WorldSimulation.create("world", 1)
    with pytest.raises(SimulationError):
        WorldSimulation(world.state, Ruleset(version=2))


def test_loaded_world_continues_same_random_sequence(tmp_path):
    original = make_world(77)
    original.act("hero", "skill_check", difficulty=50)
    save = tmp_path / "world.json"
    original.save(save)
    loaded = WorldSimulation.load(save)
    original_next = original.act("hero", "skill_check", difficulty=50)
    loaded_next = loaded.act("hero", "skill_check", difficulty=50)
    assert original_next.to_dict() == loaded_next.to_dict()


def test_replay_rejects_seed_inconsistent_random_roll():
    world = make_world(5)
    world.act("hero", "skill_check", difficulty=50)
    event = world.events[0]
    from dataclasses import replace
    from project_system.simulation import _digest
    changed_outcome = {**event.outcome, "roll": 99, "success": True}
    unsigned = {**event.unsigned_dict(), "outcome": changed_outcome}
    forged = replace(event, outcome=changed_outcome, event_hash=_digest(unsigned))
    world.events[0] = forged
    with pytest.raises(SimulationError):
        world.replay()


def test_save_creates_requested_parent_directory(tmp_path):
    world = make_world()
    save = tmp_path / "nested" / "campaign" / "world.json"
    world.save(save)
    assert save.exists()
    assert WorldSimulation.load(save).state.to_dict() == world.state.to_dict()
