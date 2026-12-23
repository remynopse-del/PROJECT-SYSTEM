# Persistent world-tick journal

`project_system.world_tick.WorldTickEngine` calculates one deterministic tick.
`project_system.world_tick_journal.WorldTickJournal` is the separate persistence
boundary that commits the validated result and complete next-state snapshot.

## Commit contract

The journal stores one ordered event stream per world in SQLite:

- Tick numbering starts at zero and must be contiguous.
- A tick report's `tick` must match the committed tick.
- Request, report, and complete next-state snapshot are canonicalized as JSON.
- Each event stores a SHA-256 hash of its request, report, state, world ID,
  tick, and previous event hash.
- The event row and latest-state pointer are written in one
  `BEGIN IMMEDIATE` transaction.
- Retrying the exact same tick is idempotent. Reusing a tick with different
  content, skipping a tick, or committing out of order is rejected.
- Each world has its own sequence and state pointer.

Example:

```python
from project_system.world_tick import WorldTickEngine
from project_system.world_tick_journal import WorldTickJournal

request = ...  # A validated WorldTickRequest for tick 0
report = WorldTickEngine().advance(request)
state = {
    "tick": report.tick,
    "habitats": ...,  # Serialize report.habitat_states
    "recent_encounters": dict(report.recent_encounters),
    "npc_state": ...,  # Caller-owned persistent NPC state
}
journal = WorldTickJournal("world.sqlite")
journal.commit(
    world_id="northern-valley",
    tick=report.tick,
    request=...,  # Canonical JSON-compatible request snapshot
    report=...,   # Canonical JSON-compatible report snapshot
    state=state,
)
assert journal.verify("northern-valley")
```

The caller must run deterministic rule validation before commit and serialize
all state needed for the next tick. The journal does not execute the tick,
invent NPC goals, award progression, schedule wall-clock work, or call an LLM.
It does not infer missing world state from a previous report.

## Recovery and audit

- `load_state(world_id)` returns the latest committed state snapshot.
- `list_events(world_id, after_tick=...)` returns bounded pages of history.
- `verify(world_id)` checks contiguous numbering, the complete hash chain,
  and agreement between the last event and the state pointer.

A hash chain detects accidental or unauthorized edits when the expected hashes
are trusted; it is not a digital signature and does not protect against an
attacker who can rewrite the database and recompute every hash. Back up the
SQLite file and restrict write access.

This is a local persistence primitive. It is not yet wired to Cloudflare D1,
the Access-protected mobile chat, or an automatic background scheduler. Those
integrations require separate reviewed changes and deployment checks.
