# Scofox Cloudflare control plane (scaffold)

This folder contains the first provider adapter scaffold for the free-first architecture.

## Components

- Worker: lightweight authenticated API and queue coordinator.
- D1: durable cloud-side job and control state.
- GitHub Actions: bounded Python research runner (a separate milestone).
- Local SQLite: portable archive and contract-test adapter.

## Routes

- `GET /health`: public, non-sensitive liveness and D1 reachability.
- `GET /v1/status`: authenticated queue pause state, daily usage and job counts.
- `POST /v1/jobs`: authenticated enqueue with allowlisted job types and idempotency key.
- `POST /v1/jobs/claim`: authenticated atomic claim with an expiring lease.
- `POST /v1/jobs/:id/complete` and `/fail`: authenticated lease-owner completion/failure.
- `POST /v1/queue/pause`: authenticated emergency pause/resume.

## Security and operational boundaries

- Set `SYSTEM_API_TOKEN` as a Wrangler secret. Never place it in `wrangler.toml`, Git, Pages assets, or issue comments.
- The scaffold is not deployed and has no live account, database ID, or token.
- Job types are allowlisted; payloads are data, never shell commands or code.
- Keep the API token private and rotate it if it is exposed.
- The first version uses one shared token for trusted automation. Before exposing a dashboard to browsers or multiple users, add user-specific authentication, scoped roles, CSRF protection, audit events, and rate limiting.
- The health endpoint intentionally reveals only whether D1 can answer a trivial query.
- The queue pauses when instructed. Provider quota errors must be translated into a pause by the runner; this scaffold does not guess remaining quota.
- D1 writes are deliberately compact. If the daily quota is exhausted, requests may fail; local SQLite backups remain the recovery source.

## Local setup (only when the owner chooses to connect Cloudflare)

1. Install Node.js and Wrangler locally.
2. Authenticate with the owner's Cloudflare account.
3. Create a D1 database named `scofox-system` and replace the placeholder database ID in `wrangler.toml`.
4. Apply migrations with `npx wrangler d1 migrations apply scofox-system --remote`.
5. Set a strong random token using `npx wrangler secret put SYSTEM_API_TOKEN`.
6. Deploy only after reviewing the account's plan, region/data location, and usage controls with the owner.
7. Test `GET /health`, then authenticated enqueue/claim/complete and pause/resume using synthetic data.

Do not create or upgrade a paid plan. If the account requires a paid plan, stop and retain the local adapter.

## Remaining work

- Add adapter contract tests against D1 local mode.
- Add lease heartbeat and owner-checked cancellation.
- Add audit trail and API rate limits.
- Add a runner workflow using a repository secret only after the owner configures it.
- Add user-facing dashboard authentication before exposing private data.
