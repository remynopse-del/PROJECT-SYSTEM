# Fictional System simulation

The simulation engine is a separate, offline subsystem. It models explicitly authored game rules; it does not assert that fictional mechanics exist in physical reality.

## Implemented foundation

- Versioned ruleset identity, bounded attributes, and configurable experience thresholds/level cap.
- Deterministic seeded skill checks and combat attack rolls.
- Stable world/entity state and integer simulation ticks.
- Character experience, level calculation, spendable skill points, and skill unlock prerequisites.
- Inventory stack limits and item quantity changes.
- Quest lifecycle transitions: not started → available → active → completed/failed.
- Combat attacks with deterministic hit rolls, damage, and health updates.
- Append-only event history with a SHA-256 hash chain.
- Replay that verifies event sequence, integrity, seeded random outcomes, state transitions, and tick order.
- JSON save/load with a schema version and verification that the snapshot matches replayed history.

## Core invariants

- Same ruleset, initial world, seed, and action sequence produce identical events and state.
- Every state transition is represented by an event.
- Event records are immutable values; editing a saved event invalidates the hash chain or replay checks.
- Lifetime experience determines level; spendable skill points are tracked separately and spending them cannot reduce level.
- Inventory and quest transitions are validated by the rules engine.
- Ruleset changes require an explicit new version; no model can silently change active rules.

## Example

```python
from project_system.simulation import WorldSimulation

world = WorldSimulation.create("campaign-001", seed=12345)
world.add_entity("hero", {"strength": 10, "health": 30})
world.add_entity("goblin", {"health": 15})
world.act("hero", "grant_xp", amount=150)
world.act("hero", "unlock_skill", skill_id="power-strike", required_level=2, cost_xp=50)
world.act("hero", "inventory_change", item_id="health-potion", delta=2)
world.act("hero", "quest_transition", quest_id="first-hunt", status="available")
world.act("hero", "quest_transition", quest_id="first-hunt", status="active")
world.act("hero", "combat_attack", target_id="goblin", power=6, defense=8)
world.save("campaign-001.json")

restored = WorldSimulation.load("campaign-001.json")
assert restored.state.to_dict() == world.state.to_dict()
```

## Current limits

This remains an early game kernel. It does not yet implement full skill effect execution, equipment, item definitions, quest objectives/rewards, tactical movement, status effects, NPC decision-making, ecology, factions, multiplayer, or a user interface. Those should be layered onto this kernel through versioned actions and tested state transitions.

## Safety boundary

The engine has no network, account, device, or external tool access. File operations are limited to explicit local save/load calls by the host application. Real-world research records and fictional simulation state remain separate stores.
