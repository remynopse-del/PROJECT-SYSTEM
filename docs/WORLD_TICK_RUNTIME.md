# World-tick runtime adapter

`WorldTickRuntime` connects the deterministic one-tick engine to
`WorldTickJournal`. It calculates a report and commits the report plus the
next complete world snapshot through the journal's atomic transaction.

## Minimal use

```python
from project_system.world_tick import WorldTickRequest
from project_system.world_tick_journal import WorldTickJournal
from project_system.world_tick_runtime import WorldTickRuntime

journal = WorldTickJournal("world.sqlite")
runtime = WorldTickRuntime(journal)

state = {
    "world_id": "northern-valley",
    "world_seed": 42,
    "tick": -1,  # Initial state, before tick zero
    "habitats": [],
    "recent_encounters": {},
    # Caller-owned player, NPC, faction, quest, and authored world data
}

request = WorldTickRequest(
    world_seed=42,
    tick=0,
    hour=7,
    location="Northern Forest",
    habitats=(),
    npcs=(),
    encounter_patterns=(),
)

execution = runtime.advance("northern-valley", request, state)
state = execution.state  # Supply this snapshot for the next tick
```

## Contract

- The first request is tick zero and the supplied initial snapshot has tick
  `-1`; every later request must be exactly one tick after its input snapshot.
- If present, `world_id` and `world_seed` in the snapshot must match the
  request.
- The runtime preserves caller-owned fields and replaces only `tick`,
  `habitats`, and `recent_encounters` with the deterministic tick outputs.
- Identical retries are idempotent when the same pre-tick snapshot and request
  are supplied again.
- The journal stores a hash of the request, the complete report, and the next
  state snapshot in one transaction.

The caller still owns construction and serialization of authored NPC profiles,
encounter patterns, player/faction/quest state, time progression, and any
player-action changes between ticks. A world snapshot must be JSON-compatible.
The runtime does not grant XP, alter LAW rules, create unsupplied NPC goals or
encounter patterns, call an LLM, access the network, or schedule background work.

This is a deterministic local runtime adapter, not yet a Cloudflare D1 or mobile
chat integration. A wall-clock scheduler and a secure remote world API remain
separate milestones.
