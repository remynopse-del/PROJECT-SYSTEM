import pytest

from project_system.expeditions import (
    AdventurerProgression,
    ExpeditionProgression,
    ProgressionStateError,
    award_expedition_xp,
    finish_expedition,
    inspect_without_turn,
    resolve_player_action,
    start_expedition,
)


def test_campaign_and_expedition_are_separate_state_objects():
    from project_system.familiars import FamiliarProgression

    adventurer = AdventurerProgression(
        character_id="hero-1",
        rank="iron",
        essence_slots=("ember", None, None, None),
        familiar=FamiliarProgression(
            familiar_id="slime-companion", species_id="slime", bond=12
        ),
    )
    expedition = start_expedition(expedition_id="run-1", seed=42)
    finished = finish_expedition(expedition, outcome="dead")
    assert adventurer.rank == "iron"
    assert adventurer.essence_slots == ("ember", None, None, None)
    assert adventurer.familiar.bond == 12
    assert finished.status == "dead"
    assert expedition.status == "active"


def test_one_player_action_advances_exactly_one_world_turn():
    state = ExpeditionProgression(expedition_id="run", seed=1)
    updated, resolution = resolve_player_action(
        state, action_id="a1", action_kind="move", companion_action="follow"
    )
    assert updated.world_turn == 1
    assert resolution.world_turn == 1
    assert resolution.companion_action == "follow"
    assert len(updated.resolved_action_ids) == 1


def test_companion_sub_action_does_not_create_an_extra_turn():
    state = ExpeditionProgression(expedition_id="run", seed=1)
    updated, resolution = resolve_player_action(
        state, action_id="a1", action_kind="attack", companion_action="guard"
    )
    assert updated.world_turn == 1
    assert resolution.world_turn == 1
    assert resolution.companion_action == "guard"


def test_action_replay_is_idempotent_and_does_not_advance_turn():
    state = ExpeditionProgression(expedition_id="run", seed=1)
    once, _ = resolve_player_action(state, action_id="a1", action_kind="wait")
    replay, resolution = resolve_player_action(once, action_id="a1", action_kind="wait")
    assert replay is once
    assert replay.world_turn == 1
    assert resolution.world_turn == 1


def test_inspection_does_not_consume_a_turn():
    state = ExpeditionProgression(expedition_id="run", seed=1)
    assert inspect_without_turn(state) is state
    with pytest.raises(ProgressionStateError, match="informational"):
        resolve_player_action(state, action_id="inspect-1", action_kind="inspect")


def test_xp_events_are_idempotent_and_do_not_change_campaign_rank():
    run = ExpeditionProgression(expedition_id="run", seed=1)
    first = award_expedition_xp(run, event_id="kill-1", amount=25)
    replay = award_expedition_xp(first, event_id="kill-1", amount=25)
    assert first.experience == 25
    assert replay is first
    # Rank is not part of expedition state and cannot be raised by XP here.


def test_zero_xp_event_is_recorded_once():
    run = ExpeditionProgression(expedition_id="run", seed=1)
    updated = award_expedition_xp(run, event_id="objective-empty", amount=0)
    assert updated.applied_xp_event_ids == ("objective-empty",)


@pytest.mark.parametrize("amount", [-1, True, 1.5])
def test_invalid_xp_amount_is_rejected(amount):
    run = ExpeditionProgression(expedition_id="run", seed=1)
    with pytest.raises(ProgressionStateError):
        award_expedition_xp(run, event_id="event", amount=amount)


def test_finished_expedition_rejects_actions_and_xp():
    run = finish_expedition(
        ExpeditionProgression(expedition_id="run", seed=1), outcome="extracted"
    )
    with pytest.raises(ProgressionStateError):
        resolve_player_action(run, action_id="a1", action_kind="move")
    with pytest.raises(ProgressionStateError):
        award_expedition_xp(run, event_id="xp-1", amount=10)


def test_expedition_seed_rejects_bool():
    with pytest.raises(ProgressionStateError):
        ExpeditionProgression(expedition_id="run", seed=True)


def test_replayed_action_id_rejects_changed_payload():
    state = ExpeditionProgression(expedition_id="run", seed=1)
    once, _ = resolve_player_action(
        state, action_id="a1", action_kind="move", companion_action="follow"
    )
    with pytest.raises(ProgressionStateError, match="conflicting"):
        resolve_player_action(
            once, action_id="a1", action_kind="attack", companion_action="guard"
        )


def test_action_requires_non_empty_string_identifiers():
    state = ExpeditionProgression(expedition_id="run", seed=1)
    with pytest.raises(ProgressionStateError):
        resolve_player_action(state, action_id=None, action_kind="move")


def test_replayed_xp_event_id_rejects_conflicting_amount():
    state = ExpeditionProgression(expedition_id="run", seed=1)
    once = award_expedition_xp(state, event_id="kill-1", amount=25)
    with pytest.raises(ProgressionStateError, match="conflicting"):
        award_expedition_xp(once, event_id="kill-1", amount=50)
