# Fictional System simulation

The simulation engine is a separate, offline subsystem. It models explicitly authored game rules; it does not assert that fictional mechanics exist in physical reality.

## Implemented foundation

- Versioned ruleset identity and attribute bounds.
- Deterministic seeded skill checks.
- Stable world/entity state and integer simulation ticks.
- Typed actions for entity creation, attribute adjustment, and skill checks.
- Append-only event history with a SHA-256 hash chain.
- Replay that verifies event sequence, integrity, seeded random outcomes, state transitions, and tick order.
- JSON save/load with a schema version and verification that the snapshot matches replayed history.

## Core invariants

- Same ruleset, initial world, seed, and action sequence produce identical events and state.
- Every state transition is represented by an event.
- Event records are immutable values; editing a saved event invalidates the hash chain or replay checks.
- Save files identify their schema and engine version.
- Ruleset changes require an explicit new version; no model can silently change active rules.

## Current limits

This is the first deterministic kernel, not a complete game. It does not yet implement inventory, classes, skills as learnable entities, quests, combat, ecology, NPC planning, multiplayer, or a user interface. Those should be layered onto this kernel through versioned actions and tested state transitions.

## Usage

```python
from project_system.simulation import WorldSimulation

world = WorldSimulation.create("campaign-001", seed=12345)
world.add_entity("player-1", {"strength": 10, "vitality": 20})
world.act("player-1", "skill_check", difficulty=60)
world.act("player-1", "adjust_attribute", attribute="strength", delta=2)
world.save("campaign-001.json")

restored = WorldSimulation.load("campaign-001.json")
assert restored.state.to_dict() == world.state.to_dict()
```

## Safety boundary

The engine has no network, account, device, or external tool access. File operations are limited to explicit local save/load calls by the host application. Real-world research records and fictional simulation state remain separate stores.
