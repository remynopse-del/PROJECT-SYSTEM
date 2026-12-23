# Secure Android chat setup (Cloudflare Access)

<badge>Current status: code live, Access and D1 migrations pending</badge>

The phone-friendly Scofox PWA is served at `/app/`. The Worker code was published automatically by the repository's configured Cloudflare Workers Builds integration after the main-branch merge. This was not a manual deployment.

Live checks on 23 December 2026:
- `GET /health` returned HTTP 200 and D1 storage reachable.
- `GET /app` returned HTTP 401 with the Worker message that Cloudflare Access sign-in is required.
- This confirms the app route is live and fails closed when the request has no Access identity.
- No D1 migration has been applied for the mobile features; no Access application/policy or secret was changed.

**Do not enable Access for the app until the migrations below are applied.** Otherwise authenticated requests will reach code that expects tables which do not yet exist.

## What is implemented

- The Worker serves the PWA from `cloudflare/public/`.
- `/app*` and `/v1/mobile*` require a Cloudflare Access identity in the Worker request context. The code fails closed when no identity is present.
- The browser API uses the authenticated Access identity; it never receives the server-to-server bearer token.
- Chat sessions and messages are stored in D1 and partitioned by Access identity.
- A conversation can only be read or continued by its owner.
- Mutating chat requests require an exact same-origin `Origin` header and reject cross-site Fetch Metadata.
- User chat is limited to 30 requests per account per UTC day.
- Request length and model output are bounded. No tool execution is exposed through this endpoint.
- The service worker caches only the static app shell, never API responses or conversation content.
- The chat can retrieve approved claims from a server-synchronized reviewed-knowledge snapshot and display source relationships/evidence cards. It is not a live web-search tool and does not call the Python runtime directly.

## Required Cloudflare dashboard setup

Do this after applying the D1 migrations and confirming the live Worker version.

1. Open the [Cloudflare dashboard](https://dash.cloudflare.com/) and select the account that owns `scofox-control-plane`.
2. Open **Zero Trust → Access controls → Applications**.
3. Create a **Self-hosted** application for the existing Worker hostname:
   - Domain: `scofox-control-plane.remynopse.workers.dev`
   - Path: `/app*`
   - Policy: **Allow** only the email address you intend to use for Scofox.
4. Create a second **Self-hosted** application for the same hostname:
   - Domain: `scofox-control-plane.remynopse.workers.dev`
   - Path: `/v1/mobile*`
   - Use the same allow policy.
5. Keep existing server-to-server API paths outside these Access path rules. GitHub Actions continues using the encrypted `SYSTEM_API_TOKEN` secret for automation routes.
6. Test the Access-protected app in a private/incognito browser session and confirm the expected account is the only allowed identity.

The path patterns are deliberate: Cloudflare documents that `/app/*` does not cover the parent `/app`, while `/app*` covers the parent and descendants. The same applies to `/v1/mobile*`.

Cloudflare's Worker `ctx.access.getIdentity()` API is used instead of manually trusting a browser-supplied identity header or parsing an unsigned JWT. Access must actually authenticate the request; the Worker returns 401 if the identity is missing.

Official references:
- [Protect a Worker with Cloudflare Access and read identity with ctx.access](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
- [Cloudflare Access application paths and wildcard matching](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/)

## D1 migration and deployment order

The existing database is `scofox-system-db`. Do not create another database.

1. Apply `cloudflare/migrations/0002_mobile_conversations.sql`.
2. Apply `cloudflare/migrations/0003_reviewed_knowledge.sql`.
3. Only then configure the two Access applications above and test sign-in/chat.

The existing `0001_initial.sql` migration is already applied. The world-tick D1 migration `0004_world_ticks.sql` is still in an unmerged pull request; do not apply it unless that separate feature is reviewed and intentionally released.

Run migrations from the `cloudflare` directory:

```sh
npx wrangler d1 migrations apply scofox-system-db --remote
```

Do not paste credentials into chat or commit them to GitHub. Do not change `SYSTEM_API_TOKEN` or other secrets as part of this setup.

## Android use after setup

Open this address in Chrome on Android:

```
https://scofox-control-plane.remynopse.workers.dev/app/
```

Sign in through Cloudflare Access. In Chrome, use **⋮ → Add to Home screen** (or **Install app** if offered) to place Scofox on the home screen.

## Important deployment behavior

The repository is connected to Cloudflare Workers Builds with `cloudflare/` as its root directory. A merge to `main` that changes files under `cloudflare/` may automatically publish a new Worker version. The GitHub Actions workflow named **Cloudflare Worker type check** only type-checks code; it is not the deployment mechanism.

Therefore, do not merge future Cloudflare code changes until their production impact, D1 migration order, Access policy, and release timing have been reviewed. A passing GitHub check does not mean a migration or Access setup has happened.

## Current boundaries

- This is a secure chat surface, not yet the full Python `ScofoxRuntime`. The Worker chat uses Workers AI and D1 conversation history.
- The reviewed-knowledge projection is an explicit server-to-server sync boundary. It does not mean the Python research runner or local runtime is automatically synchronized in real time.
- Conversation history is private to the Access identity, but this first version does not yet offer export or deletion controls.
- The 30-message daily cap is an application safety limit; Cloudflare AI quotas can still be exhausted independently.
- The live PWA route currently returns 401 until Access is configured. D1 migrations 0002 and 0003 remain unapplied.
