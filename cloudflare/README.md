# Scofox Cloudflare control plane (scaffold)

This folder contains the first provider adapter scaffold for the free-first architecture.

## Components

- Worker: lightweight authenticated API and queue coordinator.
- D1: durable cloud-side job and control state.
- GitHub Actions: bounded Python research runner, triggered by the Cloudflare schedule and claiming work from the durable D1 queue.
- Local SQLite: portable archive and contract-test adapter.

## Routes

- `GET /health`: public, non-sensitive liveness and D1 reachability.
- `GET /v1/status`: authenticated queue pause state, daily usage and job counts.
- `POST /v1/jobs`: authenticated enqueue with allowlisted job types and idempotency key.
- `POST /v1/jobs/claim`: authenticated atomic claim with an expiring lease.
- `POST /v1/jobs/:id/complete` and `/fail`: authenticated lease-owner completion/failure.
- `POST /v1/queue/pause`: authenticated emergency pause/resume.
- `POST /v1/sources/batch`: authenticated ingestion of up to 50 bibliographic metadata records; duplicates are ignored.
- `POST /v1/chat/completions`: authenticated, server-to-server Workers AI inference using the configured `CHAT_MODEL`; bounded text-only chat, no tools or streaming.

## Scheduled offline research

A Cloudflare Cron Trigger runs daily at 08:00 UTC. It first inserts an idempotent `research.metadata` job into D1, then dispatches `scofox_research_tick` to GitHub Actions. If GitHub dispatch is temporarily unavailable, the durable job remains queued for the next trigger. The runner claims a leased job, rotates through a 14-topic research list, queries Crossref, OpenAlex, and arXiv metadata APIs (five results per provider maximum), posts bibliographic metadata to D1, and completes or fails the job. Failed or interrupted jobs can be retried after lease expiry. It does not download article full text, call a paid model API, or execute discovered code. A small run report is retained as a GitHub Actions artifact for 30 days; durable source metadata is stored in D1.

The scheduler needs a fine-grained GitHub personal access token scoped only to this repository with **Contents: write**, because GitHub's repository-dispatch endpoint requires that permission. Store it as the Cloudflare Worker secret `GITHUB_DISPATCH_TOKEN`. Store the same strong random API secret as `SYSTEM_API_TOKEN` in Cloudflare and `SCOFOX_API_TOKEN` in GitHub Actions repository secrets. Set `SCOFOX_CONTROL_URL` in GitHub Actions repository secrets to the deployed Worker HTTPS URL. Never paste either token into chat, source files, or workflow logs.

## Security and operational boundaries

- Set `SYSTEM_API_TOKEN` as a Wrangler secret. Never place it in `wrangler.toml`, Git, Pages assets, or issue comments.
- The scaffold is not verified as deployed. `wrangler.toml` now contains the owner-supplied D1 database ID, but that alone does not prove the remote database exists or migrations are applied. The daily schedule does nothing useful until the owner configures both Worker secrets, adds the GitHub Actions secrets, and explicitly deploys.
- Job types are allowlisted; payloads are data, never shell commands or code.
- Keep the API token private and rotate it if it is exposed.
- The control plane and chat route currently use one shared bearer token for trusted server-to-server automation. **Never embed `SYSTEM_API_TOKEN` in Android JavaScript, local storage, a PWA bundle, or a URL.** Before any direct browser/mobile access, add Cloudflare Access or another user-specific authentication/session layer, scoped roles, CSRF protection, audit events, and rate limiting.
- The health endpoint intentionally reveals only whether D1 can answer a trivial query.
- The queue pauses when instructed. Provider quota errors must be translated into a pause by the runner; this scaffold does not guess remaining quota.
- Workers AI is attached through the `AI` binding. The chat route uses `CHAT_MODEL` (default `@cf/meta/llama-3.1-8b-instruct`) and returns a chat-completions-shaped response for the existing Python adapter. It is an inference endpoint only: it does not query the evidence store, update claims, or execute tools.
- D1 writes are deliberately compact. If the daily quota is exhausted, requests may fail; local SQLite backups remain the recovery source.

## Local setup (only when the owner chooses to connect Cloudflare)

1. Install Node.js and Wrangler locally.
2. Authenticate with the owner's Cloudflare account.
3. Confirm that the D1 database ID already configured in `wrangler.toml` belongs to the selected account; do not create a second database or replace the ID without checking.
4. Apply migrations with `npx --yes wrangler@4 d1 migrations apply scofox-system --remote`.
5. Configure the four GitHub repository secrets required by `.github/workflows/deploy-scofox-cloudflare.yml`, then run that workflow manually with the exact confirmation value `DEPLOY`. It applies migrations, deploys the Worker, installs the Worker secrets, and deploys again.
6. After deployment, set `SCOFOX_CONTROL_URL` to the exact deployed Worker URL and `SCOFOX_API_TOKEN` to the same secret value as `SYSTEM_API_TOKEN`.
7. Test `GET /health`, then authenticated enqueue/claim/complete, metadata ingestion, and pause/resume using synthetic data.

The GitHub token should have only repository `Contents: write` permission and an expiry date. It is used only to trigger a workflow; it does not modify repository files.

Do not create or upgrade a paid plan. If the account requires a paid plan, stop and retain the local adapter.

## Remaining work

- Add adapter contract tests against D1 local mode and exercise the scheduler end to end.
- Add lease heartbeat and owner-checked cancellation.
- Add an audit trail and API rate limits.
- Add dashboard-specific authentication before exposing private data.


## What “offline research” means — and does not mean

Offline means the owner does not need to keep ChatGPT open: a deployed schedule can collect, index and organize permitted public research while the owner is away. It does not mean internet-free operation, model retraining, independent consciousness or unlimited autonomous web browsing. The current runner is metadata-only and makes no model calls. Cloudflare is the scheduler/control plane; GitHub Actions is the bounded worker; D1 is persistent memory. A later synthesis model is a separate design and cost/privacy decision.

See [CLOUD_RESEARCH_RUNTIME_PRIORITY_PLAN.md](CLOUD_RESEARCH_RUNTIME_PRIORITY_PLAN.md) for the P0 roadmap, staged job types, deployment gates and acceptance criteria.

## Free-tier limits verified 2026-12-21

- Cloudflare Workers Free: 100,000 requests/day and 10 ms CPU per invocation. This is suitable for lightweight scheduling and API coordination, not running a large language model. https://developers.cloudflare.com/workers/platform/limits/
- Cloudflare D1 Free: 5 million rows read/day, 100,000 rows written/day, 5 GB total storage across the account; free-tier daily limits are enforced. https://developers.cloudflare.com/d1/platform/pricing/ and https://developers.cloudflare.com/d1/platform/limits/
- Cron Triggers run scheduled Worker handlers on UTC time. https://developers.cloudflare.com/workers/configuration/cron-triggers/
- GitHub Actions usage depends on repository visibility and account plan. Standard hosted runners are free for public repositories; private repositories have plan allowances and possible charges beyond them. https://docs.github.com/en/billing/concepts/product-billing/github-actions

These limits can change. Re-check before deployment and monitor usage. The system must pause on quota exhaustion; it must never upgrade or spend automatically.