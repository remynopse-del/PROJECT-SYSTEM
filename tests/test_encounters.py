import pytest
from project_system.encounters import EncounterContext, EncounterDirector, EncounterPattern


def test_encounter_responds_to_player_actions_and_local_activity():
    patterns = [
        EncounterPattern("ambush", "Roadside ambush", "combat",
                          required_any=("bandit_tracks",), causal_tags=("player_travel",)),
        EncounterPattern("merchant", "Travelling merchant", "social",
                          required_any=("trade_route", "market_day")),
    ]
    context = EncounterContext(
        world_seed=7, tick=12, location="North Road", hour=15,
        environment_tags=("forest_road",), player_action_tags=("player_travel",),
        nearby_activity_tags=("bandit_tracks",)
    )
    decision = EncounterDirector().select(context, patterns)
    assert decision.encounter_id == "ambush"
    assert "cause:player_travel" in decision.reasons


def test_environmental_and_ecological_conditions_can_trigger_encounters():
    patterns = [
        EncounterPattern("migration", "Herbivore migration", "environment",
                         required_any=("seasonal_migration",), causal_tags=("low_water",))
    ]
    context = EncounterContext(
        world_seed=1, tick=3, location="Dry Basin", hour=8,
        ecology_tags=("seasonal_migration", "low_water")
    )
    assert EncounterDirector().select(context, patterns).encounter_id == "migration"


def test_quiet_is_valid_when_nothing_matches():
    pattern = EncounterPattern("wolves", "Wolves nearby", "combat",
                               required_any=("wolf_sign",))
    context = EncounterContext(1, 10, "Village", 11)
    assert EncounterDirector().select(context, [pattern]) is None


def test_forbidden_tags_and_cooldowns_prevent_repetition():
    pattern = EncounterPattern("festival", "Village festival", "social",
                               required_any=("festival_day",),
                               forbidden_tags=("siege",), cooldown_ticks=5)
    director = EncounterDirector()
    context = EncounterContext(1, 10, "Village", 12,
                               nearby_activity_tags=("festival_day",),
                               recent_encounters={"festival": 7})
    assert director.select(context, [pattern]) is None
    context2 = EncounterContext(1, 20, "Village", 12,
                                nearby_activity_tags=("festival_day", "siege"))
    assert director.select(context2, [pattern]) is None


def test_overnight_time_windows_wrap_midnight():
    pattern = EncounterPattern("night_watch", "Night watch", "social",
                               causal_tags=("guard_patrol",), active_hours=(21, 5))
    context = EncounterContext(4, 1, "Gate", 2, nearby_activity_tags=("guard_patrol",))
    assert EncounterDirector().select(context, [pattern]).encounter_id == "night_watch"


def test_context_validates_time_and_location():
    with pytest.raises(ValueError):
        EncounterContext(1, 0, "", 24)
