# World-tick runtime and recoverable snapshots

`WorldTickRuntime` connects the deterministic one-tick engine to
`WorldTickJournal`. `WorldSnapshot` provides a versioned JSON representation
of the complete authored world inputs needed to resume simulation after a
restart.

## Minimal use

```python
from project_system.world_snapshot import WorldSnapshot
from project_system.world_tick_journal import WorldTickJournal
from project_system.world_tick_runtime import WorldTickRuntime

journal = WorldTickJournal("world.sqlite")
runtime = WorldTickRuntime(journal)

snapshot = WorldSnapshot(
    world_id="northern-valley",
    world_seed=42,
    tick=-1,  # Initial state, before tick zero
    hour=7,
    location="Northern Forest",
    # Add authored habitats, NPC agents, goals, and encounter patterns here.
    extras={"player": {"level": 1, "hp": 100}},
)

execution, snapshot = runtime.advance_snapshot(
    snapshot,
    hour=8,
    player_action_tags=("player_called",),
)

# Recover the complete typed snapshot after a process restart.
recovered = WorldSnapshot.from_dict(journal.load_state("northern-valley"))
next_execution, snapshot = runtime.advance_snapshot(recovered, hour=9)
```

## Snapshot contents

Schema version 1 serializes and validates:

- World identity, seed, completed tick, hour, and location.
- Habitat resources and species populations.
- NPC profiles, bounded memories, local context, authored goals, schedules,
  needs, and faction orders.
- Authored encounter patterns, trigger/causal/forbidden tags, cooldowns,
  active hours, and JSON payloads.
- World tags, pending player-action tags, seasonal growth modifier, and
  recent encounter cooldown history.
- Unknown caller-owned fields in `extras`, such as player, faction, quest, and
  inventory state, so the codec does not discard data it does not own.

`WorldSnapshot.to_dict()` returns JSON-compatible data.
`WorldSnapshot.from_dict()` reconstructs the typed model and rejects
unsupported schema versions or invalid nested values. The schema version must
be incremented deliberately when the serialized contract changes.

## Tick and persistence contract

- The initial snapshot has tick `-1`; the first request is tick zero.
- Each request must be exactly one tick after its input snapshot.
- World ID and seed must agree with the snapshot.
- The runtime preserves caller-owned fields and updates the complete known
  snapshot: time/location, habitats, authored NPC and encounter data, tags,
  and encounter cooldowns.
- Player-action tags are consumed by the tick and cleared in the next snapshot.
- Identical retries are idempotent when supplied the same pre-tick snapshot.
- The request hash, full report, and complete next-state snapshot are committed
  atomically by the journal.

The caller still owns authored content, deterministic rule validation, and
changes to player/faction/quest state between ticks. The runtime does not grant
XP, alter LAW rules, invent unsupplied NPC goals or encounter patterns, call an
LLM, access the network, or schedule background work.

This remains a local deterministic runtime. Cloudflare D1, mobile chat, and a
wall-clock scheduler are separate milestones.
