# Fictional System simulation boundary

The simulation engine is a separate bounded subsystem. It models rules that a game designer defines; it does not assert that those mechanics exist in physical reality.

## Initial domain model

- **World:** versioned ruleset, calendar, locations, and simulation seed.
- **Entity:** player, NPC, creature, faction, or object with stable identity.
- **Attribute:** typed numeric or categorical value with declared bounds.
- **Skill:** capability with prerequisites, costs, effects, and cooldown rules.
- **Event:** immutable record of a state transition and its cause.
- **Quest:** objectives, conditions, expiry, and reward definitions.
- **Progression:** explicit rules for experience, levels, unlocks, and caps.

## Determinism and auditability

- Given the same world version, initial state, action sequence, and random seed, the simulation should reproduce the same result.
- Every state change should emit an event with before/after values and a reason.
- Rulesets should be versioned; migrations must be explicit.
- Simulation time should be separate from wall-clock time.
- Save/load and replay tests are mandatory before persistent campaigns.

## Safety boundary

The engine starts as an offline simulation. It must not control physical devices, spend money, contact people, or grant itself permissions. Any future external integration must be separately designed, permissioned, monitored, and reversible.

## First implementation sequence

1. Define typed world/entity schemas.
2. Implement deterministic turn processing.
3. Add event log and replay.
4. Add save/load snapshots.
5. Implement progression and quest rules.
6. Add scenario fixtures and property-based tests.
7. Add a mobile-friendly interface only after core rules are stable.
