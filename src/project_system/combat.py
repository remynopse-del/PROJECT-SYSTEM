"""Engine-neutral deterministic domain model for hybrid turn-based encounters.

This module deliberately does not roll damage or mutate game entities. It defines
perception, encounter transitions, action ownership, and serializable encounter
state. WorldSimulation remains the authoritative event journal and will call
these rules through its action/replay adapter in the next integration step.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Literal

CombatTrigger = Literal["enemy_detected_player", "player_attacked_hostile", "hostile_hit_player"]
CombatActionKind = Literal["move", "melee", "ranged", "ability", "item", "interact", "defend", "wait", "flee"]
CombatEndReason = Literal["hostiles_defeated", "player_escaped", "hostiles_disengaged", "player_defeated", "scripted"]


@dataclass(frozen=True, slots=True)
class PerceptionInput:
    """One deterministic observer-to-target perception sample."""

    distance: int
    sight_range: int
    hearing_range: int = 0
    line_of_sight: bool = False
    light: int = 0
    stealth: int = 0
    noise: int = 0
    alertness: int = 0
    hearing_threshold: int = 1
    special_sense_range: int = 0

    def __post_init__(self) -> None:
        if self.distance < 0 or self.sight_range < 0 or self.hearing_range < 0:
            raise ValueError("Perception distances cannot be negative")
        if self.special_sense_range < 0:
            raise ValueError("Special sense range cannot be negative")
        for name in ("light", "stealth", "noise", "alertness", "hearing_threshold"):
            value = getattr(self, name)
            if not 0 <= value <= 100:
                raise ValueError(f"{name} must be between 0 and 100")


@dataclass(frozen=True, slots=True)
class PerceptionResult:
    detected: bool
    reason: Literal["visual", "auditory", "special_sense", "none"]


def evaluate_perception(sample: PerceptionInput) -> PerceptionResult:
    """Evaluate perception without treating proximity alone as detection."""
    if sample.special_sense_range and sample.distance <= sample.special_sense_range:
        return PerceptionResult(True, "special_sense")
    if (
        sample.distance <= sample.sight_range
        and sample.line_of_sight
        and sample.light > 0
        and sample.light + sample.alertness // 2 >= sample.stealth
    ):
        return PerceptionResult(True, "visual")
    if (
        sample.distance <= sample.hearing_range
        and sample.noise >= sample.hearing_threshold
    ):
        return PerceptionResult(True, "auditory")
    return PerceptionResult(False, "none")


@dataclass(frozen=True, slots=True)
class OpeningAction:
    """An action already resolved as the event that initiated combat."""

    action_id: str
    actor_id: str
    target_id: str
    kind: Literal["melee", "ranged", "ability"]


@dataclass(slots=True)
class CombatEncounter:
    """Serializable encounter state with exactly-once action identifiers."""

    encounter_id: str
    player_id: str
    hostile_ids: tuple[str, ...]
    trigger: CombatTrigger
    initiative: tuple[str, ...]
    turn_order: tuple[str, ...]
    round_number: int = 1
    turn_index: int = 0
    committed_action_ids: list[str] = field(default_factory=list)
    defeated_ids: list[str] = field(default_factory=list)
    status: Literal["active", "ended"] = "active"
    end_reason: CombatEndReason | None = None

    @classmethod
    def start(
        cls,
        *,
        encounter_id: str,
        player_id: str,
        hostile_ids: list[str] | tuple[str, ...],
        trigger: CombatTrigger,
        speeds: dict[str, int],
        seed: int,
        opening_action: OpeningAction | None = None,
    ) -> "CombatEncounter":
        """Create a stable initiative order and preserve any initiating action."""
        hostiles = tuple(sorted(set(hostile_ids)))
        actors = (player_id, *hostiles)
        if not encounter_id.strip() or not player_id.strip() or not hostiles:
            raise ValueError("Encounter, player, and at least one hostile are required")
        if player_id in hostiles or len(actors) != len(set(actors)):
            raise ValueError("Combatants must have unique IDs and hostiles cannot include the player")
        if set(speeds) != set(actors) or any(not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in speeds.values()):
            raise ValueError("A non-negative integer speed is required for every combatant")
        if trigger not in ("enemy_detected_player", "player_attacked_hostile", "hostile_hit_player"):
            raise ValueError("Unsupported combat trigger")
        if trigger == "enemy_detected_player" and opening_action is not None:
            raise ValueError("Detection does not consume an opening action")
        if trigger != "enemy_detected_player" and opening_action is None:
            raise ValueError("Attack-triggered combat must preserve its initiating action")
        if opening_action is not None:
            if (not opening_action.action_id.strip() or opening_action.actor_id not in actors\n                    or opening_action.kind not in ("melee", "ranged", "ability")):
                raise ValueError("Opening action must have a valid ID and combatant")
            if opening_action.target_id not in actors or opening_action.actor_id == opening_action.target_id:
                raise ValueError("Opening action target must be another combatant")
            if trigger == "player_attacked_hostile" and (
                opening_action.actor_id != player_id or opening_action.target_id not in hostiles
            ):
                raise ValueError("Player attack trigger must target a hostile")
            if trigger == "hostile_hit_player" and (
                opening_action.actor_id not in hostiles or opening_action.target_id != player_id
            ):
                raise ValueError("Hostile hit trigger must target the player")
        def tie_key(actor_id: str) -> str:
            return hashlib.sha256(f"{seed}:{encounter_id}:{actor_id}".encode()).hexdigest()
        initiative = tuple(sorted(actors, key=lambda actor: (-speeds[actor], tie_key(actor), actor)))
        committed = [opening_action.action_id] if opening_action else []
        if opening_action:
            pivot = initiative.index(opening_action.actor_id)
            turn_order = initiative[pivot + 1:] + initiative[:pivot]
        else:
            turn_order = initiative
        return cls(
            encounter_id=encounter_id,
            player_id=player_id,
            hostile_ids=hostiles,
            trigger=trigger,
            initiative=initiative,
            turn_order=turn_order,
            committed_action_ids=committed,
        )

    @property
    def current_actor_id(self) -> str | None:
        if self.status != "active" or not self.turn_order:
            return None
        return self.turn_order[self.turn_index]

    @property
    def is_victory(self) -> bool:
        return set(self.hostile_ids).issubset(self.defeated_ids)

    def commit_action(
        self,
        *,
        action_id: str,
        actor_id: str,
        kind: CombatActionKind,
        target_id: str | None = None,
    ) -> dict[str, Any]:
        """Validate and record one turn action; effects are resolved by the rules engine."""
        if self.status != "active":
            raise ValueError("Encounter is not active")
        if not action_id.strip() or action_id in self.committed_action_ids:
            raise ValueError("Action ID must be non-empty and unique")
        if actor_id != self.current_actor_id:
            raise ValueError("Actor does not own the current turn")
        if actor_id in self.defeated_ids:
            raise ValueError("Defeated actors cannot act")
        if kind not in ("move", "melee", "ranged", "ability", "item", "interact", "defend", "wait", "flee"):
            raise ValueError("Unsupported combat action")
        actors = {self.player_id, *self.hostile_ids}
        if target_id is not None and (target_id not in actors or target_id in self.defeated_ids):
            raise ValueError("Target is not an active combatant")
        self.committed_action_ids.append(action_id)
        committed = {
            "action_id": action_id,
            "actor_id": actor_id,
            "kind": kind,
            "target_id": target_id,
            "round": self.round_number,
        }
        self.turn_index += 1
        if self.turn_index >= len(self.turn_order):
            self.round_number += 1
            self.turn_index = 0
            self.turn_order = tuple(actor for actor in self.initiative if actor not in self.defeated_ids)
        return committed

    def mark_defeated(self, actor_id: str) -> None:
        if actor_id not in (self.player_id, *self.hostile_ids):
            raise ValueError("Unknown combatant")
        if actor_id not in self.defeated_ids:
            self.defeated_ids.append(actor_id)
            self.defeated_ids.sort()
        if actor_id == self.player_id:
            self.finish("player_defeated")
        elif self.is_victory:
            self.finish("hostiles_defeated")
        elif self.status == "active" and actor_id in self.turn_order:
            old_index = self.turn_order.index(actor_id)
            remaining = tuple(x for x in self.turn_order if x not in self.defeated_ids)
            self.turn_order = remaining
            if old_index < self.turn_index:
                self.turn_index -= 1
            if self.turn_order:
                self.turn_index = min(self.turn_index, len(self.turn_order) - 1)
            else:
                self.turn_index = 0

    def finish(self, reason: CombatEndReason) -> None:
        if self.status != "active":
            raise ValueError("Encounter has already ended")
        if reason == "hostiles_defeated" and not self.is_victory:
            raise ValueError("Cannot claim victory while hostiles remain")
        if reason == "player_defeated" and self.player_id not in self.defeated_ids:
            raise ValueError("Player must be defeated before ending in defeat")
        if reason not in ("hostiles_defeated", "player_escaped", "hostiles_disengaged", "player_defeated", "scripted"):
            raise ValueError("Unsupported encounter end reason")
        self.status = "ended"
        self.end_reason = reason

    def to_dict(self) -> dict[str, Any]:
        return {
            "encounter_id": self.encounter_id,
            "player_id": self.player_id,
            "hostile_ids": list(self.hostile_ids),
            "trigger": self.trigger,
            "initiative": list(self.initiative),
            "turn_order": list(self.turn_order),
            "round_number": self.round_number,
            "turn_index": self.turn_index,
            "committed_action_ids": list(self.committed_action_ids),
            "defeated_ids": list(self.defeated_ids),
            "status": self.status,
            "end_reason": self.end_reason,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CombatEncounter":
        encounter = cls(
            encounter_id=str(data["encounter_id"]),
            player_id=str(data["player_id"]),
            hostile_ids=tuple(str(x) for x in data["hostile_ids"]),
            trigger=data["trigger"],
            initiative=tuple(str(x) for x in data["initiative"]),
            turn_order=tuple(str(x) for x in data["turn_order"]),
            round_number=int(data["round_number"]),
            turn_index=int(data["turn_index"]),
            committed_action_ids=[str(x) for x in data["committed_action_ids"]],
            defeated_ids=[str(x) for x in data["defeated_ids"]],
            status=data["status"],
            end_reason=data["end_reason"],
        )
        actors = {encounter.player_id, *encounter.hostile_ids}
        if (
            not encounter.encounter_id
            or not encounter.hostile_ids
            or len(actors) != 1 + len(encounter.hostile_ids)
            or set(encounter.initiative) != actors
            or len(encounter.initiative) != len(actors)
            or not set(encounter.turn_order).issubset(actors)
            or len(set(encounter.turn_order)) != len(encounter.turn_order)
            or not set(encounter.defeated_ids).issubset(actors)
            or len(set(encounter.committed_action_ids)) != len(encounter.committed_action_ids)
            or encounter.round_number < 1
            or not 0 <= encounter.turn_index < max(1, len(encounter.turn_order))
            or encounter.status not in ("active", "ended")
            or (encounter.status == "active" and encounter.end_reason is not None)
            or (encounter.status == "ended" and encounter.end_reason is None)
        ):
            raise ValueError("Invalid serialized combat encounter")
        return encounter
