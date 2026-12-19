"""Context-aware encounter selection; quiet/no-event outcomes are valid."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True, slots=True)
class EncounterContext:
    world_seed: int
    tick: int
    location: str
    hour: int
    environment_tags: tuple[str, ...] = ()
    player_action_tags: tuple[str, ...] = ()
    nearby_activity_tags: tuple[str, ...] = ()
    ecology_tags: tuple[str, ...] = ()
    faction_tags: tuple[str, ...] = ()
    threat_tags: tuple[str, ...] = ()
    recent_encounters: Mapping[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.tick < 0 or not 0 <= self.hour <= 23:
            raise ValueError("Tick and hour are outside valid ranges")
        if not self.location.strip():
            raise ValueError("Location is required")


@dataclass(frozen=True, slots=True)
class EncounterPattern:
    encounter_id: str
    title: str
    kind: str
    required_any: tuple[str, ...] = ()
    causal_tags: tuple[str, ...] = ()
    forbidden_tags: tuple[str, ...] = ()
    active_hours: tuple[int, int] | None = None
    base_weight: int = 1
    cooldown_ticks: int = 0
    payload: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.encounter_id.strip() or not self.title.strip() or not self.kind.strip():
            raise ValueError("Encounter identity, title, and kind are required")
        if self.base_weight < 1 or self.cooldown_ticks < 0:
            raise ValueError("Encounter weight and cooldown are invalid")
        if self.active_hours is not None:
            start, end = self.active_hours
            if not 0 <= start <= 23 or not 0 <= end <= 23:
                raise ValueError("Active hours must be between 0 and 23")


@dataclass(frozen=True, slots=True)
class EncounterDecision:
    encounter_id: str
    title: str
    kind: str
    score: int
    reasons: tuple[str, ...]
    location: str
    tick: int
    payload: Mapping[str, Any]


class EncounterDirector:
    """Selects from authored patterns using world context, not a flat random table."""

    def select(self, context: EncounterContext,
               patterns: tuple[EncounterPattern, ...] | list[EncounterPattern]
               ) -> EncounterDecision | None:
        available: list[tuple[int, str, EncounterPattern, tuple[str, ...]]] = []
        context_tags = set(
            context.environment_tags + context.player_action_tags +
            context.nearby_activity_tags + context.ecology_tags +
            context.faction_tags + context.threat_tags
        )
        for pattern in patterns:
            if context_tags.intersection(pattern.forbidden_tags):
                continue
            previous_tick = context.recent_encounters.get(pattern.encounter_id)
            if previous_tick is not None and context.tick - previous_tick <= pattern.cooldown_ticks:
                continue
            triggers = context_tags.intersection(pattern.required_any)
            causes = context_tags.intersection(pattern.causal_tags)
            if pattern.required_any and not triggers and not causes:
                continue
            if not pattern.required_any and not pattern.causal_tags:
                continue
            reasons: list[str] = []
            score = pattern.base_weight
            if triggers:
                score += 4 * len(triggers)
                reasons.extend(f"trigger:{tag}" for tag in sorted(triggers))
            if causes:
                score += 3 * len(causes)
                reasons.extend(f"cause:{tag}" for tag in sorted(causes))
            if pattern.active_hours is not None:
                start, end = pattern.active_hours
                active = (start <= context.hour <= end) if start <= end else (context.hour >= start or context.hour <= end)
                if not active:
                    continue
                score += 2
                reasons.append("time_window")
            # Stable tie-breaker keeps the same context reproducible across runs.
            tie = hashlib.sha256(
                f"{context.world_seed}:{context.tick}:{pattern.encounter_id}".encode()
            ).hexdigest()
            available.append((score, tie, pattern, tuple(reasons)))
        if not available:
            return None
        score, _, pattern, reasons = sorted(
            available, key=lambda item: (-item[0], item[1], item[2].encounter_id)
        )[0]
        return EncounterDecision(
            pattern.encounter_id, pattern.title, pattern.kind, score, reasons,
            context.location, context.tick, dict(pattern.payload)
        )
