import pytest
from project_system.npc import (
    NPCContext, NPCDecisionEngine, NPCGoal, NPCMemory, NPCProfile
)


def test_npc_chooses_goal_from_local_context_and_faction_orders():
    profile = NPCProfile("guard-1", "city_guard", faction_id="watch")
    goals = [
        NPCGoal("patrol", "patrol_route", 5, required_tags=("quiet_streets",)),
        NPCGoal("defend_gate", "defend_gate", 10, required_tags=("gate_attack",),
                required_orders=("defend_city",), target="north_gate"),
    ]
    context = NPCContext(12, 22, "North Gate", tags=("gate_attack",),
                         faction_orders=("defend_city",))
    decision = NPCDecisionEngine().decide(profile, context, goals)
    assert decision.goal_id == "defend_gate"
    assert decision.target == "north_gate"


def test_memory_can_inform_npc_goal_selection():
    engine = NPCDecisionEngine()
    profile = NPCProfile("merchant-1", "merchant")
    profile = engine.remember(profile, NPCMemory(4, "rumour", "Bandits seen nearby",
                                                  ("bandit_threat",)))
    goal = NPCGoal("close_shop", "close_shop", 3,
                   required_tags=("bandit_threat",), active_hours=(18, 5))
    context = NPCContext(5, 21, "Market", tags=())
    decision = engine.decide(profile, context, [goal])
    assert decision.goal_id == "close_shop"
    assert any(reason == "memory:bandit_threat" for reason in decision.reasons)


def test_npc_idles_when_no_goal_matches():
    profile = NPCProfile("villager-1", "villager")
    context = NPCContext(1, 12, "Village", tags=("peaceful",))
    decision = NPCDecisionEngine().decide(profile, context, [
        NPCGoal("flee", "flee", 5, required_tags=("dragon_attack",))
    ])
    assert decision.action == "idle"
    assert decision.goal_id is None


def test_forbidden_conditions_override_high_priority_goal():
    profile = NPCProfile("guard-2", "guard")
    context = NPCContext(1, 12, "Gate", tags=("siege", "festival"))
    goal = NPCGoal("celebrate", "celebrate", 100,
                   required_tags=("festival",), forbidden_tags=("siege",))
    assert NPCDecisionEngine().decide(profile, context, [goal]).action == "idle"


def test_memory_is_ordered_and_bounded():
    engine = NPCDecisionEngine()
    profile = NPCProfile("npc-1", "scout")
    profile = engine.remember(profile, NPCMemory(1, "sighting", "Tracks", ("tracks",)))
    profile = engine.remember(profile, NPCMemory(2, "event", "Rain", ("rain",)), max_entries=1)
    assert len(profile.memories) == 1
    assert profile.memories[0].summary == "Rain"
    with pytest.raises(ValueError):
        engine.remember(profile, NPCMemory(0, "old", "Old event"))
