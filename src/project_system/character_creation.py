"""Versioned, auditable player character creation for Shattered System Dungeon.

This module validates player choices and commits the resulting character record.
It deliberately does not invent nature traits or essence abilities. The caller
must supply the already-computed, provenance-bearing starting essence roll so
the journal can store character choices and the roll in one atomic event.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping

CHARACTER_CREATION_SCHEMA_VERSION = 1
NATURE_CATALOGUE_ID = "ssd-hwfwm-nature-candidates"
NATURE_CATALOGUE_VERSION = 1
BACKGROUND_RULES_ID = "ssd-origin-backgrounds"
BACKGROUND_RULES_VERSION = 1
BASE_ATTRIBUTES = {"Power": 10, "Speed": 10, "Spirit": 10, "Recovery": 10}
ATTRIBUTE_LIMITS = (0, 100)

# Discovery candidates from the community-maintained HWFWM Natures index.
# This is not a declaration that every entry is primary-source verified canon.
NATURES: dict[str, dict[str, str]] = {
    "outworlder": {"name": "Outworlder", "evidence": "community_index_candidate"},
    "celestine": {"name": "Celestine", "evidence": "community_index_candidate"},
    "draconian": {"name": "Draconian", "evidence": "community_index_candidate"},
    "elf": {"name": "Elf", "evidence": "community_index_candidate"},
    "goblin": {"name": "Goblin", "evidence": "community_index_candidate"},
    "human": {"name": "Human", "evidence": "community_index_candidate"},
    "lehenik": {"name": "Lehenik", "evidence": "community_index_candidate"},
    "leonid": {"name": "Leonid", "evidence": "community_index_candidate"},
    "merfolk": {"name": "Merfolk", "evidence": "community_index_candidate"},
    "runic": {"name": "Runic", "evidence": "community_index_candidate"},
    "smoulder": {"name": "Smoulder", "evidence": "community_index_candidate"},
    "valash": {"name": "Valash", "evidence": "community_index_candidate"},
}

# Background packages are original game design, not HWFWM rules.
BACKGROUNDS: dict[str, dict[str, int]] = {
    "guard": {"Power": 3, "Speed": 0, "Spirit": 0, "Recovery": 1},
    "scout": {"Power": 0, "Speed": 3, "Spirit": 1, "Recovery": 0},
    "scholar": {"Power": 0, "Speed": 1, "Spirit": 3, "Recovery": 0},
    "survivor": {"Power": 0, "Speed": 1, "Spirit": 0, "Recovery": 3},
    "artisan": {"Power": 2, "Speed": 0, "Spirit": 2, "Recovery": 0},
    "field_medic": {"Power": 0, "Speed": 0, "Spirit": 1, "Recovery": 3},
}


class CharacterCreationError(ValueError):
    """Invalid character creation choice, roll provenance, or journal event."""


@dataclass(frozen=True, slots=True)
class CharacterCreationRecord:
    character_id: str
    nature_id: str
    nature_name: str
    nature_evidence: str
    nature_catalogue_id: str
    nature_catalogue_version: int
    background_id: str
    background_rules_id: str
    background_rules_version: int
    attributes: dict[str, int]
    seed: int
    essence_roll: dict[str, Any]
    essence_slots: tuple[dict[str, Any] | None, ...]
    schema_version: int = CHARACTER_CREATION_SCHEMA_VERSION

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["essence_slots"] = list(self.essence_slots)
        return result


def _validate_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CharacterCreationError(f"{field} must be a non-empty string")
    return value.strip()


def _validate_essence_roll(value: Mapping[str, Any], seed: int) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise CharacterCreationError("Starting essence roll must be a mapping")
    required = {
        "essence_id", "essence_name", "rarity", "seed", "rarity_weight",
        "total_weight", "catalogue_id", "catalogue_version", "rule_version",
    }
    if not required.issubset(value):
        raise CharacterCreationError("Starting essence roll is missing provenance fields")
    if value.get("seed") != seed:
        raise CharacterCreationError("Essence roll seed must match the character creation seed")
    for key in ("essence_id", "essence_name", "rarity", "catalogue_id"):
        _validate_text(value.get(key), f"essence_roll.{key}")
    for key in ("rarity_weight", "total_weight", "catalogue_version", "rule_version"):
        item = value.get(key)
        if isinstance(item, bool) or not isinstance(item, int) or item < 1:
            raise CharacterCreationError(f"essence_roll.{key} must be a positive integer")
    if value["rarity_weight"] > value["total_weight"]:
        raise CharacterCreationError("Essence rarity weight cannot exceed total weight")
    return dict(value)


def create_character_record(
    *,
    character_id: str,
    nature_id: str,
    background_id: str,
    seed: int,
    essence_roll: Mapping[str, Any],
) -> CharacterCreationRecord:
    """Build a validated character record from explicit player choices.

    The seed and essence roll must already have been generated by the
    authoritative seeded essence selector. This function never rerolls.
    """
    character_id = _validate_text(character_id, "character_id")
    nature_id = _validate_text(nature_id, "nature_id")
    background_id = _validate_text(background_id, "background_id")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise CharacterCreationError("Seed must be a non-negative integer")
    if nature_id not in NATURES:
        raise CharacterCreationError(f"Unknown or unavailable nature: {nature_id}")
    if background_id not in BACKGROUNDS:
        raise CharacterCreationError(f"Unknown background: {background_id}")

    attributes = {
        name: BASE_ATTRIBUTES[name] + BACKGROUNDS[background_id][name]
        for name in BASE_ATTRIBUTES
    }
    if any(not ATTRIBUTE_LIMITS[0] <= score <= ATTRIBUTE_LIMITS[1] for score in attributes.values()):
        raise CharacterCreationError("Starting attribute is outside the supported range")
    if sum(attributes.values()) != 44:
        raise CharacterCreationError("Background packages must preserve the 44-point starting budget")

    roll = _validate_essence_roll(essence_roll, seed)
    slots: tuple[dict[str, Any] | None, ...] = (
        {"essence_id": roll["essence_id"], "essence_name": roll["essence_name"],
         "rarity": roll["rarity"], "roll": roll},
        None, None, None,
    )
    return CharacterCreationRecord(
        character_id=character_id,
        nature_id=nature_id,
        nature_name=NATURES[nature_id]["name"],
        nature_evidence=NATURES[nature_id]["evidence"],
        nature_catalogue_id=NATURE_CATALOGUE_ID,
        nature_catalogue_version=NATURE_CATALOGUE_VERSION,
        background_id=background_id,
        background_rules_id=BACKGROUND_RULES_ID,
        background_rules_version=BACKGROUND_RULES_VERSION,
        attributes=attributes,
        seed=seed,
        essence_roll=roll,
        essence_slots=slots,
    )


class CharacterCreationJournal:
    """Atomic, immutable SQLite journal for one committed character creation."""

    def __init__(self, database: str | Path) -> None:
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS character_creation_events (
                    character_id TEXT PRIMARY KEY,
                    event_json TEXT NOT NULL CHECK (json_valid(event_json)),
                    event_hash TEXT NOT NULL
                )
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        return db

    @staticmethod
    def _canonical(value: Mapping[str, Any]) -> str:
        try:
            return json.dumps(value, sort_keys=True, separators=(",", ":"),
                              ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise CharacterCreationError("Character event must be finite JSON data") from exc

    def commit(self, record: CharacterCreationRecord) -> dict[str, Any]:
        """Commit once; identical retries are idempotent, conflicting retries fail."""
        payload = record.to_dict()
        encoded = self._canonical(payload)
        digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                existing = db.execute(
                    "SELECT event_json, event_hash FROM character_creation_events WHERE character_id = ?",
                    (record.character_id,),
                ).fetchone()
                if existing is not None:
                    if existing["event_json"] != encoded or existing["event_hash"] != digest:
                        raise CharacterCreationError(
                            "Character already has a different committed creation event"
                        )
                    db.execute("COMMIT")
                    return {"record": json.loads(encoded), "event_hash": digest, "replayed": True}
                db.execute(
                    "INSERT INTO character_creation_events(character_id, event_json, event_hash) VALUES (?, ?, ?)",
                    (record.character_id, encoded, digest),
                )
                db.execute("COMMIT")
            except Exception:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise
        return {"record": json.loads(encoded), "event_hash": digest, "replayed": False}

    def load(self, character_id: str) -> dict[str, Any] | None:
        """Load the exact committed event; never recalculate attributes or essence."""
        character_id = _validate_text(character_id, "character_id")
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT event_json, event_hash FROM character_creation_events WHERE character_id = ?",
                (character_id,),
            ).fetchone()
        if row is None:
            return None
        encoded = str(row["event_json"])
        digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
        if digest != row["event_hash"]:
            raise CharacterCreationError("Character creation event hash verification failed")
        return json.loads(encoded)
