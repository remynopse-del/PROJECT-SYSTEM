# Context-aware encounter generation

The first encounter director is a deterministic selection layer over authored encounter patterns. It is deliberately not a flat random table and it does not yet generate complete NPC dialogue or world history with an LLM.

## Inputs

- Location and simulation tick.
- Time of day.
- Environment and biome tags.
- Recent player actions.
- Nearby activity and observable clues.
- Ecology and seasonal conditions.
- Faction activity and threat signals.
- Recent encounter history for cooldowns.

## Selection

Patterns declare trigger tags, causal tags, forbidden tags, optional active hours, a base weight, and a cooldown. Matching triggers and causal context contribute to a transparent score. Forbidden conditions and cooldowns exclude patterns. A stable seed/tick hash breaks ties reproducibly.

No match returns `None`: silence is an intentional world outcome. The director returns the reasons that caused a selection so the game can explain why an encounter occurred.

## Future expansion

- Dynamic faction agendas and causal world events.
- Population, food, migration, territory, and predator/prey ecology models.
- Persistent NPC identities, memory, goals, schedules, relationships, and local knowledge.
- Encounter generation from the event log and nearby simulation state.
- LLM-authored original descriptions constrained by validated world facts and rule data.

Generated narrative must not silently change game state. State changes must go through deterministic, versioned simulation actions.
