import json

import pytest

from project_system.ecology import HabitatState, SpeciesPopulation
from project_system.encounters import EncounterPattern
from project_system.npc import NPCContext, NPCGoal, NPCMemory, NPCProfile
from project_system.world_tick import NPCAgent, WorldTickEngine
from project_system.world_tick_journal import WorldTickJournal
from project_system.world_tick_runtime import WorldTickRuntime
from project_system.world_snapshot import WorldSnapshot


def authored_snapshot():
    habitat = HabitatState(
        habitat_id="north-wood",
        food=100,
        water=80,
        species=(SpeciesPopulation(
            species_id="deer", population=10, carrying_capacity=30,
            birth_rate_per_1000=100, mortality_per_1000=20,
            food_need=2, water_need=1,
        ),),
        season="winter",
    )
    profile = NPCProfile(
        npc_id="mara",
        role="scout",
        faction_id="wardens",
        traits=("cautious",),
        memories=(NPCMemory(0, "sighting", "Saw tracks near the creek", ("tracks_seen",)),),
    )
    context = NPCContext(
        tick=0, hour=8, location="north-wood",
        tags=("on_patrol",), faction_orders=("guard_forest",),
        known_facts=("creek_nearby",), health_ratio=0.9,
        needs={"food": 0.5},
    )
    goal = NPCGoal(
        goal_id="investigate_tracks", action="investigate",
        priority=5, required_tags=("tracks_seen",),
        active_hours=(6, 18), target="creek",
    )
    pattern = EncounterPattern(
        encounter_id="wolf_signs", title="Fresh wolf signs", kind="environmental",
        required_any=("tracks_seen",), causal_tags=("food_scarcity",),
        active_hours=(0, 23), base_weight=2, cooldown_ticks=3,
        payload={"clue": "broken branches", "difficulty": 1},
    )
    return WorldSnapshot(
        world_id="northern-valley",
        world_seed=42,
        tick=0,
        hour=8,
        location="north-wood",
        habitats=(habitat,),
        npcs=(NPCAgent(profile, context, (goal,)),),
        encounter_patterns=(pattern,),
        environment_tags=("winter",),
        player_action_tags=("player_called",),
        nearby_activity_tags=("tracks_seen",),
        faction_tags=("wardens_active",),
        threat_tags=("predator_nearby",),
        recent_encounters={"old_ambush": 0},
        seasonal_growth_per_1000=-25,
        extras={"player": {"level": 1, "hp": 12}, "quests": ["find_tracks"]},
    )


def test_snapshot_round_trip_preserves_authored_world_and_extras():
    snapshot = authored_snapshot()
    encoded = json.dumps(snapshot.to_dict(), sort_keys=True)
    restored = WorldSnapshot.from_dict(json.loads(encoded))

    assert restored == snapshot
    assert restored.npcs[0].profile.memories[0].tags == ("tracks_seen",)
    assert restored.npcs[0].goals[0].active_hours == (6, 18)
    assert restored.encounter_patterns[0].payload["difficulty"] == 1
    assert restored.extras["player"]["level"] == 1


def test_snapshot_builds_next_request_and_consumes_player_action_after_tick():
    snapshot = authored_snapshot()
    request = snapshot.to_request(hour=9, player_action_tags=("player_called",))
    report = WorldTickEngine().advance(request)
    next_snapshot = snapshot.apply(request, report)

    assert request.tick == 1
    assert request.hour == 9
    assert next_snapshot.tick == 1
    assert next_snapshot.hour == 9
    assert next_snapshot.player_action_tags == ()
    assert next_snapshot.habitats[0].species[0].population >= 0
    assert next_snapshot.extras == snapshot.extras


def test_runtime_recovers_snapshot_and_advances_again(tmp_path):
    journal = WorldTickJournal(tmp_path / "world.sqlite")
    runtime = WorldTickRuntime(journal)
    initial = WorldSnapshot(
        world_id="northern-valley", world_seed=42, tick=-1,
        hour=7, location="north-wood",
        habitats=(HabitatState("north-wood", 100, 80),),
        extras={"player": {"level": 1}},
    )

    first_execution, first_snapshot = runtime.advance_snapshot(
        initial, hour=8, player_action_tags=("player_called",)
    )
    recovered = WorldSnapshot.from_dict(journal.load_state("northern-valley"))
    second_execution, second_snapshot = runtime.advance_snapshot(recovered, hour=9)

    assert first_execution.commit["replayed"] is False
    assert recovered == first_snapshot
    assert recovered.tick == 0
    assert recovered.player_action_tags == ()
    assert second_execution.report.tick == 1
    assert second_snapshot.tick == 1
    assert second_snapshot.hour == 9
    assert second_snapshot.extras["player"]["level"] == 1
    assert journal.verify("northern-valley")


def test_snapshot_rejects_unknown_schema_and_future_cooldown(tmp_path):
    raw = authored_snapshot().to_dict()
    raw["schema_version"] = 2
    with pytest.raises(ValueError, match="Unsupported"):
        WorldSnapshot.from_dict(raw)

    raw = authored_snapshot().to_dict()
    raw["recent_encounters"] = {"ambush": 9}
    with pytest.raises(ValueError, match="future"):
        WorldSnapshot.from_dict(raw)
