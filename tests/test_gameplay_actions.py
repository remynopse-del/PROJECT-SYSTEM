import pytest
from project_system.simulation import SimulationError, WorldSimulation


def character_world(seed=21):
    world = WorldSimulation.create("gameplay-test", seed)
    world.add_entity("hero", {"strength": 12, "health": 30})
    world.add_entity("goblin", {"health": 15})
    return world


def test_experience_levels_up_and_skill_points_are_separate():
    world = character_world()
    world.act("hero", "grant_xp", amount=150)
    hero = world.state.entities["hero"]
    assert hero["__xp__"] == 150
    assert hero["__xp_unspent__"] == 150
    world.act("hero", "unlock_skill", skill_id="power-strike",
              required_level=2, cost_xp=50)
    hero = world.state.entities["hero"]
    assert world.ruleset.level_for_xp(hero["__xp__"]) == 2
    assert hero["__xp_unspent__"] == 100
    assert hero["__skills__"] == ["power-strike"]


def test_skill_prerequisites_and_duplicate_unlock_are_rejected():
    world = character_world()
    with pytest.raises(SimulationError):
        world.act("hero", "unlock_skill", skill_id="fireball", required_level=2)
    world.act("hero", "grant_xp", amount=200)
    world.act("hero", "unlock_skill", skill_id="fireball", required_level=2)
    with pytest.raises(SimulationError):
        world.act("hero", "unlock_skill", skill_id="fireball", required_level=2)


def test_inventory_stack_limits_and_removal():
    world = character_world()
    world.act("hero", "inventory_change", item_id="health-potion", delta=3, max_stack=5)
    assert world.state.entities["hero"]["__inventory__"]["health-potion"] == 3
    world.act("hero", "inventory_change", item_id="health-potion", delta=-3, max_stack=5)
    assert "health-potion" not in world.state.entities["hero"]["__inventory__"]
    with pytest.raises(SimulationError):
        world.act("hero", "inventory_change", item_id="health-potion", delta=-1)


def test_quest_status_must_follow_valid_transitions():
    world = character_world()
    with pytest.raises(SimulationError):
        world.act("hero", "quest_transition", quest_id="first-hunt", status="completed")
    world.act("hero", "quest_transition", quest_id="first-hunt", status="available")
    world.act("hero", "quest_transition", quest_id="first-hunt", status="active")
    world.act("hero", "quest_transition", quest_id="first-hunt", status="completed")
    assert world.state.entities["hero"]["__quests__"]["first-hunt"] == "completed"


def test_combat_is_seeded_and_replayable(tmp_path):
    first, second = character_world(44), character_world(44)
    event_a = first.act("hero", "combat_attack", target_id="goblin", power=6, defense=8)
    event_b = second.act("hero", "combat_attack", target_id="goblin", power=6, defense=8)
    assert event_a.to_dict() == event_b.to_dict()
    assert first.replay().state.to_dict() == first.state.to_dict()
    save = tmp_path / "combat" / "world.json"
    first.save(save)
    restored = WorldSimulation.load(save)
    assert restored.state.to_dict() == first.state.to_dict()
    assert restored.act("hero", "combat_attack", target_id="goblin",
                        power=6, defense=8).to_dict() == first.act(
                            "hero", "combat_attack", target_id="goblin",
                            power=6, defense=8).to_dict()


def test_user_attributes_cannot_overwrite_internal_game_state():
    world = WorldSimulation.create("reserved-keys", 1)
    with pytest.raises(SimulationError):
        world.add_entity("hero", {"__xp__": 999})
