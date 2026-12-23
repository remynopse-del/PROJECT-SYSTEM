# Free-first world-tick scheduler architecture

**Status: proposed; not implemented or deployed.** This document defines the next integration boundary after the local deterministic runtime and versioned snapshot work.

## Recommendation

Use the existing public GitHub repository's standard GitHub-hosted runner as the Python execution environment, with Cloudflare D1 as the durable world-state store and lease authority.

- A GitHub Actions workflow polls every five minutes and can also be run manually.
- The runner claims at most a small bounded number of due worlds through a server-to-server Worker endpoint.
- It loads a versioned `WorldSnapshot`, runs one deterministic tick with `WorldTickRuntime`, and submits the resulting report and next snapshot.
- The Worker commits the event and new snapshot atomically in D1, checks the tick sequence and lease, and advances the next due time.
- A missed or delayed Actions schedule delays a tick; it must never skip ticks or create duplicate world progression.

The repository is public. GitHub documents standard hosted runners as free and unlimited for public repositories. Do not select larger runners or self-hosted paid infrastructure.

## Why not make GitHub Actions the clock?

GitHub explicitly warns that scheduled workflows can be delayed or dropped during high load. They run only from the default branch, and scheduled workflows in public repositories are automatically disabled after 60 days without repository activity.

Therefore, the schedule is only a polling signal. The durable due time, expected tick, and lease live in D1. If one poll is missed, a later poll sees the same world still due. The runner must not assume exact start times.

A five-minute poll is sufficient for a first implementation. It does not mean the world advances every five minutes: each world has its own interval. The proposed default is **paused**, with a configurable interval defaulting to **one in-game hour per one real hour** once the owner activates it. This deliberately avoids rapid ecology changes and constant NPC churn.

## Data model in the existing D1 database

Do not create another database. Use the existing `scofox-system-db` and add a reviewed migration for:

### `system_worlds`

- `world_id` primary key and Access `owner_id`.
- `status`: `paused` or `active`; new worlds start paused.
- `snapshot_json`: complete versioned `WorldSnapshot`, bounded to 256 KiB.
- `last_tick`, `last_event_hash`, `next_tick_at`, `tick_interval_seconds`.
- `lease_owner`, `lease_until`, `attempt_count`, `last_error`, timestamps.

### `system_world_tick_events`

- Primary key `(world_id, tick)`.
- Request hash, report JSON, next-state hash, previous event hash, event hash, and committed timestamp.
- Keep the full current snapshot in `system_worlds`; retain the report and hashes in the event history. Avoid duplicating the full snapshot in every event unless a later recovery/retention design requires periodic checkpoints.

The event hash is computed by the Worker from canonical JSON and the previous hash. The Python runner does not get to choose the authoritative chain hash. Repeating the same world/tick/content is idempotent; conflicting reuse returns a conflict. A tick can commit only when it is exactly `last_tick + 1` and the caller owns the unexpired lease.

This is a tamper-evident audit history, not a complete replay log: the event table stores the request hash, report, state hash, and chain links, but not the full request or every full snapshot. The latest `system_worlds.snapshot_json` is authoritative. Add periodic encrypted exports/checkpoints before relying on historical reconstruction.

## Server-to-server API contract

Use the existing `SYSTEM_API_TOKEN` bearer authentication. Never expose it to the PWA.

1. `POST /v1/world-ticks/claim` — claim one due active world, with a bounded lease. Return world ID, current snapshot, expected next tick, and interval.
2. `POST /v1/world-ticks/{world_id}/complete` — submit worker ID, tick, request, report, and next snapshot. Verify lease ownership, snapshot schema, world ID/seed, tick sequence, body limits, and report tick. Insert the event and update the world snapshot/next due time in one D1 batch.
3. `POST /v1/world-ticks/{world_id}/fail` — record a bounded error and release the lease for retry, or pause the world after a configured retry ceiling.
4. Access-authenticated mobile endpoints separately create, list, inspect, pause, and resume only the current owner's worlds.

Do not reuse the research queue's global pause switch for game worlds. A world owner needs independent pause control, and a research quota pause must not stop a player's world.

## Runner workflow

A future `.github/workflows/scofox-world-ticks.yml` should:

- Use `schedule: */5 * * * *` plus `workflow_dispatch`.
- Run on `ubuntu-latest` with a short timeout and `permissions: contents: read`.
- Use a non-cancelling concurrency group so runs do not overlap.
- Install the project and execute a bounded `scripts/scofox_world_tick_runner.py`.
- Read `SCOFOX_CONTROL_URL` and `SCOFOX_API_TOKEN` only from GitHub Actions secrets.
- Claim a small maximum number of worlds per invocation; leave remaining due worlds for the next poll.
- On failure, release the lease or let it expire. Never mark a tick complete before the D1 commit succeeds.

The Python runner should use `WorldSnapshot.from_dict()` and `WorldTickRuntime.advance_snapshot()`. The remote journal adapter should implement the same small interface as the local SQLite journal, but delegate reads and commits to the authenticated Worker API. The Worker remains authoritative for the D1 event chain.

## Free-tier and storage guardrails

- Cloudflare D1 Free currently documents a 500 MB maximum per database, 5 GB account storage, 50 queries per Worker invocation, and a 2 MB maximum row size.
- Cap a world snapshot at 256 KiB and individual report/event payloads at a smaller bound (for example 64 KiB).
- Use a small fixed number of batched D1 statements per tick. Do not issue one query per NPC or species.
- Monitor D1 storage and query counts; pause worlds safely before limits are reached. Add an export/backup path before long-running worlds become valuable.
- GitHub standard hosted runners are free for this public repository. Do not use larger runners, hosted GPUs, paid APIs, paid automation wallets, or subscriptions without explicit approval.

## Determinism and gameplay safeguards

- The scheduler decides *when* to request a tick, not *what happens* in the world.
- Python's deterministic engine remains authoritative for ecology, NPC goals, and authored encounter patterns.
- AI must not write world state, award XP, change LAW rules, invent goals, or bypass authored encounter conditions.
- A quiet tick is a valid result. No forced encounter, notification, or NPC chatter is added just because a timer fired.
- Each world advances at most one tick per successful claim. Delayed polling must not produce a burst of catch-up ticks.
- New worlds are paused until explicitly activated. A later UI should show pause/resume and next scheduled tick.

## Deployment order

1. Add D1 migration and local Worker tests.
2. Add authenticated claim/complete/fail endpoints and test lease expiry, retry, idempotency, conflicting ticks, and atomic commit.
3. Add the Python remote journal adapter and runner tests with a fake transport.
4. Add the five-minute GitHub Actions workflow; validate it against a local/mock Worker first.
5. Add owner-scoped mobile world endpoints and a minimal phone UI.
6. Only after a reviewed release: configure Access policies, apply D1 migrations in order, set secrets, deploy, and run an Android smoke test.

No migration, Access configuration, secret change, or production deployment is authorized by this design document.

## References

- [Cloudflare Workers Cron Triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/)
- [Cloudflare D1 limits](https://developers.cloudflare.com/d1/platform/limits/)
- [GitHub Actions scheduled events and their reliability limitations](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows#schedule)
- [GitHub-hosted runner availability and public repository usage](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
- [GitHub Actions billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage)
