# Ember Street / PROJECT-SYSTEM integration contract

Status: design contract only. This document does not claim that a live Godot-to-Python bridge has been implemented.

## Ownership boundary

- **Godot (Ember Street)** owns rendering, animation, input, camera, audio, collision, real-time combat feel, and presentation.
- **PROJECT-SYSTEM** owns deterministic world-state transitions, replayable event history, rule/provenance metadata, goal-based NPC decisions, ecology calculations, and context-aware encounter selection where those prototypes are explicitly enabled.
- The game must remain playable when the Python engine is unavailable. Use a local deterministic fallback and mark it as fallback state in diagnostics.

## Existing Python interfaces confirmed on main

- `project_system.simulation.WorldSimulation`: seeded world state, entity operations, combat/inventory/quest actions, save/load, and hash-chained event replay.
- `project_system.encounters.EncounterDirector.select(EncounterContext, patterns)`: context-sensitive encounter decision; `None` is a valid quiet result.
- `project_system.ecology.EcologyEngine.advance(HabitatState)`: deterministic population/resource update and encounter tags.
- `project_system.npc.NPCDecisionEngine.decide(profile, context, goals)`: deterministic goal selection and idle fallback.
- `project_system.law_rules.LawRuleRecord.activation_allowed`: only reviewed, approved, conflict-free LAW-verified or game-design rules may activate. Book-canon and inference records are reference-only in the current gate.

These are existing prototypes, not a production game service. The current simulation's default ruleset is a generic RPG ruleset; it must not silently replace Ember Street's essence/rank mechanics.

## Transport target

Use a local subprocess with newline-delimited JSON (JSONL) over stdin/stdout for desktop development. A Godot adapter sends one request per line and receives exactly one response per line. Keep stderr for diagnostics. Never expose a network listener by default.

Request envelope:

```json
{"protocol":"ember-system/1","request_id":"uuid","op":"status","payload":{}}
```

Response envelope:

```json
{"protocol":"ember-system/1","request_id":"uuid","ok":true,"data":{},"error":null}
```

Required initial operations:

- `hello`: protocol version, engine version, supported operations, capability flags.
- `world.create`: world ID and seed; return state and save schema version.
- `world.status`: state snapshot, tick, event count, latest event hash.
- `world.act`: validated action; return event and resulting state.
- `world.replay_check`: replay the event log and report integrity.
- `encounter.select`: context plus authored pattern IDs; return a decision or explicit quiet result.
- `npc.decide`: NPC profile/context/goals; return selected goal/action.
- `ecology.advance`: habitat snapshot; return updated habitat and report.

## Data and determinism requirements

- Use stable IDs and JSON-safe primitive values.
- Every state-changing request must be validated, recorded, and replayable.
- Include world seed, tick, ruleset ID/version, engine version, and event hash in snapshots.
- Reject unknown protocol versions and unsupported operations with structured errors.
- Do not make wall-clock time, network responses, or model output part of deterministic simulation decisions.
- LLM-generated text may suggest authored content, but cannot directly mutate authoritative state.
- Encounter selection may return no encounter. Avoid notification spam and enforce cooldowns.
- NPC memory remains bounded and stores concise tagged facts, not full conversation transcripts.

## Ember Street rules and canon boundary

The Ember Street World Bible is a draft. No rule is marked reviewed or approved. Keep the following classifications distinct:

- `book_canon`: source notes from the books; reference-only until verified through the project's review process.
- `inference`: interpretation of source notes; never present as confirmed canon.
- `game_design`: original implementation decisions; may be activated only after the repository's review/approval gate.
- `unverified`: blocked from authoritative use.

The confluence requirement remains unresolved: one Book 1 chapter note says three used essences manifest a fourth, while the Book 2 index says four. Do not silently settle this conflict or let the bridge hard-code one interpretation as universal truth.

The initial Essence reveal in Ember Street currently uses an equal-chance prototype draw among Shade, Ember, and Rust. The source material currently inspected does not establish canonical rarity weights; the UI therefore labels rarity as unverified. Do not fabricate canonical rarity percentages.

## Failure and fallback behaviour

- If Python is missing, fails to start, times out, or returns malformed JSON, keep the Godot game playable using its local fallback.
- Do not duplicate authoritative state across Python and Godot. If connected, designate the Python engine as authority for only the operations it explicitly supports; Godot remains authority for frame-by-frame movement and presentation.
- Persist bridge connection state and last successful event sequence in diagnostics.
- Never lose a local save because a bridge request failed.

## Acceptance tests before enabling by default

1. Deterministic replay reproduces the same state and event hashes.
2. Invalid action and malformed request are rejected without state mutation.
3. Encounter selection can return quiet and respects forbidden tags/cooldowns.
4. NPC decision returns idle when no goal qualifies.
5. Ecology stays within carrying capacity and non-negative resources.
6. Godot continues offline if Python is unavailable.
7. No book-canon or inference rule is activated without the required review state.
8. A saved world survives restart and passes replay integrity validation.
