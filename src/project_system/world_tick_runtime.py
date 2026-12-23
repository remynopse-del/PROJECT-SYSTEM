"""Compose deterministic world ticks with the atomic persistence journal."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping, Protocol

from .world_tick import WorldTickEngine, WorldTickReport, WorldTickRequest
from .world_snapshot import WorldSnapshot


class WorldTickJournalPort(Protocol):
    """Minimal persistence interface used by the deterministic tick runtime."""

    def commit(
        self,
        world_id: str,
        tick: int,
        request: Mapping[str, Any],
        report: Mapping[str, Any],
        state: Mapping[str, Any],
    ) -> dict[str, Any]: ...

    def load_state(self, world_id: str) -> dict[str, Any] | None: ...


@dataclass(frozen=True, slots=True)
class WorldTickExecution:
    """The calculated report and the exact state snapshot committed for it."""

    report: WorldTickReport
    state: dict[str, Any]
    commit: dict[str, Any]


class WorldTickRuntime:
    """Run and persist one deterministic tick without scheduling or AI calls.

    The caller owns the complete input snapshot and must provide the next
    sequential tick. The runtime advances habitats and encounter cooldowns,
    preserving other caller-owned state fields unchanged.
    """

    def __init__(
        self,
        journal: WorldTickJournalPort,
        engine: WorldTickEngine | None = None,
    ) -> None:
        self.journal = journal
        self.engine = engine or WorldTickEngine()

    def advance(
        self,
        world_id: str,
        request: WorldTickRequest,
        current_state: Mapping[str, Any],
        *,
        action_ids: tuple[str, ...] = (),
    ) -> WorldTickExecution:
        if not isinstance(world_id, str) or not world_id.strip():
            raise ValueError("World ID must be a non-empty string")
        if not isinstance(current_state, Mapping):
            raise ValueError("Current world state must be a mapping")
        schema_version = current_state.get("schema_version", 1)
        if isinstance(schema_version, bool) or schema_version != 1:
            raise ValueError("Unsupported world snapshot schema version")
        state_tick = current_state.get("tick")
        if isinstance(state_tick, bool) or not isinstance(state_tick, int):
            raise ValueError("Current world state must contain an integer tick")
        if request.tick != state_tick + 1:
            raise ValueError("Request tick must be exactly one greater than current state tick")
        if "world_id" in current_state and current_state["world_id"] != world_id:
            raise ValueError("World state ID does not match the requested world")
        if "world_seed" in current_state and current_state["world_seed"] != request.world_seed:
            raise ValueError("World state seed does not match the tick request")

        # Calculate before persistence. The engine is deterministic and does
        # not mutate the caller's request or state snapshot.
        report = self.engine.advance(request)
        next_state = dict(current_state)
        next_state.update({
            "schema_version": 1,
            "world_id": world_id,
            "world_seed": request.world_seed,
            "tick": report.tick,
            "hour": request.hour,
            "location": request.location,
            "habitats": [asdict(item) for item in report.habitat_states],
            "npcs": [asdict(item) for item in request.npcs],
            "encounter_patterns": [asdict(item) for item in request.encounter_patterns],
            "environment_tags": list(request.environment_tags),
            "player_action_tags": [],
            "nearby_activity_tags": list(request.nearby_activity_tags),
            "faction_tags": list(request.faction_tags),
            "threat_tags": list(request.threat_tags),
            "recent_encounters": dict(report.recent_encounters),
            "seasonal_growth_per_1000": request.seasonal_growth_per_1000,
        })
        request_payload = asdict(request)
        request_payload["action_ids"] = list(action_ids)
        committed = self.journal.commit(
            world_id=world_id,
            tick=request.tick,
            request=request_payload,
            report=asdict(report),
            state=next_state,
        )
        return WorldTickExecution(report=report, state=next_state, commit=committed)

    def advance_snapshot(
        self,
        snapshot: WorldSnapshot,
        *,
        hour: int | None = None,
        player_action_tags: tuple[str, ...] | None = None,
        action_ids: tuple[str, ...] = (),
    ) -> tuple[WorldTickExecution, WorldSnapshot]:
        """Advance a recovered typed snapshot and return its typed successor."""
        request = snapshot.to_request(hour=hour, player_action_tags=player_action_tags)
        execution = self.advance(
            snapshot.world_id, request, snapshot.to_dict(), action_ids=action_ids
        )
        next_snapshot = WorldSnapshot.from_dict(execution.state)
        return execution, next_snapshot
