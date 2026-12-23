"""Compose deterministic world ticks with the atomic persistence journal."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping

from .world_tick import WorldTickEngine, WorldTickReport, WorldTickRequest
from .world_tick_journal import WorldTickJournal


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
        journal: WorldTickJournal,
        engine: WorldTickEngine | None = None,
    ) -> None:
        self.journal = journal
        self.engine = engine or WorldTickEngine()

    def advance(
        self,
        world_id: str,
        request: WorldTickRequest,
        current_state: Mapping[str, Any],
    ) -> WorldTickExecution:
        if not isinstance(world_id, str) or not world_id.strip():
            raise ValueError("World ID must be a non-empty string")
        if not isinstance(current_state, Mapping):
            raise ValueError("Current world state must be a mapping")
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
            "tick": report.tick,
            "habitats": [asdict(item) for item in report.habitat_states],
            "recent_encounters": dict(report.recent_encounters),
        })
        committed = self.journal.commit(
            world_id=world_id,
            tick=request.tick,
            request=asdict(request),
            report=asdict(report),
            state=next_state,
        )
        return WorldTickExecution(report=report, state=next_state, commit=committed)
