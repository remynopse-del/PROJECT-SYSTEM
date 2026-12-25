"""Persistent campaign and short-lived expedition contracts for dungeon adapters.

This module is deliberately engine-neutral. It does not set XP thresholds,
death-loss rules, rank requirements, or familiar combat effects. It defines
state boundaries and the one-player-action/one-world-turn contract only.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal

from project_system.familiars import FamiliarProgression

ExpeditionStatus = Literal["active", "extracted", "dead"]


class ProgressionStateError(ValueError):
    """Invalid campaign, expedition, or action transition."""


@dataclass(frozen=True, slots=True)
class AdventurerProgression:
    """Long-lived character state; never reset by starting a new expedition."""

    character_id: str
    rank: str = "normal"
    essence_slots: tuple[str | None, ...] = (None, None, None, None)
    attributes: tuple[tuple[str, int], ...] = ()
    familiar: FamiliarProgression | None = None
    discoveries: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.character_id, str) or not self.character_id.strip():
            raise ProgressionStateError("character_id must not be empty")
        if len(self.essence_slots) != 4:
            raise ProgressionStateError("An adventurer must have exactly four essence slots")
        if len({name for name, _ in self.attributes}) != len(self.attributes):
            raise ProgressionStateError("Attribute names must be unique")
        if any(not name or isinstance(value, bool) or not isinstance(value, int) for name, value in self.attributes):
            raise ProgressionStateError("Attributes require names and integer values")


@dataclass(frozen=True, slots=True)
class ExpeditionProgression:
    """Temporary run state; discarded or archived independently of the adventurer."""

    expedition_id: str
    seed: int
    floor: int = 1
    expedition_level: int = 1
    experience: int = 0
    world_turn: int = 0
    status: ExpeditionStatus = "active"
    applied_xp_event_ids: tuple[str, ...] = ()
    xp_event_records: tuple[tuple[str, int], ...] = ()
    resolved_action_ids: tuple[str, ...] = ()
    action_resolutions: tuple[tuple[str, str, str | None, int], ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.expedition_id, str) or not self.expedition_id.strip():
            raise ProgressionStateError("expedition_id must not be empty")
        if isinstance(self.seed, bool) or not isinstance(self.seed, int) or self.seed < 0:
            raise ProgressionStateError("seed must be a non-negative integer")
        if self.floor < 1 or self.expedition_level < 1 or self.experience < 0 or self.world_turn < 0:
            raise ProgressionStateError("Expedition counters are outside their valid range")
        if self.status not in ("active", "extracted", "dead"):
            raise ProgressionStateError("Unknown expedition status")


@dataclass(frozen=True, slots=True)
class ActionResolution:
    """One committed player action and its optional bounded companion sub-action."""

    action_id: str
    action_kind: str
    world_turn: int
    companion_action: str | None = None


def inspect_without_turn(state: ExpeditionProgression) -> ExpeditionProgression:
    """Inspection is informational: it returns the same state and spends no turn."""
    return state


def resolve_player_action(
    state: ExpeditionProgression,
    *,
    action_id: str,
    action_kind: str,
    companion_action: str | None = None,
) -> tuple[ExpeditionProgression, ActionResolution]:
    """Commit one player action as exactly one world turn.

    A companion may perform at most one bounded sub-action in that same turn.
    This function does not simulate combat; the game adapter resolves the
    returned action record in its established actor order.
    """
    if state.status != "active":
        raise ProgressionStateError("Cannot act in a finished expedition")
    if not isinstance(action_id, str) or not action_id.strip() or not isinstance(action_kind, str) or not action_kind.strip():
        raise ProgressionStateError("action_id and action_kind must be non-empty strings")
    if action_kind == "inspect":
        raise ProgressionStateError("Inspection is informational; use inspect_without_turn")
    if companion_action is not None and (not isinstance(companion_action, str) or not companion_action.strip()):
        raise ProgressionStateError("companion_action must be a non-empty string when supplied")
    if action_id in state.resolved_action_ids:
        # Idempotent replay: reject changed payloads and return the original result.
        original = next(item for item in state.action_resolutions if item[0] == action_id)
        if original[1] != action_kind or original[2] != companion_action:
            raise ProgressionStateError("Replayed action_id has a conflicting action payload")
        return state, ActionResolution(
            action_id=original[0],
            action_kind=original[1],
            world_turn=original[3],
            companion_action=original[2],
        )

    next_turn = state.world_turn + 1
    updated = replace(
        state,
        world_turn=next_turn,
        resolved_action_ids=state.resolved_action_ids + (action_id,),
        action_resolutions=state.action_resolutions + ((action_id, action_kind, companion_action, next_turn),),
    )
    return updated, ActionResolution(
        action_id=action_id,
        action_kind=action_kind,
        world_turn=next_turn,
        companion_action=companion_action,
    )


def award_expedition_xp(
    state: ExpeditionProgression, *, event_id: str, amount: int
) -> ExpeditionProgression:
    """Apply an XP event once; level thresholds are intentionally not defined here."""
    if state.status != "active":
        raise ProgressionStateError("Cannot award expedition XP after the expedition ends")
    if not isinstance(event_id, str) or not event_id.strip():
        raise ProgressionStateError("event_id must be a non-empty string")
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise ProgressionStateError("XP amount must be a non-negative integer")
    if event_id in state.applied_xp_event_ids:
        original = next(item for item in state.xp_event_records if item[0] == event_id)
        if original[1] != amount:
            raise ProgressionStateError("Replayed XP event_id has a conflicting amount")
        return state
    return replace(
        state,
        experience=state.experience + amount,
        applied_xp_event_ids=state.applied_xp_event_ids + (event_id,),
        xp_event_records=state.xp_event_records + ((event_id, amount),),
    )


def finish_expedition(
    state: ExpeditionProgression, *, outcome: Literal["extracted", "dead"]
) -> ExpeditionProgression:
    """Close a run without mutating persistent adventurer progression."""
    if state.status != "active":
        raise ProgressionStateError("Expedition is already finished")
    if outcome not in ("extracted", "dead"):
        raise ProgressionStateError("Outcome must be extracted or dead")
    return replace(state, status=outcome)


def start_expedition(*, expedition_id: str, seed: int) -> ExpeditionProgression:
    """Create fresh run state; callers retain the separate adventurer record."""
    return ExpeditionProgression(expedition_id=expedition_id, seed=seed)
