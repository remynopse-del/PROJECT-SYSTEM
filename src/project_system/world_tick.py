"""Deterministic orchestration for one autonomous world-simulation tick.

This module composes the existing ecology, NPC-goal, and encounter engines.
It is deliberately pure at the orchestration boundary: callers persist the
returned habitat states and encounter cooldown map only after accepting the
report. It never calls an LLM, network service, or external tool.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Mapping

from .ecology import EcologyEngine, EcologyReport, HabitatState
from .encounters import (
    EncounterContext,
    EncounterDecision,
    EncounterDirector,
    EncounterPattern,
)
from .npc import NPCContext, NPCDecision, NPCDecisionEngine, NPCGoal, NPCProfile


@dataclass(frozen=True, slots=True)
class NPCAgent:
    """An NPC's authored profile, local context, and available goal policies."""

    profile: NPCProfile
    context: NPCContext
    goals: tuple[NPCGoal, ...] = ()


@dataclass(frozen=True, slots=True)
class WorldTickRequest:
    """All bounded inputs needed to calculate one world tick."""

    world_seed: int
    tick: int
    hour: int
    location: str
    habitats: tuple[HabitatState, ...] = ()
    npcs: tuple[NPCAgent, ...] = ()
    encounter_patterns: tuple[EncounterPattern, ...] = ()
    environment_tags: tuple[str, ...] = ()
    player_action_tags: tuple[str, ...] = ()
    nearby_activity_tags: tuple[str, ...] = ()
    faction_tags: tuple[str, ...] = ()
    threat_tags: tuple[str, ...] = ()
    recent_encounters: Mapping[str, int] = field(default_factory=dict)
    seasonal_growth_per_1000: int = 0

    def __post_init__(self) -> None:
        if self.tick < 0 or not 0 <= self.hour <= 23 or not self.location.strip():
            raise ValueError("World tick, hour, and location are invalid")
        if not -1000 <= self.seasonal_growth_per_1000 <= 1000:
            raise ValueError("Seasonal growth modifier must be between -1000 and 1000")
        habitat_ids = [item.habitat_id for item in self.habitats]
        npc_ids = [item.profile.npc_id for item in self.npcs]
        pattern_ids = [item.encounter_id for item in self.encounter_patterns]
        if len(habitat_ids) != len(set(habitat_ids)):
            raise ValueError("Habitat IDs must be unique within a world tick")
        if len(npc_ids) != len(set(npc_ids)):
            raise ValueError("NPC IDs must be unique within a world tick")
        if len(pattern_ids) != len(set(pattern_ids)):
            raise ValueError("Encounter pattern IDs must be unique within a world tick")
        if any(tick < 0 or tick > self.tick for tick in self.recent_encounters.values()):
            raise ValueError("Recent encounter ticks must be between zero and the current tick")


@dataclass(frozen=True, slots=True)
class WorldTickReport:
    """Deterministic outputs; absence of an encounter is a valid quiet tick."""

    tick: int
    habitat_states: tuple[HabitatState, ...]
    ecology_reports: tuple[EcologyReport, ...]
    npc_decisions: tuple[NPCDecision, ...]
    encounter: EncounterDecision | None
    recent_encounters: Mapping[str, int]

    @property
    def is_quiet(self) -> bool:
        return self.encounter is None


class WorldTickEngine:
    """Coordinates background ecology, independent NPCs, and causal encounters."""

    def __init__(self) -> None:
        self._ecology = EcologyEngine()
        self._npc = NPCDecisionEngine()
        self._encounters = EncounterDirector()

    def advance(self, request: WorldTickRequest) -> WorldTickReport:
        ecology_pairs = [
            self._ecology.advance(
                habitat,
                seasonal_growth_per_1000=request.seasonal_growth_per_1000,
            )
            for habitat in sorted(request.habitats, key=lambda item: item.habitat_id)
        ]
        habitat_states = tuple(pair[0] for pair in ecology_pairs)
        ecology_reports = tuple(pair[1] for pair in ecology_pairs)
        ecology_tags = {
            tag for report in ecology_reports for tag in report.encounter_tags
        }

        shared_npc_tags = set(
            request.environment_tags
            + request.player_action_tags
            + request.nearby_activity_tags
            + request.faction_tags
            + request.threat_tags
        ) | ecology_tags
        npc_decisions: list[NPCDecision] = []
        for actor in sorted(request.npcs, key=lambda item: item.profile.npc_id):
            local_context = replace(
                actor.context,
                tick=request.tick,
                hour=request.hour,
                tags=tuple(sorted(set(actor.context.tags) | shared_npc_tags)),
            )
            npc_decisions.append(
                self._npc.decide(actor.profile, local_context, actor.goals)
            )

        encounter_context = EncounterContext(
            world_seed=request.world_seed,
            tick=request.tick,
            location=request.location,
            hour=request.hour,
            environment_tags=request.environment_tags,
            player_action_tags=request.player_action_tags,
            nearby_activity_tags=request.nearby_activity_tags,
            ecology_tags=tuple(sorted(ecology_tags)),
            faction_tags=request.faction_tags,
            threat_tags=request.threat_tags,
            recent_encounters=dict(request.recent_encounters),
        )
        encounter = self._encounters.select(
            encounter_context, request.encounter_patterns
        )
        recent = dict(request.recent_encounters)
        if encounter is not None:
            recent[encounter.encounter_id] = request.tick

        return WorldTickReport(
            tick=request.tick,
            habitat_states=habitat_states,
            ecology_reports=ecology_reports,
            npc_decisions=tuple(npc_decisions),
            encounter=encounter,
            recent_encounters=dict(sorted(recent.items())),
        )
