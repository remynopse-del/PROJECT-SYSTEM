"""Persistent familiar identity and non-combat progression state.

Combat actions remain the responsibility of the game engine's actor scheduler.
This module records the familiar's durable state and player command preference.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal

FamiliarCommand = Literal["follow", "hold", "guard"]
FamiliarStatus = Literal["active", "incapacitated"]


class FamiliarStateError(ValueError):
    """Invalid familiar state transition."""


@dataclass(frozen=True, slots=True)
class FamiliarProgression:
    familiar_id: str
    species_id: str
    bond: int = 0
    growth: int = 0
    health: int = 1
    max_health: int = 1
    command: FamiliarCommand = "follow"
    status: FamiliarStatus = "active"
    evolution_stage: str = "base"
    unlocked_abilities: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.familiar_id, str) or not self.familiar_id.strip():
            raise FamiliarStateError("familiar_id must be a non-empty string")
        if not isinstance(self.species_id, str) or not self.species_id.strip():
            raise FamiliarStateError("species_id must be a non-empty string")
        for name, value in (
            ("bond", self.bond),
            ("growth", self.growth),
            ("health", self.health),
            ("max_health", self.max_health),
        ):
            if isinstance(value, bool) or not isinstance(value, int):
                raise FamiliarStateError(f"{name} must be an integer")
        if not 0 <= self.bond <= 100:
            raise FamiliarStateError("bond must be between 0 and 100")
        if self.growth < 0:
            raise FamiliarStateError("growth cannot be negative")
        if self.max_health < 1 or not 0 <= self.health <= self.max_health:
            raise FamiliarStateError("health must be within max_health")
        if self.command not in ("follow", "hold", "guard"):
            raise FamiliarStateError("Unknown familiar command")
        if self.status not in ("active", "incapacitated"):
            raise FamiliarStateError("Unknown familiar status")
        if self.status == "active" and self.health == 0:
            raise FamiliarStateError("An active familiar must have health")
        if self.status == "incapacitated" and self.health != 0:
            raise FamiliarStateError("An incapacitated familiar must have zero health")
        if not isinstance(self.evolution_stage, str) or not self.evolution_stage.strip():
            raise FamiliarStateError("evolution_stage must be a non-empty string")
        if not isinstance(self.unlocked_abilities, tuple):
            raise FamiliarStateError("unlocked_abilities must be a tuple")
        if any(not isinstance(item, str) or not item.strip() for item in self.unlocked_abilities):
            raise FamiliarStateError("Ability IDs must be non-empty strings")
        if len(set(self.unlocked_abilities)) != len(self.unlocked_abilities):
            raise FamiliarStateError("Unlocked familiar abilities must be unique")


def set_familiar_command(
    familiar: FamiliarProgression, *, command: FamiliarCommand
) -> FamiliarProgression:
    if familiar.status != "active":
        raise FamiliarStateError("An incapacitated familiar cannot receive commands")
    if command not in ("follow", "hold", "guard"):
        raise FamiliarStateError("Unknown familiar command")
    return replace(familiar, command=command)


def damage_familiar(
    familiar: FamiliarProgression, *, amount: int
) -> FamiliarProgression:
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise FamiliarStateError("Damage must be a non-negative integer")
    if familiar.status != "active":
        raise FamiliarStateError("An incapacitated familiar cannot take further damage")
    remaining = max(0, familiar.health - amount)
    if remaining == 0:
        return replace(familiar, health=0, status="incapacitated")
    return replace(familiar, health=remaining)


def recover_familiar(
    familiar: FamiliarProgression, *, amount: int
) -> FamiliarProgression:
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 1:
        raise FamiliarStateError("Recovery must be a positive integer")
    if familiar.status != "incapacitated":
        raise FamiliarStateError("Only an incapacitated familiar uses recovery")
    return replace(
        familiar,
        health=min(familiar.max_health, amount),
        status="active",
    )


def add_familiar_bond(
    familiar: FamiliarProgression, *, amount: int
) -> FamiliarProgression:
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise FamiliarStateError("Bond increase must be a non-negative integer")
    return replace(familiar, bond=min(100, familiar.bond + amount))


def award_familiar_growth(
    familiar: FamiliarProgression, *, amount: int
) -> FamiliarProgression:
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise FamiliarStateError("Growth must be a non-negative integer")
    return replace(familiar, growth=familiar.growth + amount)
