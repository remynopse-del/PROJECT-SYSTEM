# World authoring foundation

**Status: design proposal; not implemented or deployed.** This document defines the first safe authoring milestone on top of the world-tick branch. It deliberately does not introduce player actions or autonomous content generation.

## Goal

Let the owner of a paused world author and revise the deterministic inputs that already exist in the simulation:

- habitats and species populations;
- NPC profiles, memories, contexts, and authored goal policies;
- encounter patterns and their causal conditions;
- world-level environment, faction, threat, and activity tags.

The editor must preserve authored data exactly, reject invalid or ambiguous state, and never invent book canon, rules, NPCs, monsters, quests, or outcomes.

## Current baseline

The world snapshot schema v1 already serializes habitats, npcs, encounter_patterns, environment/player/nearby/faction/threat tags, encounter cooldowns, and seasonal growth. The Python WorldSnapshot.from_dict parser validates these structures before the deterministic tick engine runs.

The current PWA only creates empty snapshots and lists/inspects/pauses/resumes worlds. There is no owner-facing snapshot update endpoint, no edit UI, and no optimistic concurrency token. Tick history is an audit summary, not a full replay log.

## Proposed API contract

Add an owner-authenticated endpoint:

- PUT /v1/mobile/worlds/:id/snapshot
- Request: { expected_revision: integer, snapshot: schema-v1 object }
- Success: { world_id, revision, status, snapshot }
- Conflict: HTTP 409 when the revision changed, the world is active, or a tick lease is held.
- Validation failure: HTTP 400 with bounded field-level errors.
- Missing/foreign world: same non-disclosing not-found behavior as existing owner-scoped routes.

The API must never accept owner_id, status, lease fields, tick number, event hashes, or scheduler timestamps from the client as writable fields. The server retains authoritative values for those fields.

### Optimistic concurrency and paused-only editing

Add snapshot_revision INTEGER NOT NULL DEFAULT 0 CHECK (snapshot_revision >= 0) to system_worlds in a new migration (proposed 0005_world_authoring.sql).

A save is one D1 transaction:

1. Validate request shape and payload size before opening the transaction.
2. Read the owner-scoped world and require status = paused.
3. Require no unexpired tick lease.
4. Require expected_revision to equal snapshot_revision.
5. Validate the snapshot schema, world ID, seed, current tick, and all collection bounds.
6. Update only the authored snapshot fields and increment revision with a conditional WHERE world_id = ? AND owner_id = ? AND status = paused AND snapshot_revision = ? AND (lease_until IS NULL OR lease_until <= ?).
7. If exactly one row was not updated, return 409; do not overwrite newer state.

The UI must refresh after a conflict and must not silently retry a stale edit. A world must remain paused throughout authoring. The runner continues to own tick advancement and commits.

## Validation limits

Keep the Worker and Python validators aligned. Initial limits should be explicit constants with tests, not UI-only restrictions:

- total serialized snapshot: existing 256 KiB cap;
- world name: at most 60 characters; location: bounded non-empty string;
- bounded counts for habitats, species per habitat, NPCs, goals per NPC, memories per NPC, and encounter patterns;
- unique stable IDs within each collection;
- integer ranges for seed, tick, hour, populations, carrying capacities, weights, cooldowns, and growth;
- finite numeric ranges for NPC health and needs (reject NaN and infinities);
- tags and text fields bounded by length and count;
- reject unsupported schema versions and unknown structural fields, while preserving explicitly supported extras only if their JSON size is included in the total cap.

No LLM-generated text is authoritative. Author-entered descriptive text may be stored as description, but must not become executable rules or hidden goal policies.

## PWA editor

The first UI should be a plain, mobile-first form, not a free-form AI authoring agent:

1. Show world status and current revision.
2. Provide separate sections for Habitats, Species, NPCs, NPC Goals, Encounter Patterns, and World Tags.
3. Add/edit/remove records locally in the form; validate obvious errors before submission.
4. Save the complete snapshot with the revision loaded from the server.
5. Disable editing unless the world is paused.
6. On 409, preserve the user's unsaved form, explain the conflict, and offer a reload/compare path; never discard edits automatically.
7. Keep the raw JSON advanced view read-only initially; do not expose lease or integrity fields.

Use semantic labels, keyboard-friendly controls, visible errors, and compact layouts that work on Android. Do not add dependencies unless the existing project cannot meet the requirement.

## Simulation semantics

- NPCs can choose only among their authored goals; no goal means idle.
- Encounters can only be selected from authored patterns whose causal tags match; no match remains a quiet tick.
- Habitat ecology uses authored species/population parameters; it must not spawn unregistered species.
- This milestone does not implement NPC movement, combat, inventory, quests, XP, level progression, or player action processing.
- Do not let an LLM change snapshots or simulation results. Any future AI proposal must be a reviewable draft that the owner explicitly saves.

## Tests and release gates

Before a PR is considered ready:

- migration tests cover revision default, non-negative constraint, and upgrade compatibility;
- Worker tests cover owner isolation, paused-only writes, active lease rejection, stale revision conflicts, invalid snapshots, payload bounds, and atomic rollback;
- Python/Worker fixture tests prove both validators accept and reject the same schema cases;
- UI tests or deterministic browser checks cover save, validation, conflict preservation, and paused-only editing;
- CI includes Worker typecheck and PWA JavaScript syntax checks;
- no D1 production migration, Access change, secret change, deployment, or merge to main occurs without the separate release prerequisites and explicit approval already documented in the repository.

## Follow-on work (separate milestone)

A durable player-action queue must be designed separately. It needs owner-scoped submissions, idempotency keys, bounded payloads, deterministic ordering, explicit expiry/rejection behavior, lease-safe consumption, and audit events. Do not implement player actions as direct snapshot writes: that would race the tick runner and make outcomes hard to reproduce.
