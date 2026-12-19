"""Deterministic, offline RPG world simulation with replayable event history."""
from __future__ import annotations

import copy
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
    xp_per_level: int = 100
    max_level: int = 100

    def __post_init__(self) -> None:
        if not self.ruleset_id.strip() or self.version < 1:
            raise ValueError("Ruleset ID and positive version are required")
        if self.attribute_min >= self.attribute_max:
            raise ValueError("attribute_min must be lower than attribute_max")
        if self.xp_per_level < 1 or self.max_level < 1:
            raise ValueError("Progression limits must be positive")

    def level_for_xp(self, experience: int) -> int:
        return min(self.max_level, 1 + max(0, experience) // self.xp_per_level)


@dataclass(slots=True)
class WorldState:
    world_id: str
    ruleset_id: str
    ruleset_version: int
    seed: int
    tick: int = 0
    entities: dict[str, dict[str, Any]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "world_id": self.world_id,
            "ruleset_id": self.ruleset_id,
            "ruleset_version": self.ruleset_version,
            "seed": self.seed,
            "tick": self.tick,
            "entities": {k: copy.deepcopy(dict(sorted(v.items()))) for k, v in sorted(self.entities.items())},
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorldState":
        return cls(
            world_id=str(data["world_id"]),
            ruleset_id=str(data["ruleset_id"]),
            ruleset_version=int(data["ruleset_version"]),
            seed=int(data["seed"]),
            tick=int(data["tick"]),
            entities={str(k): copy.deepcopy({str(a): v for a, v in attrs.items()})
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
        if action == "grant_xp":
            amount = int(parameters.get("amount", 0))
            if amount < 1:
                raise SimulationError("Experience award must be positive")
            entity = self.state.entities[entity_id]
            before = int(entity.get("__xp__", 0))
            unspent_before = int(entity.get("__xp_unspent__", 0))
            after = min(before + amount, self.ruleset.xp_per_level * (self.ruleset.max_level - 1))
            gained = after - before
            return self._record(
                {"type": action, "entity_id": entity_id, "amount": amount},
                {"xp_before": before, "xp_after": after,
                 "unspent_before": unspent_before, "unspent_after": unspent_before + gained,
                 "level_before": self.ruleset.level_for_xp(before),
                 "level_after": self.ruleset.level_for_xp(after)},
            )
        if action == "unlock_skill":
            skill_id = str(parameters.get("skill_id", "")).strip()
            required_level = int(parameters.get("required_level", 1))
            cost_xp = int(parameters.get("cost_xp", 0))
            entity = self.state.entities[entity_id]
            xp = int(entity.get("__xp__", 0))
            unspent = int(entity.get("__xp_unspent__", 0))
            skills = list(entity.get("__skills__", []))
            if not skill_id or required_level < 1 or cost_xp < 0:
                raise SimulationError("Skill ID, required level, or XP cost is invalid")
            if skill_id in skills:
                raise SimulationError("Skill is already unlocked")
            if self.ruleset.level_for_xp(xp) < required_level or unspent < cost_xp:
                raise SimulationError("Character does not meet skill prerequisites")
            return self._record(
                {"type": action, "entity_id": entity_id, "skill_id": skill_id,
                 "required_level": required_level, "cost_xp": cost_xp},
                {"xp_before": unspent, "xp_after": unspent - cost_xp, "level": self.ruleset.level_for_xp(xp), "skills_before": skills,
                 "skills_after": skills + [skill_id]},
            )
        if action == "inventory_change":
            item_id = str(parameters.get("item_id", "")).strip()
            delta = int(parameters.get("delta", 0))
            max_stack = int(parameters.get("max_stack", 99))
            if not item_id or delta == 0 or not 1 <= max_stack <= 9999:
                raise SimulationError("Item ID, non-zero quantity, and valid stack limit are required")
            inventory = dict(self.state.entities[entity_id].get("__inventory__", {}))
            before = int(inventory.get(item_id, 0))
            after = before + delta
            if not 0 <= after <= max_stack:
                raise SimulationError("Inventory quantity would be outside stack limits")
            return self._record(
                {"type": action, "entity_id": entity_id, "item_id": item_id,
                 "delta": delta, "max_stack": max_stack},
                {"before": before, "after": after},
            )
        if action == "quest_transition":
            quest_id = str(parameters.get("quest_id", "")).strip()
            target = str(parameters.get("status", ""))
            transitions = {"not_started": {"available"}, "available": {"active"},
                           "active": {"completed", "failed"}}
            quests = dict(self.state.entities[entity_id].get("__quests__", {}))
            before = str(quests.get(quest_id, "not_started"))
            if not quest_id or target not in transitions.get(before, set()):
                raise SimulationError("Invalid quest status transition")
            return self._record(
                {"type": action, "entity_id": entity_id, "quest_id": quest_id,
                 "status": target},
                {"before": before, "after": target},
            )
        if action == "combat_attack":
            target_id = str(parameters.get("target_id", ""))
            power = int(parameters.get("power", 1))
            defense = int(parameters.get("defense", 10))
            if target_id not in self.state.entities or target_id == entity_id:
                raise SimulationError("Combat target must be a different existing entity")
            if "health" not in self.state.entities[target_id] or power < 1 or not 1 <= defense <= 20:
                raise SimulationError("Target needs health; power and defense must be valid")
            before = int(self.state.entities[target_id]["health"])
            roll = self._rng.randint(1, 20)
            hit = roll >= defense
            damage = power if hit else 0
            after = max(0, before - damage)
            return self._record(
                {"type": action, "entity_id": entity_id, "target_id": target_id,
                 "power": power, "defense": defense},
                {"roll": roll, "hit": hit, "damage": damage,
                 "health_before": before, "health_after": after},
            )
        raise SimulationError(f"Unsupported action: {action}")

    def _validate_attributes(self, attributes: dict[str, int]) -> None:
        for name, value in attributes.items():
            if not name.strip() or name.startswith("__") or not isinstance(value, int) or isinstance(value, bool):
                raise SimulationError("Attributes need non-reserved names and integer values")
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
            if not 1 <= roll <= 100 or not 1 <= difficulty <= 100 or bool(outcome["success"]) != (roll >= difficulty):
                raise SimulationError("Recorded skill-check outcome is invalid")
        elif kind == "grant_xp":
            entity = self.state.entities[entity_id]
            before, after = int(entity.get("__xp__", 0)), int(outcome["xp_after"])
            unspent_before = int(entity.get("__xp_unspent__", 0))
            gained = after - before
            if before != int(outcome["xp_before"]) or after != min(before + int(action["amount"]), self.ruleset.xp_per_level * (self.ruleset.max_level - 1)):
                raise SimulationError("Recorded experience transition is invalid")
            if int(outcome["level_before"]) != self.ruleset.level_for_xp(before) or int(outcome["level_after"]) != self.ruleset.level_for_xp(after):
                raise SimulationError("Recorded level transition is invalid")
            if unspent_before != int(outcome["unspent_before"]) or int(outcome["unspent_after"]) != unspent_before + gained:
                raise SimulationError("Recorded unspent experience transition is invalid")
            entity["__xp__"] = after
            entity["__xp_unspent__"] = unspent_before + gained
        elif kind == "unlock_skill":
            entity = self.state.entities[entity_id]
            total_xp = int(entity.get("__xp__", 0))
            xp, skills = int(entity.get("__xp_unspent__", 0)), list(entity.get("__skills__", []))
            if xp != int(outcome["xp_before"]) or skills != outcome["skills_before"] or action["skill_id"] in skills:
                raise SimulationError("Recorded skill unlock preconditions are invalid")
            if self.ruleset.level_for_xp(total_xp) != int(outcome["level"]) or self.ruleset.level_for_xp(total_xp) < int(action["required_level"]) or xp < int(action["cost_xp"]):
                raise SimulationError("Recorded skill unlock prerequisites are not met")
            if int(outcome["xp_after"]) != xp - int(action["cost_xp"]) or outcome["skills_after"] != skills + [action["skill_id"]]:
                raise SimulationError("Recorded skill unlock result is invalid")
            entity["__xp_unspent__"] = int(outcome["xp_after"])
            entity["__skills__"] = list(outcome["skills_after"])
        elif kind == "inventory_change":
            entity = self.state.entities[entity_id]
            inventory = dict(entity.get("__inventory__", {}))
            before = int(inventory.get(action["item_id"], 0))
            after = before + int(action["delta"])
            if before != int(outcome["before"]) or after != int(outcome["after"]) or not 0 <= after <= int(action["max_stack"]):
                raise SimulationError("Recorded inventory transition is invalid")
            if after:
                inventory[action["item_id"]] = after
            else:
                inventory.pop(action["item_id"], None)
            entity["__inventory__"] = inventory
        elif kind == "quest_transition":
            entity = self.state.entities[entity_id]
            quests = dict(entity.get("__quests__", {}))
            before = str(quests.get(action["quest_id"], "not_started"))
            transitions = {"not_started": {"available"}, "available": {"active"},
                           "active": {"completed", "failed"}}
            if before != outcome["before"] or action["status"] not in transitions.get(before, set()) or action["status"] != outcome["after"]:
                raise SimulationError("Recorded quest transition is invalid")
            quests[action["quest_id"]] = action["status"]
            entity["__quests__"] = quests
        elif kind == "combat_attack":
            actor, target_id = entity_id, action["target_id"]
            if actor not in self.state.entities or target_id not in self.state.entities:
                raise SimulationError("Recorded combat references missing entity")
            target = self.state.entities[target_id]
            before = int(target.get("health", -1))
            roll, defense = int(outcome["roll"]), int(action["defense"])
            hit = roll >= defense
            damage = int(action["power"]) if hit else 0
            after = max(0, before - damage)
            if before != int(outcome["health_before"]) or not 1 <= roll <= 20 or bool(outcome["hit"]) != hit or int(outcome["damage"]) != damage or int(outcome["health_after"]) != after:
                raise SimulationError("Recorded combat outcome is invalid")
            target["health"] = after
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
            elif event.action["type"] == "combat_attack":
                expected_roll = replayed._rng.randint(1, 20)
                if expected_roll != int(event.outcome["roll"]):
                    raise SimulationError("Recorded combat roll does not match the world seed")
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
                "xp_per_level": self.ruleset.xp_per_level,
                "max_level": self.ruleset.max_level,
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
