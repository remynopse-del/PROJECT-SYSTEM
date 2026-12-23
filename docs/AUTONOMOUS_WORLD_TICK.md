# Autonomous world tick orchestration

`project_system.world_tick` composes three existing deterministic subsystems into one bounded calculation:

1. **Ecology** advances each habitat's population and resource balances.
2. **NPC policies** receive the resulting ecology signals plus local environment, nearby activity, faction and threat tags.
3. **Encounter selection** receives the same ecology signals plus player actions, local activity, faction/threat context and cooldown history.

## Minimal use

```python
from project_system.ecology import HabitatState, SpeciesPopulation
from project_system.encounters import EncounterPattern
from project_system.world_tick import WorldTickEngine, WorldTickRequest

request = WorldTickRequest(
    world_seed=42,
    tick=120,
    hour=7,
    location="Northern Forest",
    habitats=(
        HabitatState(
            "northern-forest",
            food=250,
            water=180,
            species=(SpeciesPopulation("deer", 24, 80, 30, 12),),
            season="autumn",
        ),
    ),
    encounter_patterns=(
        EncounterPattern(
            "deer-migration",
            "Deer migration",
            "environment",
            required_any=("migration_activity", "breeding_activity"),
            cooldown_ticks=24,
        ),
    ),
)

report = WorldTickEngine().advance(request)
```

## Persistence contract

The engine is intentionally pure at the orchestration boundary. It returns:

- `habitat_states`: the updated habitat snapshots to persist for the next tick;
- `ecology_reports`: population/resource deltas and causal tags;
- `npc_decisions`: one authored-goal decision per supplied NPC;
- `encounter`: a context-matched encounter, or `None` for a quiet tick;
- `recent_encounters`: the updated cooldown map.

The caller must persist these outputs atomically with its world save/event history. Do not update the persisted world if validation or downstream rule checks fail. Replaying the same request produces the same report.

## Guardrails and current limitations

- No LLM, network, tools, or hidden randomness is used by this orchestration layer.
- NPCs only select from supplied authored goals; an empty match means idle.
- Encounters only select from supplied authored patterns; no matching pattern means no encounter.
- Cooldowns and forbidden conditions suppress repetitive or context-inappropriate encounters.
- Ecology outputs can inform NPCs and encounters, but do not directly damage the player or award experience.
- This is a one-tick calculation, not yet a wall-clock background scheduler.
- The caller is responsible for time progression, atomic persistence, player-distance simulation detail, faction state, and rule validation before committing outcomes.
- AI-generated proposals must remain proposals; deterministic rules and authored data decide what can be committed.
- Player-facing notifications should be filtered separately by significance and pacing.
