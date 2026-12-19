"""Deterministic, offline RPG world simulation with replayable event history."""
from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SAVE_SCHEMA_VERSION = 1
ENGINE_VERSION = "0.1.0"


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class Ruleset:
    ruleset_id: str = "project-system-core"
    version: int = 1
    attribute_min: int = 0
    attribute_max: int = 100

    def __post_init__(self) -> None:
        if not self.ruleset_id.strip() or self.version < 1:
            raise ValueError("Ruleset ID and positive version are required")
        if self.attribute_min >= self.attribute_max:
            raise ValueError("attribute_min must be lower than attribute_max")


@dataclass(slots=True)
class WorldState:
    world_id: str
    ruleset_id: str
    ruleset_version: int
    seed: int
    tick: int = 0
    entities: dict[str, dict[str, int]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "world_id": self.world_id,
            "ruleset_id": self.ruleset_id,
            "ruleset_version": self.ruleset_version,
            "seed": self.seed,
            "tick": self.tick,
            "entities": {k: dict(sorted(v.items())) for k, v in sorted(self.entities.items())},
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorldState":
        return cls(
            world_id=str(data["world_id"]),
            ruleset_id=str(data["ruleset_id"]),
            ruleset_version=int(data["ruleset_version"]),
            seed=int(data["seed"]),
            tick=int(data["tick"]),
            entities={str(k): {str(a): int(v) for a, v in attrs.items()}
                      for k, attrs in data["entities"].items()},
        )


@dataclass(frozen=True, slots=True)
class WorldEvent:
    sequence: int
    tick: int
    action: dict[str, Any]
    outcome: dict[str, Any]
    previous_hash: str
    event_hash: str

    def unsigned_dict(self) -> dict[str, Any]:
        return {
            "sequence": self.sequence,
            "tick": self.tick,
            "action": self.action,
            "outcome": self.outcome,
            "previous_hash": self.previous_hash,
        }

    def to_dict(self) -> dict[str, Any]:
        return {**self.unsigned_dict(), "event_hash": self.event_hash}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorldEvent":
        return cls(int(data["sequence"]), int(data["tick"]), dict(data["action"]),
                   dict(data["outcome"]), str(data["previous_hash"]), str(data["event_hash"]))


class SimulationError(ValueError):
    """Invalid or inconsistent simulation operation."""


class WorldSimulation:
    """An offline deterministic world. It has no network, tool, or device access."""

    def __init__(self, state: WorldState, ruleset: Ruleset,
                 initial_state: dict[str, Any] | None = None,
                 events: list[WorldEvent] | None = None):
        if state.ruleset_id != ruleset.ruleset_id or state.ruleset_version != ruleset.version:
            raise SimulationError("World state does not match the active ruleset")
        self.state = state
        self.ruleset = ruleset
        self.initial_state = initial_state or state.to_dict()
        self.events = list(events or [])
        self._rng = random.Random(state.seed)

    @classmethod
    def create(cls, world_id: str, seed: int, ruleset: Ruleset | None = None) -> "WorldSimulation":
        rules = ruleset or Ruleset()
        state = WorldState(world_id, rules.ruleset_id, rules.version, int(seed))
        return cls(state, rules)

    def add_entity(self, entity_id: str, attributes: dict[str, int] | None = None) -> WorldEvent:
        if not entity_id.strip() or entity_id in self.state.entities:
            raise SimulationError("Entity ID must be non-empty and unique")
        attrs = dict(attributes or {})
        self._validate_attributes(attrs)
        return self._record({"type": "add_entity", "entity_id": entity_id, "attributes": attrs},
                            {"entity_id": entity_id, "attributes": attrs})

    def act(self, entity_id: str, action: str, **parameters: Any) -> WorldEvent:
        if entity_id not in self.state.entities:
            raise SimulationError(f"Unknown entity: {entity_id}")
        if action == "adjust_attribute":
            attribute = str(parameters.get("attribute", ""))
            delta = int(parameters.get("delta", 0))
            if attribute not in self.state.entities[entity_id]:
                raise SimulationError(f"Unknown attribute: {attribute}")
            before = self.state.entities[entity_id][attribute]
            after = before + delta
            if not self.ruleset.attribute_min <= after <= self.ruleset.attribute_max:
                raise SimulationError("Attribute adjustment exceeds ruleset bounds")
            return self._record(
                {"type": action, "entity_id": entity_id, "attribute": attribute, "delta": delta},
                {"before": before, "after": after},
            )
        if action == "skill_check":
            difficulty = int(parameters.get("difficulty", 1))
            if not 1 <= difficulty <= 100:
                raise SimulationError("Difficulty must be between 1 and 100")
            roll = self._rng.randint(1, 100)
            success = roll >= difficulty
            return self._record(
                {"type": action, "entity_id": entity_id, "difficulty": difficulty},
                {"roll": roll, "success": success},
            )
        raise SimulationError(f"Unsupported action: {action}")

    def _validate_attributes(self, attributes: dict[str, int]) -> None:
        for name, value in attributes.items():
            if not name.strip() or not isinstance(value, int) or isinstance(value, bool):
                raise SimulationError("Attributes need non-empty names and integer values")
            if not self.ruleset.attribute_min <= value <= self.ruleset.attribute_max:
                raise SimulationError(f"Attribute {name} is outside ruleset bounds")

    def _record(self, action: dict[str, Any], outcome: dict[str, Any]) -> WorldEvent:
        self._apply_recorded(action, outcome)
        previous = self.events[-1].event_hash if self.events else "GENESIS"
        unsigned = {
            "sequence": len(self.events) + 1,
            "tick": self.state.tick,
            "action": action,
            "outcome": outcome,
            "previous_hash": previous,
        }
        event = WorldEvent(**unsigned, event_hash=_digest(unsigned))
        self.events.append(event)
        return event

    def _apply_recorded(self, action: dict[str, Any], outcome: dict[str, Any]) -> None:
        kind = action["type"]
        entity_id = action["entity_id"]
        if kind == "add_entity":
            if entity_id in self.state.entities:
                raise SimulationError("Replay encountered duplicate entity")
            self._validate_attributes(action["attributes"])
            self.state.entities[entity_id] = dict(action["attributes"])
        elif kind == "adjust_attribute":
            if entity_id not in self.state.entities:
                raise SimulationError("Replay references missing entity")
            attribute = action["attribute"]
            current = self.state.entities[entity_id].get(attribute)
            if current != outcome["before"]:
                raise SimulationError("Replay state diverged before attribute adjustment")
            if outcome["after"] != current + action["delta"]:
                raise SimulationError("Recorded attribute outcome is invalid")
            if not self.ruleset.attribute_min <= outcome["after"] <= self.ruleset.attribute_max:
                raise SimulationError("Replay attribute exceeds ruleset bounds")
            self.state.entities[entity_id][attribute] = int(outcome["after"])
        elif kind == "skill_check":
            if entity_id not in self.state.entities:
                raise SimulationError("Replay references missing entity")
            roll = int(outcome["roll"])
            difficulty = int(action["difficulty"])
            if not 1 <= roll <= 100 or bool(outcome["success"]) != (roll >= difficulty):
                raise SimulationError("Recorded skill-check outcome is invalid")
        else:
            raise SimulationError(f"Unknown recorded action: {kind}")
        self.state.tick += 1

    def replay(self) -> "WorldSimulation":
        replayed = WorldSimulation(WorldState.from_dict(self.initial_state), self.ruleset)
        previous = "GENESIS"
        for expected_sequence, event in enumerate(self.events, start=1):
            unsigned = event.unsigned_dict()
            if event.sequence != expected_sequence or event.previous_hash != previous:
                raise SimulationError("Event sequence or hash chain is broken")
            if _digest(unsigned) != event.event_hash:
                raise SimulationError("Event integrity check failed")
            replayed._apply_recorded(event.action, event.outcome)
            if event.action["type"] == "skill_check":
                expected_roll = replayed._rng.randint(1, 100)
                if expected_roll != int(event.outcome["roll"]):
                    raise SimulationError("Recorded random outcome does not match the world seed")
            if replayed.state.tick != event.tick:
                raise SimulationError("Event tick does not match replayed state")
            replayed.events.append(event)
            previous = event.event_hash
        return replayed

    def save(self, path: str | Path) -> None:
        payload = {
            "schema_version": SAVE_SCHEMA_VERSION,
            "engine_version": ENGINE_VERSION,
            "ruleset": {
                "ruleset_id": self.ruleset.ruleset_id,
                "version": self.ruleset.version,
                "attribute_min": self.ruleset.attribute_min,
                "attribute_max": self.ruleset.attribute_max,
            },
            "initial_state": self.initial_state,
            "state": self.state.to_dict(),
            "events": [event.to_dict() for event in self.events],
        }
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(_canonical(payload) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "WorldSimulation":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if payload.get("schema_version") != SAVE_SCHEMA_VERSION:
            raise SimulationError("Unsupported save schema version")
        rules = Ruleset(**payload["ruleset"])
        initial = payload["initial_state"]
        simulation = cls(WorldState.from_dict(initial), rules, initial,
                         [WorldEvent.from_dict(x) for x in payload["events"]])
        replayed = simulation.replay()
        if replayed.state.to_dict() != payload["state"]:
            raise SimulationError("Saved state does not match its event history")
        simulation.state = replayed.state
        simulation._rng = replayed._rng
        return simulation
