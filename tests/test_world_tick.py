from project_system.ecology import HabitatState, SpeciesPopulation
from project_system.encounters import EncounterPattern
from project_system.npc import NPCContext, NPCGoal, NPCProfile
from project_system.world_tick import NPCAgent, WorldTickEngine, WorldTickRequest


def make_request():
    habitat = HabitatState(
        "dry-basin",
        food=0,
        water=0,
        species=(SpeciesPopulation("antelope", 40, 100, 0, 10),),
    )
    scout = NPCAgent(
        NPCProfile("scout-1", "scout"),
        NPCContext(0, 9, "Dry Basin"),
        (NPCGoal("investigate", "investigate_tracks", 5,
                 required_tags=("migration_activity",)),),
    )
    pattern = EncounterPattern(
        "migration",
        "Herbivore migration",
        "environment",
        required_any=("migration_activity",),
        causal_tags=("food_scarcity",),
        cooldown_ticks=3,
    )
    return WorldTickRequest(
        world_seed=7,
        tick=12,
        hour=9,
        location="Dry Basin",
        habitats=(habitat,),
        npcs=(scout,),
        encounter_patterns=(pattern,),
    )


def test_tick_connects_ecology_to_npc_and_encounter_decisions():
    report = WorldTickEngine().advance(make_request())

    assert report.ecology_reports[0].encounter_tags
    assert report.npc_decisions[0].action == "investigate_tracks"
    assert report.encounter is not None
    assert report.encounter.encounter_id == "migration"
    assert report.recent_encounters == {"migration": 12}


def test_quiet_tick_is_valid_and_does_not_invent_encounters():
    request = WorldTickRequest(
        world_seed=1,
        tick=2,
        hour=12,
        location="Quiet Village",
    )
    report = WorldTickEngine().advance(request)

    assert report.is_quiet
    assert report.encounter is None
    assert report.npc_decisions == ()
    assert report.habitat_states == ()


def test_encounter_cooldown_prevents_immediate_repetition():
    request = make_request()
    request = WorldTickRequest(
        world_seed=request.world_seed,
        tick=13,
        hour=request.hour,
        location=request.location,
        habitats=request.habitats,
        npcs=request.npcs,
        encounter_patterns=request.encounter_patterns,
        recent_encounters={"migration": 12},
    )
    report = WorldTickEngine().advance(request)

    assert report.encounter is None
    assert report.is_quiet
    assert report.recent_encounters == {"migration": 12}


def test_tick_is_repeatable_and_does_not_mutate_inputs():
    request = make_request()
    engine = WorldTickEngine()

    first = engine.advance(request)
    second = engine.advance(request)

    assert first == second
    assert request.habitats[0].species[0].population == 40
    assert request.recent_encounters == {}


def test_input_rejects_duplicate_npc_and_future_cooldown_ticks():
    npc = make_request().npcs[0]
    try:
        WorldTickRequest(
            world_seed=1, tick=3, hour=10, location="Town",
            npcs=(npc, npc),
        )
    except ValueError as exc:
        assert "NPC IDs must be unique" in str(exc)
    else:
        raise AssertionError("Duplicate NPC IDs should be rejected")

    try:
        WorldTickRequest(
            world_seed=1, tick=3, hour=10, location="Town",
            recent_encounters={"ambush": 4},
        )
    except ValueError as exc:
        assert "Recent encounter ticks" in str(exc)
    else:
        raise AssertionError("Future encounter ticks should be rejected")


def test_npc_can_react_to_player_action_tags():
    from project_system.npc import NPCContext, NPCGoal, NPCProfile
    from project_system.world_tick import NPCAgent

    actor = NPCAgent(
        NPCProfile("companion-1", "companion"),
        NPCContext(0, 10, "Crossroads"),
        (NPCGoal("answer_call", "approach_player", 8,
                 required_tags=("player_called",)),),
    )
    request = WorldTickRequest(
        world_seed=3,
        tick=4,
        hour=10,
        location="Crossroads",
        npcs=(actor,),
        player_action_tags=("player_called",),
    )

    report = WorldTickEngine().advance(request)

    assert report.npc_decisions[0].action == "approach_player"
