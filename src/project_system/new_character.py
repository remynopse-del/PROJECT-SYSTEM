"""One-call new-character flow joining the seeded essence selector and journal."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from project_system.character_creation import (
    CharacterCreationJournal,
    CharacterCreationRecord,
    create_character_record,
)
from project_system.essences import roll_starting_essence


def create_new_character(
    *,
    character_id: str,
    nature_id: str,
    background_id: str,
    seed: int,
) -> CharacterCreationRecord:
    """Roll exactly once from the supplied new-game seed and build the record.

    Call this only for a genuinely new character. Save/load must use the
    journal's load() method and must never call this function again.
    """
    roll = roll_starting_essence(seed)
    return create_character_record(
        character_id=character_id,
        nature_id=nature_id,
        background_id=background_id,
        seed=seed,
        essence_roll=roll.to_dict(),
    )


def create_and_commit_character(
    *,
    database: str | Path,
    character_id: str,
    nature_id: str,
    background_id: str,
    seed: int,
) -> dict[str, Any]:
    """Create and atomically commit a new character with its one starting roll."""
    record = create_new_character(
        character_id=character_id,
        nature_id=nature_id,
        background_id=background_id,
        seed=seed,
    )
    return CharacterCreationJournal(database).commit(record)
