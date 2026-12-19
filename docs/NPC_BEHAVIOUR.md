# NPC behaviour and memory

The first NPC decision layer uses explicit goals and current world context. It is deterministic and inspectable; it does not rely on an LLM to choose actions.

## Context considered

- Local tags such as threats, weather, trade activity, and player actions.
- Faction orders and known facts.
- Health and need levels.
- Time-of-day schedules.
- Bounded NPC memories with tick order and tags.

## Goal selection

Goals declare priorities, required/forbidden context, faction orders, known facts, health ranges, need thresholds, and active hours. The engine selects the highest-scoring valid goal and explains the matching conditions. If no goal applies, the NPC idles; it does not invent an event just to stay active.

## Memory

NPC memories are timestamped by simulation tick, categorised, and bounded by a configurable entry limit. Memory is local to the NPC profile. It is not a global truth store: a remembered rumour or observation must not be treated as verified world knowledge.

## Future work

- Persist NPC profiles and memory updates as world events.
- Add schedules, relationships, faction agendas, trust, fear, and personal objectives.
- Connect NPC decisions to validated simulation actions.
- Add planning with explicit action budgets and deterministic fallbacks.
- Allow language models to draft dialogue only after a deterministic action is chosen; dialogue cannot mutate game state.
