import pytest

from project_system.combat import (
    CombatEncounter,
    OpeningAction,
    PerceptionInput,
    evaluate_perception,
)


def make_encounter(**overrides):
    values = {
        "encounter_id": "enc-1",
        "player_id": "hero",
        "hostile_ids": ["wolf", "bandit"],
        "trigger": "enemy_detected_player",
        "speeds": {"hero": 8, "wolf": 5, "bandit": 6},
        "seed": 42,
    }
    values.update(overrides)
    return CombatEncounter.start(**values)


def test_nearby_unaware_enemy_does_not_trigger_detection():
    result = evaluate_perception(
        PerceptionInput(distance=1, sight_range=6, line_of_sight=False, light=100)
    )
    assert result.detected is False
    assert result.reason == "none"


def test_visual_detection_requires_line_of_sight_light_and_sufficient_visibility():
    assert evaluate_perception(
        PerceptionInput(distance=3, sight_range=5, line_of_sight=True, light=70, stealth=20)
    ).reason == "visual"
    assert not evaluate_perception(
        PerceptionInput(distance=3, sight_range=5, line_of_sight=False, light=70, stealth=20)
    ).detected
    assert not evaluate_perception(
        PerceptionInput(distance=3, sight_range=5, line_of_sight=True, light=0, stealth=0)
    ).detected
    assert not evaluate_perception(
        PerceptionInput(distance=3, sight_range=5, line_of_sight=True, light=10, stealth=90)
    ).detected


def test_noise_can_trigger_auditory_detection_without_line_of_sight():
    result = evaluate_perception(
        PerceptionInput(
            distance=4, sight_range=1, hearing_range=5, line_of_sight=False,
            noise=60, hearing_threshold=40,
        )
    )
    assert result.detected is True
    assert result.reason == "auditory"


def test_special_sense_works_independently_of_sight_and_noise():
    result = evaluate_perception(
        PerceptionInput(distance=3, sight_range=0, special_sense_range=4)
    )
    assert result.reason == "special_sense"


def test_initiative_is_stable_for_same_seed_and_inputs():
    first, second = make_encounter(), make_encounter()
    assert first.initiative == second.initiative
    assert first.to_dict() == second.to_dict()


def test_detection_starts_encounter_without_giving_detector_a_free_attack():
    encounter = make_encounter()
    assert encounter.trigger == "enemy_detected_player"
    assert encounter.committed_action_ids == []
    assert encounter.current_actor_id == encounter.initiative[0]


def test_player_attack_is_preserved_once_and_player_does_not_act_twice_in_opening_round():
    opening = OpeningAction("attack-1", "hero", "wolf", "melee")
    encounter = make_encounter(trigger="player_attacked_hostile", opening_action=opening)
    assert encounter.committed_action_ids == ["attack-1"]
    assert encounter.current_actor_id != "hero"
    with pytest.raises(ValueError, match="unique"):
        encounter.commit_action(action_id="attack-1", actor_id=encounter.current_actor_id, kind="wait")
    # The player only receives another turn after the other actors have completed this round.
    first_actor = encounter.current_actor_id
    encounter.commit_action(action_id="turn-1", actor_id=first_actor, kind="wait")
    while encounter.round_number == 1:
        actor = encounter.current_actor_id
        encounter.commit_action(action_id=f"turn-{actor}", actor_id=actor, kind="wait")
    assert encounter.round_number == 2


def test_unseen_hostile_hit_is_preserved_without_a_second_free_attack():
    opening = OpeningAction("hit-1", "wolf", "hero", "melee")
    encounter = make_encounter(trigger="hostile_hit_player", opening_action=opening)
    assert encounter.committed_action_ids == ["hit-1"]
    assert encounter.current_actor_id != "wolf"


def test_turn_ownership_and_round_advance_are_enforced():
    encounter = make_encounter()
    current = encounter.current_actor_id
    with pytest.raises(ValueError, match="does not own"):
        encounter.commit_action(action_id="wrong-turn", actor_id="hero" if current != "hero" else "wolf", kind="wait")
    for index in range(len(encounter.turn_order)):
        actor = encounter.current_actor_id
        encounter.commit_action(action_id=f"action-{index}", actor_id=actor, kind="wait")
    assert encounter.round_number == 2
    assert encounter.current_actor_id == encounter.initiative[0]


def test_defeating_all_hostiles_ends_encounter_as_victory():
    encounter = make_encounter()
    encounter.mark_defeated("wolf")
    assert encounter.status == "active"
    encounter.mark_defeated("bandit")
    assert encounter.status == "ended"
    assert encounter.end_reason == "hostiles_defeated"
    with pytest.raises(ValueError, match="not active"):
        encounter.commit_action(action_id="after", actor_id="hero", kind="wait")


def test_player_defeat_ends_encounter():
    encounter = make_encounter()
    encounter.mark_defeated("hero")
    assert encounter.status == "ended"
    assert encounter.end_reason == "player_defeated"


def test_escape_and_disengagement_are_explicit_end_reasons():
    escaped = make_encounter()
    escaped.finish("player_escaped")
    assert escaped.end_reason == "player_escaped"
    disengaged = make_encounter()
    disengaged.finish("hostiles_disengaged")
    assert disengaged.end_reason == "hostiles_disengaged"


def test_encounter_state_round_trips_through_json_compatible_dict():
    encounter = make_encounter(
        trigger="player_attacked_hostile",
        opening_action=OpeningAction("opening", "hero", "wolf", "ranged"),
    )
    encounter.commit_action(
        action_id="next-action", actor_id=encounter.current_actor_id, kind="defend"
    )
    restored = CombatEncounter.from_dict(encounter.to_dict())
    assert restored.to_dict() == encounter.to_dict()


def test_invalid_encounter_trigger_or_opening_action_is_rejected():
    with pytest.raises(ValueError, match="opening action"):
        make_encounter(trigger="player_attacked_hostile")
    with pytest.raises(ValueError, match="target"):
        make_encounter(
            trigger="player_attacked_hostile",
            opening_action=OpeningAction("bad", "hero", "unknown", "melee"),
        )


def test_perception_inputs_reject_out_of_range_values():
    with pytest.raises(ValueError):
        PerceptionInput(distance=-1, sight_range=3)
    with pytest.raises(ValueError):
        PerceptionInput(distance=1, sight_range=3, stealth=101)


def test_defeating_an_actor_who_already_acted_preserves_current_turn():
    encounter = make_encounter(speeds={"hero": 1, "wolf": 8, "bandit": 6})
    first = encounter.current_actor_id
    encounter.commit_action(action_id="first", actor_id=first, kind="wait")
    expected_next = encounter.current_actor_id
    encounter.mark_defeated(first)
    assert encounter.current_actor_id == expected_next
