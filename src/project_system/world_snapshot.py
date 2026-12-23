"""Versioned, JSON-compatible snapshots for complete authored world state."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Mapping

from .ecology import HabitatState, SpeciesPopulation
from .encounters import EncounterPattern
from .npc import NPCContext, NPCGoal, NPCMemory, NPCProfile
from .world_tick import NPCAgent, WorldTickReport, WorldTickRequest


def _object(value: Any, name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{name} must be an object")
    return value


def _array(value: Any, name: str) -> tuple[Any, ...]:
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{name} must be an array")
    return tuple(value)


def _string(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _integer(value: Any, name: str, *, minimum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return value


def _strings(value: Any, name: str) -> tuple[str, ...]:
    items = _array(value, name)
    if any(not isinstance(item, str) for item in items):
        raise ValueError(f"{name} must contain only strings")
    return items


def _hours(value: Any) -> tuple[int, int] | None:
    if value is None:
        return None
    items = _array(value, "active_hours")
    if len(items) != 2:
        raise ValueError("active_hours must contain a start and end hour")
    return (
        _integer(items[0], "active_hours start"),
        _integer(items[1], "active_hours end"),
    )


def _species_from_dict(value: Any) -> SpeciesPopulation:
    item = _object(value, "species")
    return SpeciesPopulation(
        species_id=_string(item.get("species_id"), "species_id"),
        population=_integer(item.get("population"), "population", minimum=0),
        carrying_capacity=_integer(item.get("carrying_capacity"), "carrying_capacity", minimum=1),
        birth_rate_per_1000=_integer(item.get("birth_rate_per_1000"), "birth_rate_per_1000", minimum=0),
        mortality_per_1000=_integer(item.get("mortality_per_1000"), "mortality_per_1000", minimum=0),
        food_need=_integer(item.get("food_need", 1), "food_need", minimum=0),
        water_need=_integer(item.get("water_need", 1), "water_need", minimum=0),
    )


def _habitat_from_dict(value: Any) -> HabitatState:
    item = _object(value, "habitat")
    return HabitatState(
        habitat_id=_string(item.get("habitat_id"), "habitat_id"),
        food=_integer(item.get("food"), "food", minimum=0),
        water=_integer(item.get("water"), "water", minimum=0),
        species=tuple(_species_from_dict(entry) for entry in _array(item.get("species", []), "species")),
        season=_string(item.get("season", "temperate"), "season"),
    )


def _npc_profile_from_dict(value: Any) -> NPCProfile:
    item = _object(value, "npc profile")
    memories = []
    for raw in _array(item.get("memories", []), "memories"):
        memory = _object(raw, "memory")
        memories.append(NPCMemory(
            tick=_integer(memory.get("tick"), "memory tick", minimum=0),
            category=_string(memory.get("category"), "memory category"),
            summary=_string(memory.get("summary"), "memory summary"),
            tags=_strings(memory.get("tags", []), "memory tags"),
        ))
    faction_id = item.get("faction_id")
    if faction_id is not None and not isinstance(faction_id, str):
        raise ValueError("faction_id must be a string or null")
    return NPCProfile(
        npc_id=_string(item.get("npc_id"), "npc_id"),
        role=_string(item.get("role"), "role"),
        faction_id=faction_id,
        traits=_strings(item.get("traits", []), "traits"),
        memories=tuple(memories),
    )


def _npc_context_from_dict(value: Any) -> NPCContext:
    item = _object(value, "npc context")
    needs = _object(item.get("needs", {}), "needs")
    return NPCContext(
        tick=_integer(item.get("tick"), "context tick", minimum=0),
        hour=_integer(item.get("hour"), "context hour", minimum=0),
        location=_string(item.get("location"), "context location"),
        tags=_strings(item.get("tags", []), "context tags"),
        faction_orders=_strings(item.get("faction_orders", []), "faction_orders"),
        known_facts=_strings(item.get("known_facts", []), "known_facts"),
        health_ratio=float(item.get("health_ratio", 1.0)),
        needs={str(key): float(value) for key, value in needs.items()},
    )


def _npc_goal_from_dict(value: Any) -> NPCGoal:
    item = _object(value, "npc goal")
    thresholds = _object(item.get("need_thresholds", {}), "need_thresholds")
    target = item.get("target")
    if target is not None and not isinstance(target, str):
        raise ValueError("NPC goal target must be a string or null")
    return NPCGoal(
        goal_id=_string(item.get("goal_id"), "goal_id"),
        action=_string(item.get("action"), "action"),
        priority=_integer(item.get("priority"), "priority", minimum=0),
        required_tags=_strings(item.get("required_tags", []), "required_tags"),
        forbidden_tags=_strings(item.get("forbidden_tags", []), "forbidden_tags"),
        required_orders=_strings(item.get("required_orders", []), "required_orders"),
        required_facts=_strings(item.get("required_facts", []), "required_facts"),
        min_health_ratio=float(item.get("min_health_ratio", 0.0)),
        max_health_ratio=float(item.get("max_health_ratio", 1.0)),
        need_thresholds={str(key): float(value) for key, value in thresholds.items()},
        active_hours=_hours(item.get("active_hours")),
        target=target if isinstance(target, str) else None,
    )


def _npc_from_dict(value: Any) -> NPCAgent:
    item = _object(value, "npc")
    return NPCAgent(
        profile=_npc_profile_from_dict(item.get("profile")),
        context=_npc_context_from_dict(item.get("context")),
        goals=tuple(_npc_goal_from_dict(goal) for goal in _array(item.get("goals", []), "goals")),
    )


def _pattern_from_dict(value: Any) -> EncounterPattern:
    item = _object(value, "encounter pattern")
    payload = _object(item.get("payload", {}), "encounter payload")
    return EncounterPattern(
        encounter_id=_string(item.get("encounter_id"), "encounter_id"),
        title=_string(item.get("title"), "encounter title"),
        kind=_string(item.get("kind"), "encounter kind"),
        required_any=_strings(item.get("required_any", []), "required_any"),
        causal_tags=_strings(item.get("causal_tags", []), "causal_tags"),
        forbidden_tags=_strings(item.get("forbidden_tags", []), "forbidden_tags"),
        active_hours=_hours(item.get("active_hours")),
        base_weight=_integer(item.get("base_weight", 1), "base_weight", minimum=1),
        cooldown_ticks=_integer(item.get("cooldown_ticks", 0), "cooldown_ticks", minimum=0),
        payload=dict(payload),
    )


@dataclass(frozen=True, slots=True)
class WorldSnapshot:
    """Complete version-1 authored world snapshot, ready for tick recovery."""

    world_id: str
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
    extras: Mapping[str, Any] = field(default_factory=dict)
    schema_version: int = 1

    def __post_init__(self) -> None:
        _string(self.world_id, "world_id")
        _string(self.location, "location")
        _integer(self.world_seed, "world_seed")
        _integer(self.tick, "tick", minimum=-1)
        if not 0 <= _integer(self.hour, "hour", minimum=0) <= 23:
            raise ValueError("Snapshot hour must be between 0 and 23")
        if _integer(self.schema_version, "schema_version", minimum=1) != 1:
            raise ValueError("Unsupported world snapshot schema version")
        if not -1000 <= _integer(self.seasonal_growth_per_1000, "seasonal_growth_per_1000") <= 1000:
            raise ValueError("Seasonal growth modifier must be between -1000 and 1000")
        if any(not isinstance(tag, str) for tag in (
            self.environment_tags + self.player_action_tags + self.nearby_activity_tags
            + self.faction_tags + self.threat_tags
        )):
            raise ValueError("World tags must be strings")
        for encounter_id, encounter_tick in self.recent_encounters.items():
            if not isinstance(encounter_id, str) or isinstance(encounter_tick, bool) or not isinstance(encounter_tick, int):
                raise ValueError("Recent encounter entries must map IDs to integer ticks")
            if not 0 <= encounter_tick <= self.tick:
                raise ValueError("Recent encounter ticks cannot be in the future")
        if not isinstance(self.extras, Mapping):
            raise ValueError("Snapshot extras must be a mapping")

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible, versioned snapshot with unknown extras preserved."""
        result = dict(self.extras)
        result.update({
            "schema_version": 1,
            "world_id": self.world_id,
            "world_seed": self.world_seed,
            "tick": self.tick,
            "hour": self.hour,
            "location": self.location,
            "habitats": [asdict(item) for item in self.habitats],
            "npcs": [asdict(item) for item in self.npcs],
            "encounter_patterns": [asdict(item) for item in self.encounter_patterns],
            "environment_tags": list(self.environment_tags),
            "player_action_tags": list(self.player_action_tags),
            "nearby_activity_tags": list(self.nearby_activity_tags),
            "faction_tags": list(self.faction_tags),
            "threat_tags": list(self.threat_tags),
            "recent_encounters": dict(self.recent_encounters),
            "seasonal_growth_per_1000": self.seasonal_growth_per_1000,
        })
        return result

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> WorldSnapshot:
        """Validate and reconstruct a snapshot from JSON-decoded data."""
        item = _object(value, "world snapshot")
        version = _integer(item.get("schema_version"), "schema_version", minimum=1)
        if version != 1:
            raise ValueError(f"Unsupported world snapshot schema version: {version}")
        known = {
            "schema_version", "world_id", "world_seed", "tick", "hour", "location",
            "habitats", "npcs", "encounter_patterns", "environment_tags",
            "player_action_tags", "nearby_activity_tags", "faction_tags", "threat_tags",
            "recent_encounters", "seasonal_growth_per_1000",
        }
        recent = _object(item.get("recent_encounters", {}), "recent_encounters")
        return cls(
            world_id=_string(item.get("world_id"), "world_id"),
            world_seed=_integer(item.get("world_seed"), "world_seed"),
            tick=_integer(item.get("tick"), "tick", minimum=-1),
            hour=_integer(item.get("hour"), "hour", minimum=0),
            location=_string(item.get("location"), "location"),
            habitats=tuple(_habitat_from_dict(entry) for entry in _array(item.get("habitats", []), "habitats")),
            npcs=tuple(_npc_from_dict(entry) for entry in _array(item.get("npcs", []), "npcs")),
            encounter_patterns=tuple(_pattern_from_dict(entry) for entry in _array(item.get("encounter_patterns", []), "encounter_patterns")),
            environment_tags=_strings(item.get("environment_tags", []), "environment_tags"),
            player_action_tags=_strings(item.get("player_action_tags", []), "player_action_tags"),
            nearby_activity_tags=_strings(item.get("nearby_activity_tags", []), "nearby_activity_tags"),
            faction_tags=_strings(item.get("faction_tags", []), "faction_tags"),
            threat_tags=_strings(item.get("threat_tags", []), "threat_tags"),
            recent_encounters={str(key): _integer(entry, f"recent_encounters.{key}", minimum=0) for key, entry in recent.items()},
            seasonal_growth_per_1000=_integer(item.get("seasonal_growth_per_1000", 0), "seasonal_growth_per_1000"),
            extras={key: entry for key, entry in item.items() if key not in known},
            schema_version=version,
        )

    def to_request(
        self,
        *,
        hour: int | None = None,
        player_action_tags: tuple[str, ...] | None = None,
    ) -> WorldTickRequest:
        """Build the next tick request, optionally supplying a new hour/action."""
        return WorldTickRequest(
            world_seed=self.world_seed,
            tick=self.tick + 1,
            hour=self.hour if hour is None else hour,
            location=self.location,
            habitats=self.habitats,
            npcs=self.npcs,
            encounter_patterns=self.encounter_patterns,
            environment_tags=self.environment_tags,
            player_action_tags=self.player_action_tags if player_action_tags is None else player_action_tags,
            nearby_activity_tags=self.nearby_activity_tags,
            faction_tags=self.faction_tags,
            threat_tags=self.threat_tags,
            recent_encounters=dict(self.recent_encounters),
            seasonal_growth_per_1000=self.seasonal_growth_per_1000,
        )

    def apply(self, request: WorldTickRequest, report: WorldTickReport) -> WorldSnapshot:
        """Return the next snapshot, consuming the one-tick player action tags."""
        if request.tick != self.tick + 1 or report.tick != request.tick:
            raise ValueError("Request and report must advance this snapshot by exactly one tick")
        return replace(
            self,
            tick=report.tick,
            hour=request.hour,
            location=request.location,
            habitats=report.habitat_states,
            player_action_tags=(),
            recent_encounters=dict(report.recent_encounters),
        )
