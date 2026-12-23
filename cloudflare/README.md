# Scofox Cloudflare control plane

The control plane is deployed and has passed a manual end-to-end metadata research test. It is designed for a free-first architecture: Cloudflare Worker for scheduling/API coordination, D1 for durable queue and source metadata, and GitHub Actions for bounded Python research work.

## Live deployment (verified 2026-12-21)

- **Worker:** [https://scofox-control-plane.remynopse.workers.dev](https://scofox-control-plane.remynopse.workers.dev)
- **Health:** `GET /health` returned HTTP 200 with D1 reachable.
- **D1 database:** `scofox-system-db`, ID `54b9cd55-d839-4318-aa81-c3e75d91148a`.
- **Schema:** `0001_initial.sql` applied successfully.
- **Current production version:** verify the newest successful deployment in the Cloudflare Workers Builds dashboard; each successful commit creates a new version.
- **Repository:** `remynopse-del/PROJECT-SYSTEM`, branch `main`, Workers Builds root directory `cloudflare`.
- **Build token:** `PROJECT-SYSTEM-WORKERS-BUILDS`, scoped to Account Settings Read, D1 Edit, Workers Scripts Edit, User Details Read, and Memberships Read. No Zone policy.
- **Preview builds:** disabled in Workers Builds; `preview_urls = false` in Wrangler configuration.
- **Secrets:** encrypted Worker secret `SYSTEM_API_TOKEN`; GitHub repository secrets `SCOFOX_CONTROL_URL` and `SCOFOX_API_TOKEN`. Secret values must never be committed or pasted into chat.

The manual GitHub Actions run [#50798230853](https://github.com/remynopse-del/PROJECT-SYSTEM/actions/runs/50798230853) succeeded. Crossref, OpenAlex and arXiv returned five records each; 15 bibliographic metadata records were inserted into D1 with no provider failures. The run made zero model calls and downloaded no full text.

## Components

- Worker: lightweight authenticated API and queue coordinator.
- D1: durable cloud-side job, usage, control, and source metadata state.
- GitHub Actions: bounded Python research runner.
- Local SQLite: portable archive and contract-test adapter.

## Routes

- `GET /health`: public, non-sensitive liveness and D1 reachability.
- `GET /v1/status`: authenticated queue pause state, daily usage and job counts.
- `POST /v1/jobs`: authenticated enqueue with allowlisted job types and idempotency key.
- `POST /v1/jobs/claim`: authenticated atomic claim with an expiring lease.
- `POST /v1/jobs/:id/complete` and `/fail`: authenticated lease-owner completion/failure.
- `POST /v1/queue/pause`: authenticated emergency pause/resume.
- `POST /v1/sources/batch`: authenticated ingestion of up to 50 bibliographic metadata records; duplicates are ignored.
- `POST /v1/chat/completions`: authenticated, server-to-server Workers AI inference using `CHAT_MODEL`; bounded text-only chat, no tools or streaming.

## Scheduled research

- Cloudflare Cron Trigger runs daily at **08:00 UTC** and inserts an idempotent `research.metadata` job into D1.
- GitHub Actions runs daily at **08:05 UTC**, claims the queued job, and executes one bounded research cycle.
- The Worker does not dispatch GitHub events. **No GitHub personal access token or `GITHUB_DISPATCH_TOKEN` is required.**
- The runner rotates through a 14-topic research list and queries Crossref, OpenAlex and arXiv (five results per provider maximum).
- It stores bibliographic metadata, then completes or fails the leased job. Failed/interrupted jobs can be retried after lease expiry.
- The runner does not download article full text, call a paid model API, or execute discovered code.
- A small run report is retained as a GitHub Actions artifact for 30 days; durable source metadata and queue state are stored in D1.

The first manual end-to-end run succeeded. The first naturally scheduled run remains to be observed.

## Security and operational boundaries

- `SYSTEM_API_TOKEN` is an encrypted production Worker secret; the same strong random value is stored as GitHub's encrypted `SCOFOX_API_TOKEN` repository secret.
- `SCOFOX_CONTROL_URL` is the deployed Worker HTTPS URL stored as a GitHub repository secret.
- The Workers Builds token is restricted to the single Cloudflare account and the five permissions listed above. Keep it private; rotate it if exposed.
- Never place `SYSTEM_API_TOKEN` in `wrangler.toml`, Git, Pages assets, Android JavaScript, local storage, a PWA bundle, URLs, or issue comments.
- Before direct browser/mobile access, add Cloudflare Access or another user-specific authentication/session layer, scoped roles, CSRF protection, audit events, and rate limiting.
- Job types are allowlisted; payloads are data, never shell commands or code.
- The health endpoint intentionally reveals only whether D1 can answer a trivial query.
- The queue can be paused through the authenticated API. Provider quota errors should be translated into a pause by the runner; the scaffold does not guess remaining quota.
- Workers AI is attached through the `AI` binding. The chat route is inference only: it does not query the evidence store, update claims, or execute tools.
- D1 writes are deliberately compact. If the daily quota is exhausted, requests may fail; local SQLite backups remain the recovery source.
- Do not create or upgrade a paid plan. If a legitimate free tier is unavailable, stop and retain the local adapter.

## Current limits

The cloud runner is a metadata collector, not a full research intelligence loop. It currently makes zero model calls, downloads no full text, and does not extract or adjudicate claims. Metadata records are not proof that the underlying claims are true.

Cloudflare Workers and D1 free-tier limits and GitHub Actions allowances can change. Re-check official pricing/limits and monitor usage. The system must pause on quota exhaustion; it must never upgrade or spend automatically.

## Remaining work

- Verify the first naturally scheduled daily run and its queue/report state.
- Add adapter contract tests against D1 local mode; exercise lease recovery, pause/resume and quota handling.
- Add lease heartbeat, owner-checked cancellation, audit trail and API rate limits.
- Add dashboard-specific authentication before exposing private data.
- Add lawful open-access full-text retrieval and source-grounded claim extraction only after rights, provenance and retention handling are implemented.

## What “offline research” means — and does not mean

Offline means the owner does not need to keep ChatGPT open: a deployed schedule can collect, index and organize permitted public research while the owner is away. It does not mean internet-free operation, model retraining, independent consciousness or unlimited autonomous web browsing. Cloudflare is the scheduler/control plane; GitHub Actions is the bounded worker; D1 is persistent memory. A later synthesis model is a separate design and cost/privacy decision.

See [CLOUD_RESEARCH_RUNTIME_PRIORITY_PLAN.md](CLOUD_RESEARCH_RUNTIME_PRIORITY_PLAN.md) for the staged roadmap and acceptance criteria.


## Android chat (Access-protected)

A private Scofox PWA is served at `/app/`. Its API routes are `/v1/mobile/me`, `/v1/mobile/sessions`, `/v1/mobile/sessions/:id`, and `/v1/mobile/chat`. They use Cloudflare Access identity via `ctx.access`, store owner-scoped sessions/messages in D1, enforce same-origin mutations, and apply a 30-request daily cap per identity. They do not accept the shared `SYSTEM_API_TOKEN` from a browser.

Before enabling this feature, apply migration `0002_mobile_conversations.sql` to the existing D1 database and configure Access path applications for `/app*` and `/v1/mobile*`. Follow [the Android Access setup guide](../docs/SCOFOX_ANDROID_ACCESS_SETUP.md). The PWA caches only static shell assets; private chat API responses are never cached.

The chat route is a bounded Workers AI interface. It can retrieve approved claims from the reviewed-knowledge projection synced server-to-server into D1 and display source evidence cards. This is not a direct live connection to the Python runtime or research runner; projection sync remains an explicit separate operation.


## World state and tick API (pending release)

The current development branch adds migration `0004_world_ticks.sql` and the following endpoints:

- Access-authenticated mobile API:
  - `POST /v1/mobile/worlds` creates a paused world from a schema-v1 snapshot (maximum three worlds per account).
  - `GET /v1/mobile/worlds` and `GET /v1/mobile/worlds/:id` list and inspect owner-scoped worlds.
  - `GET /v1/mobile/worlds/:id/events` returns newest-first bounded tick history (`before_tick` paginates backward).
  - `POST /v1/mobile/worlds/:id/pause` and `/resume` control each world independently.
- Server-to-server API, protected by `SYSTEM_API_TOKEN`:
  - `POST /v1/world-ticks/claim` leases one due active world.
  - `POST /v1/world-ticks/:id/complete` validates the next snapshot and commits an integrity event.
  - `POST /v1/world-ticks/:id/fail` releases the lease with bounded retry/backoff; five consecutive failures pause the world.

New worlds start paused with a configurable 5-minute to 24-hour tick interval (default one hour). Tick completion is sequential and idempotent; snapshots are bounded to 256 KiB and reports to 64 KiB. The API does not itself schedule ticks. The Python remote-journal adapter and five-minute GitHub Actions poller are included in the stacked runner PR, but neither is merged into main or active yet.

**This code and migration are in an unmerged pull request. They are not deployed and migration 0004 has not been applied.** Do not merge the Cloudflare changes until migrations 0002, 0003, and 0004 have been applied in order, Access policies are configured, and the runner is ready. Because Workers Builds is connected to `main`, merging files under `cloudflare/` may automatically publish the Worker.
