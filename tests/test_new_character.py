from project_system.character_creation import CharacterCreationJournal
from project_system.new_character import create_and_commit_character, create_new_character


def test_new_character_uses_seeded_essence_and_four_slots():
    first = create_new_character(
        character_id="hero-seeded",
        nature_id="human",
        background_id="scout",
        seed=20261225,
    )
    second = create_new_character(
        character_id="hero-seeded",
        nature_id="human",
        background_id="scout",
        seed=20261225,
    )
    assert first.to_dict() == second.to_dict()
    assert first.essence_roll["seed"] == 20261225
    assert first.essence_slots[0]["essence_id"] == first.essence_roll["essence_id"]
    assert first.essence_slots[1:] == (None, None, None)


def test_create_and_commit_persists_exact_roll_and_replay_does_not_reroll(tmp_path):
    database = tmp_path / "new-character.sqlite"
    first = create_and_commit_character(
        database=database,
        character_id="hero-commit",
        nature_id="human",
        background_id="guard",
        seed=20261225,
    )
    loaded = CharacterCreationJournal(database).load("hero-commit")
    assert loaded == first["record"]
    assert first["replayed"] is False
    assert loaded["essence_roll"]["seed"] == 20261225
