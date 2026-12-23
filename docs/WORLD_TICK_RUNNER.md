# Scofox world tick runner

**Status: implementation in an unmerged pull request.** The D1 migration and Worker API must be released before the workflow can process a world. No world is currently active.

## Phone interface

The authenticated `/app` PWA includes a persistent-world screen for creating, listing, inspecting, pausing, and resuming worlds. It calls only the owner-scoped `/v1/mobile/worlds` endpoints; no bearer token is present in browser code. New worlds contain an empty authored simulation (no invented NPCs, monsters, habitats, or encounters) and are paused by default. The user can inspect recent tick summaries, NPC goal decisions, encounter outcomes, and hash-chain identifiers. The history is an audit summary, not a full world replay log.

## How it runs

- `.github/workflows/scofox-world-ticks.yml` polls every five minutes and also supports manual dispatch.
- GitHub schedules are best-effort. A delayed or missed run does not lose a tick: D1 retains the due time and the next run can claim it later.
- One workflow run processes at most five due worlds and uses a non-cancelling concurrency group.
- Each claim has a 300-second lease. A completed tick commits the request hash, report, state hash, and previous/event hashes through the Worker API.
- Each world advances at most one tick per successful claim. There is no burst catch-up after a delayed run.
- The runner advances the in-game hour by one per tick. The world's real-time interval is configured independently (300 seconds to 24 hours; default one hour).

## Safety

- New worlds are paused by default. The runner only claims worlds whose owner explicitly resumed them.
- The Worker verifies lease ownership, sequential tick number, world ID/seed, and payload bounds before committing.
- Identical completion retries are idempotent; conflicting reuse of a tick is rejected.
- Five consecutive failures pause a world. The runner records only bounded error types in its artifact and never logs the bearer token.
- The runner makes zero model calls, downloads no full text, and executes no discovered code.
- GitHub Actions uses the public repository's standard `ubuntu-latest` runner; no paid runner, GPU, or external automation wallet is used.

## Required configuration

Before enabling the workflow, configure these GitHub Actions repository secrets:

- `SCOFOX_CONTROL_URL`: HTTPS Worker base URL.
- `SCOFOX_API_TOKEN`: must match the Worker-side `SYSTEM_API_TOKEN` value.

The workflow references these names, but secret values have not been inspected or changed. Until both are configured, scheduled runs produce a `blocked_missing_configuration` report and do not call the API. The token is sent only in the Authorization header. It is never placed in the workflow file, report artifact, or PWA.

## Release dependencies

Before enabling the workflow on `main`:

1. Review and merge the D1 world API code.
2. Apply migrations `0002_mobile_conversations.sql`, `0003_reviewed_knowledge.sql`, and `0004_world_ticks.sql` to the existing D1 database in order.
3. Configure Access for `/app*` and `/v1/mobile*`.
4. Create and inspect an initial schema-v1 world snapshot; keep the world paused until ready.
5. Verify claim/complete/fail with a test world, then resume it and observe a successful scheduled tick.

The Cloudflare Workers Builds integration can publish Worker code when `cloudflare/` changes reach `main`. Do not merge/release the Worker API until the migration and Access prerequisites are ready. This workflow is not a deployment workflow.

## Manual operation

After the runner workflow is merged to the default branch, use **Actions → Scofox world ticks → Run workflow** to perform a bounded poll. If no active world is due, the run reports `idle` and succeeds.

Each run uploads `scofox-world-tick-report.json` as a 30-day artifact. The artifact contains tick summaries and hashes, not world snapshots or credentials.
