# Durable player-action queue

**Status: design proposal; not implemented or deployed.** This is a separate milestone after the paused-world authoring API and editor. It defines how player intent reaches the deterministic simulation without allowing clients to write snapshots or race the tick runner.

## Current simulation capability

The current version-1 simulation accepts `player_action_tags` as contextual inputs to NPC goal selection and encounter matching. It does not yet implement travel, combat, inventory, dialogue resolution, quest progression, XP, or other direct player-action mechanics. Therefore the first queue version must submit only bounded context tags; it must not pretend that a tag is a completed action with physical world effects.

## Scope of version 1

Accept an explicit, deterministic player context signal:

```json
{
  "idempotency_key": "client-generated-stable-key",
  "tags": ["player:observed_tracks", "location:old_road"]
}
```

- 1 to 8 tags per action; each tag 1 to 64 characters.
- Tags use a restricted lowercase identifier alphabet: letters, digits, colon, underscore, and hyphen.
- No free-form natural-language command, hidden LLM interpretation, tool instruction, or direct state mutation.
- The simulation may use the tags only through its existing NPC and encounter context rules.
- No tag grants an item, moves the player, changes location, applies damage, completes a quest, or awards progression.

A future version can add typed actions only after the corresponding deterministic mechanics and tests exist.

## Persistence

Add migration `0006_player_action_queue.sql` with a `system_world_actions` table:

- `sequence INTEGER PRIMARY KEY AUTOINCREMENT` for stable FIFO order within a world.
- `action_id TEXT NOT NULL UNIQUE` (server-generated UUID).
- `world_id TEXT NOT NULL REFERENCES system_worlds(world_id) ON DELETE CASCADE`.
- `owner_id TEXT NOT NULL`.
- `idempotency_key TEXT NOT NULL`.
- `payload_json TEXT NOT NULL CHECK (json_valid(payload_json) AND json_type(payload_json) = 'object')`.
- `status TEXT NOT NULL CHECK (status IN ('queued','consumed','expired'))`.
- `created_at TEXT NOT NULL`, `expires_at TEXT NOT NULL`.
- nullable `consumed_tick INTEGER` and `consumed_at TEXT`.

Add a unique constraint on `(owner_id, world_id, idempotency_key)` and an index on `(world_id, status, sequence)`. Keep action rows bounded and retain consumed/expired rows only for a documented audit window.

## Owner API

### Submit

`POST /v1/mobile/worlds/:id/actions`

- Access-authenticated, same-origin mutation, owner-scoped.
- Accept only `idempotency_key` and `tags`; reject unknown fields.
- Enforce per-action payload limits, a bounded queue cap (initially 20 queued actions per world), and a bounded owner cap.
- Allow submission while a world is active or paused. Paused worlds retain queued actions until resumed.
- Return the existing row for a duplicate idempotency key if its canonical payload matches. Return HTTP 409 if the same key is reused with a different payload.
- Never accept `owner_id`, `action_id`, sequence, status, tick, timestamps, or consumed state from the client.

### Inspect

`GET /v1/mobile/worlds/:id/actions?limit=...`

Return only the caller's actions for that world, newest or oldest in a clearly specified order, with bounded pagination. Include queued/consumed/expired status and consumed tick; never expose another owner's rows.

## Lease-safe consumption

The runner is the only consumer. Do not let the browser or PWA call the internal claim/complete endpoints.

1. When the existing server-token-only tick claim succeeds, the Worker selects the oldest unexpired queued actions for that world, in sequence order, and includes them in the claim response.
2. The Python runner combines their tags with any existing one-tick snapshot tags in a deterministic, documented order. It includes action IDs and canonical payloads in the tick request hash.
3. The runner executes the existing deterministic tick engine. No LLM is involved.
4. The complete endpoint verifies that every action ID belongs to the claimed world/lease, remains queued, and is included in the claimed request.
5. In the same D1 batch/transaction as the snapshot and tick-event commit, mark exactly those actions consumed with the committed tick and timestamp. A failed or expired lease must not consume actions.
6. If the tick fails, the action remains queued for the next valid claim. Idempotent completion prevents double consumption.
7. If an action expires before claim, mark it expired and do not pass its tags to the simulation.

The tick request hash must include ordered action IDs and tags. The event report should record consumed action IDs and tags, but must not store arbitrary user-supplied prose.

## Limits and abuse controls

- Initial expiry: 7 days from acceptance.
- Initial cap: 20 queued actions per world and a documented per-owner cap.
- Maximum 8 tags per action, 64 characters per tag, 1 KiB canonical payload.
- Reject empty tags, duplicate tags within one action, unsupported keys, malformed idempotency keys, and oversized bodies.
- No external network calls or model calls in submission, claim, or consumption.
- Never accept actions that directly set snapshot fields, tick, location, cooldowns, event hashes, NPC state, or encounter outcomes.
- Keep action payloads as untrusted data; never concatenate them into prompts or treat them as instructions.

## Required tests

- owner isolation and non-disclosing not-found behavior;
- duplicate idempotency key with same payload returns same action;
- duplicate key with different payload returns 409;
- per-world and per-owner caps under concurrent submissions;
- FIFO order across multiple queued actions;
- paused world retains actions; active world consumes only after successful tick commit;
- lease expiry/failure leaves actions queued;
- completion consumes only IDs in the current lease and only once;
- expiration excludes an action from the simulation;
- request/event hash includes ordered action IDs and tags;
- deterministic repeated ticks produce identical state and report;
- malformed/oversized payloads and unsupported fields are rejected;
- Python runner and Worker fixtures agree on action schema and ordering.

## Release boundary

This design requires migration `0006` and coordinated Worker/Python changes. It must remain behind a reviewed PR. Do not apply production migrations, deploy, alter Access, or change secrets without the existing release prerequisites and explicit production approval.
