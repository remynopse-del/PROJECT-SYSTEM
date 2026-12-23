"""Deterministic goal-based NPC decision policies and bounded memory."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Mapping


@dataclass(frozen=True, slots=True)
class NPCMemory:
    tick: int
    category: str
    summary: str
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.tick < 0 or not self.category.strip() or not self.summary.strip():
            raise ValueError("NPC memory needs a valid tick, category, and summary")

    def to_dict(self) -> dict:
        return {
            "tick": self.tick,
            "category": self.category,
            "summary": self.summary,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> "NPCMemory":
        if not isinstance(data, Mapping):
            raise ValueError("NPC memory data must be an object")
        tick, category, summary, tags = (
            data.get("tick"), data.get("category"), data.get("summary"), data.get("tags", [])
        )
        if isinstance(tick, bool) or not isinstance(tick, int):
            raise ValueError("NPC memory tick must be an integer")
        if not isinstance(category, str) or not isinstance(summary, str):
            raise ValueError("NPC memory category and summary must be strings")
        if not isinstance(tags, (list, tuple)) or any(not isinstance(tag, str) for tag in tags):
            raise ValueError("NPC memory tags must be strings")
        return cls(tick, category, summary, tuple(tags))


@dataclass(frozen=True, slots=True)
class NPCProfile:
    npc_id: str
    role: str
    faction_id: str | None = None
    traits: tuple[str, ...] = ()
    memories: tuple[NPCMemory, ...] = ()

    def __post_init__(self) -> None:
        if not self.npc_id.strip() or not self.role.strip():
            raise ValueError("NPC ID and role are required")
        if tuple(sorted(self.memories, key=lambda m: m.tick)) != self.memories:
            raise ValueError("NPC memories must be ordered by tick")

    def to_dict(self) -> dict:
        """Return a JSON-compatible snapshot of this NPC's private profile."""
        return {
            "npc_id": self.npc_id,
            "role": self.role,
            "faction_id": self.faction_id,
            "traits": list(self.traits),
            "memories": [memory.to_dict() for memory in self.memories],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> "NPCProfile":
        if not isinstance(data, Mapping):
            raise ValueError("NPC profile data must be an object")
        npc_id, role = data.get("npc_id"), data.get("role")
        faction_id = data.get("faction_id")
        traits, memories = data.get("traits", []), data.get("memories", [])
        if not isinstance(npc_id, str) or not isinstance(role, str):
            raise ValueError("NPC profile ID and role must be strings")
        if faction_id is not None and not isinstance(faction_id, str):
            raise ValueError("NPC faction ID must be a string or null")
        if not isinstance(traits, (list, tuple)) or any(not isinstance(x, str) for x in traits):
            raise ValueError("NPC traits must be strings")
        if not isinstance(memories, (list, tuple)):
            raise ValueError("NPC memories must be a list")
        return cls(
            npc_id=npc_id,
            role=role,
            faction_id=faction_id,
            traits=tuple(traits),
            memories=tuple(NPCMemory.from_dict(item) for item in memories),
        )


@dataclass(frozen=True, slots=True)
class NPCContext:
    tick: int
    hour: int
    location: str
    tags: tuple[str, ...] = ()
    faction_orders: tuple[str, ...] = ()
    known_facts: tuple[str, ...] = ()
    health_ratio: float = 1.0
    needs: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.tick < 0 or not 0 <= self.hour <= 23 or not self.location.strip():
            raise ValueError("NPC context time and location are invalid")
        if not 0.0 <= self.health_ratio <= 1.0:
            raise ValueError("Health ratio must be between zero and one")
        if any(not 0.0 <= value <= 1.0 for value in self.needs.values()):
            raise ValueError("Need levels must be between zero and one")


@dataclass(frozen=True, slots=True)
class NPCGoal:
    goal_id: str
    action: str
    priority: int
    required_tags: tuple[str, ...] = ()
    forbidden_tags: tuple[str, ...] = ()
    required_orders: tuple[str, ...] = ()
    required_facts: tuple[str, ...] = ()
    min_health_ratio: float = 0.0
    max_health_ratio: float = 1.0
    need_thresholds: Mapping[str, float] = field(default_factory=dict)
    active_hours: tuple[int, int] | None = None
    target: str | None = None

    def __post_init__(self) -> None:
        if not self.goal_id.strip() or not self.action.strip() or self.priority < 0:
            raise ValueError("NPC goal identity, action, and priority are invalid")
        if not 0 <= self.min_health_ratio <= self.max_health_ratio <= 1:
            raise ValueError("NPC goal health range is invalid")
        if self.active_hours is not None:
            a, b = self.active_hours
            if not 0 <= a <= 23 or not 0 <= b <= 23:
                raise ValueError("Goal active hours must be between 0 and 23")


@dataclass(frozen=True, slots=True)
class NPCDecision:
    npc_id: str
    tick: int
    goal_id: str | None
    action: str
    target: str | None
    score: int
    reasons: tuple[str, ...]


class NPCDecisionEngine:
    """Selects an authored goal from immediate needs, orders, memories, and local context."""

    @staticmethod
    def _hour_matches(hour: int, window: tuple[int, int]) -> bool:
        start, end = window
        return start <= hour <= end if start <= end else hour >= start or hour <= end

    def decide(self, profile: NPCProfile, context: NPCContext,
               goals: tuple[NPCGoal, ...] | list[NPCGoal]) -> NPCDecision:
        tags, orders, facts = set(context.tags), set(context.faction_orders), set(context.known_facts)
        memories = {tag for memory in profile.memories for tag in memory.tags}
        candidates: list[tuple[int, str, NPCGoal, tuple[str, ...]]] = []
        for goal in goals:
            if tags.intersection(goal.forbidden_tags):
                continue
            if not set(goal.required_tags).issubset(tags | memories):
                continue
            if not set(goal.required_orders).issubset(orders):
                continue
            if not set(goal.required_facts).issubset(facts):
                continue
            if not goal.min_health_ratio <= context.health_ratio <= goal.max_health_ratio:
                continue
            if goal.active_hours and not self._hour_matches(context.hour, goal.active_hours):
                continue
            if any(context.needs.get(need, 0.0) < threshold
                   for need, threshold in goal.need_thresholds.items()):
                continue
            reasons = [f"priority:{goal.priority}"]
            reasons.extend(f"context:{tag}" for tag in sorted(set(goal.required_tags) & tags))
            reasons.extend(f"memory:{tag}" for tag in sorted(set(goal.required_tags) & memories))
            reasons.extend(f"order:{order}" for order in sorted(goal.required_orders))
            reasons.extend(f"fact:{fact}" for fact in sorted(goal.required_facts))
            if goal.active_hours:
                reasons.append("schedule_match")
            score = goal.priority + 4 * len(goal.required_tags) + 3 * len(goal.required_orders) + 2 * len(goal.required_facts)
            tie = hashlib.sha256(f"{profile.npc_id}:{context.tick}:{goal.goal_id}".encode()).hexdigest()
            candidates.append((score, tie, goal, tuple(reasons)))
        if not candidates:
            return NPCDecision(profile.npc_id, context.tick, None, "idle", None, 0,
                               ("no_goal_conditions_met",))
        score, _, goal, reasons = sorted(
            candidates, key=lambda item: (-item[0], item[1], item[2].goal_id)
        )[0]
        return NPCDecision(profile.npc_id, context.tick, goal.goal_id,
                           goal.action, goal.target, score, reasons)

    def remember(self, profile: NPCProfile, memory: NPCMemory,
                 *, max_entries: int = 100) -> NPCProfile:
        if max_entries < 1:
            raise ValueError("Memory limit must be positive")
        if profile.memories and memory.tick < profile.memories[-1].tick:
            raise ValueError("New memory cannot predate the latest recorded memory")
        memories = (profile.memories + (memory,))[-max_entries:]
        return NPCProfile(profile.npc_id, profile.role, profile.faction_id,
                          profile.traits, memories)
