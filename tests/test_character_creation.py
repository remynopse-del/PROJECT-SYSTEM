import json

import pytest

from project_system.character_creation import (
    BACKGROUNDS,
    NATURES,
    CharacterCreationError,
    CharacterCreationJournal,
    create_character_record,
)


def essence(seed=123):
    return {
        "essence_id": "test-essence",
        "essence_name": "Test Essence",
        "rarity": "Common",
        "seed": seed,
        "rarity_weight": 7500,
        "total_weight": 10000,
        "catalogue_id": "test-catalogue",
        "catalogue_version": 1,
        "rule_version": 1,
    }


def record(**overrides):
    args = {
        "character_id": "hero-001",
        "nature_id": "human",
        "background_id": "guard",
        "seed": 123,
        "essence_roll": essence(),
    }
    args.update(overrides)
    return create_character_record(**args)


def test_all_candidate_natures_are_available_and_have_evidence_labels():
    assert len(NATURES) == 12
    assert all(item["evidence"] == "community_index_candidate" for item in NATURES.values())


def test_every_background_has_four_points_and_same_starting_total():
    for bonuses in BACKGROUNDS.values():
        assert sum(bonuses.values()) == 4
    for background_id in BACKGROUNDS:
        created = record(background_id=background_id)
        assert sum(created.attributes.values()) == 44


def test_background_applies_only_to_starting_attributes():
    created = record(background_id="scout")
    assert created.attributes == {"Power": 10, "Speed": 13, "Spirit": 11, "Recovery": 10}


def test_nature_does_not_grant_unverified_traits_or_stat_modifiers():
    created = record(nature_id="draconian")
    assert created.attributes == {"Power": 13, "Speed": 10, "Spirit": 10, "Recovery": 11}
    assert created.nature_evidence == "community_index_candidate"


@pytest.mark.parametrize("nature", ["", "not-a-nature", None])
def test_invalid_nature_is_rejected(nature):
    with pytest.raises(CharacterCreationError):
        record(nature_id=nature)


def test_invalid_background_is_rejected():
    with pytest.raises(CharacterCreationError, match="Unknown background"):
        record(background_id="assassin")


def test_essence_seed_must_match_character_seed():
    with pytest.raises(CharacterCreationError, match="must match"):
        record(essence_roll=essence(seed=999))


def test_essence_provenance_is_required():
    with pytest.raises(CharacterCreationError, match="missing provenance"):
        record(essence_roll={"essence_id": "missing-fields"})


def test_four_slots_are_created_with_only_slot_one_occupied():
    created = record()
    assert len(created.essence_slots) == 4
    assert created.essence_slots[0]["essence_id"] == "test-essence"
    assert created.essence_slots[1:] == (None, None, None)


def test_character_creation_journal_commit_load_and_idempotent_replay(tmp_path):
    journal = CharacterCreationJournal(tmp_path / "characters.sqlite")
    created = record()
    first = journal.commit(created)
    second = journal.commit(created)
    loaded = journal.load("hero-001")
    assert first["replayed"] is False
    assert second["replayed"] is True
    assert loaded == created.to_dict()
    assert json.loads(json.dumps(loaded)) == created.to_dict()


def test_character_creation_journal_rejects_conflicting_duplicate(tmp_path):
    journal = CharacterCreationJournal(tmp_path / "characters.sqlite")
    journal.commit(record())
    conflicting = record(background_id="scholar")
    with pytest.raises(CharacterCreationError, match="different committed"):
        journal.commit(conflicting)


def test_missing_character_returns_none(tmp_path):
    journal = CharacterCreationJournal(tmp_path / "characters.sqlite")
    assert journal.load("missing") is None
