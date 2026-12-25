import pytest

from project_system.familiars import (
    FamiliarProgression,
    FamiliarStateError,
    add_familiar_bond,
    award_familiar_growth,
    damage_familiar,
    recover_familiar,
    set_familiar_command,
)


def familiar():
    return FamiliarProgression(
        familiar_id="familiar-1",
        species_id="slime",
        health=8,
        max_health=8,
    )


@pytest.mark.parametrize("command", ["follow", "hold", "guard"])
def test_supported_commands_are_saved_as_state(command):
    updated = set_familiar_command(familiar(), command=command)
    assert updated.command == command


def test_incapacitation_is_recoverable_and_not_permanent_death():
    injured = damage_familiar(familiar(), amount=8)
    assert injured.health == 0
    assert injured.status == "incapacitated"
    recovered = recover_familiar(injured, amount=3)
    assert recovered.health == 3
    assert recovered.status == "active"
    assert recovered.familiar_id == "familiar-1"


def test_damage_cannot_reduce_health_below_zero():
    injured = damage_familiar(familiar(), amount=100)
    assert injured.health == 0
    assert injured.status == "incapacitated"


def test_incapacitated_familiar_cannot_be_commanded_or_damaged():
    injured = damage_familiar(familiar(), amount=8)
    with pytest.raises(FamiliarStateError):
        set_familiar_command(injured, command="follow")
    with pytest.raises(FamiliarStateError):
        damage_familiar(injured, amount=1)


def test_bond_is_bounded_and_growth_is_persistent():
    companion = add_familiar_bond(familiar(), amount=150)
    companion = award_familiar_growth(companion, amount=25)
    assert companion.bond == 100
    assert companion.growth == 25


@pytest.mark.parametrize("amount", [-1, True, 1.5])
def test_invalid_damage_is_rejected(amount):
    with pytest.raises(FamiliarStateError):
        damage_familiar(familiar(), amount=amount)


def test_invalid_health_and_status_combinations_are_rejected():
    with pytest.raises(FamiliarStateError):
        FamiliarProgression(
            familiar_id="f", species_id="slime", health=0, max_health=8
        )
    with pytest.raises(FamiliarStateError):
        FamiliarProgression(
            familiar_id="f", species_id="slime", health=2, max_health=8,
            status="incapacitated"
        )


def test_duplicate_ability_ids_are_rejected():
    with pytest.raises(FamiliarStateError):
        FamiliarProgression(
            familiar_id="f", species_id="slime",
            unlocked_abilities=("acid-splash", "acid-splash")
        )


def test_unlocked_abilities_require_unique_non_empty_string_tuple():
    with pytest.raises(FamiliarStateError):
        FamiliarProgression(
            familiar_id="f", species_id="slime",
            unlocked_abilities=("acid-splash", "acid-splash")
        )
    with pytest.raises(FamiliarStateError):
        FamiliarProgression(
            familiar_id="f", species_id="slime",
            unlocked_abilities=([],)
        )
    with pytest.raises(FamiliarStateError):
        FamiliarProgression(
            familiar_id="f", species_id="slime",
            unlocked_abilities=["acid-splash"]
        )
