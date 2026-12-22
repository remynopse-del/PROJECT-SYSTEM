# Secure Android chat setup (Cloudflare Access)

This change adds a phone-friendly Scofox PWA at `/app/` and a user-scoped chat API. It is designed to use Cloudflare Access for sign-in; it does not put `SYSTEM_API_TOKEN` or a Workers AI credential in the browser.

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

## Required Cloudflare dashboard setup

Do this only after the code is reviewed and intentionally deployed.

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
5. Keep the existing server-to-server API paths outside these Access path rules. GitHub Actions continues using the encrypted `SYSTEM_API_TOKEN` secret for its automation routes.
6. Test the Access-protected app in a private/incognito browser session and confirm the expected account is the only allowed identity.

The path patterns are deliberate: Cloudflare documents that `/app/*` does not cover the parent `/app`, while `/app*` covers the parent and descendants. The same applies to `/v1/mobile*`.

Cloudflare's Worker `ctx.access.getIdentity()` API is used instead of manually trusting a browser-supplied identity header or parsing an unsigned JWT. Access must actually authenticate the request; the Worker returns 401 if the identity is missing.

Official references:
- [Protect a Worker with Cloudflare Access and read identity with ctx.access](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
- [Cloudflare Access application paths and wildcard matching](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/)

## Migration and deployment

The D1 schema migration is `cloudflare/migrations/0002_mobile_conversations.sql`. Apply it to the existing database before the new chat API is used:

```sh
cd cloudflare
npx wrangler d1 migrations apply scofox-system-db --remote
```

Do not create a second D1 database. Do not paste credentials into chat or commit them to GitHub. This repository change does not apply the migration, configure Access, or deploy the Worker automatically.

## Android use after deployment

Open this address in Chrome on Android:

```
https://scofox-control-plane.remynopse.workers.dev/app/
```

Sign in through Cloudflare Access. In Chrome, use **⋮ → Add to Home screen** (or **Install app** if offered) to place Scofox on the home screen.

## Current boundaries

- This is a first secure chat surface, not yet the full Python `ScofoxRuntime`. The Worker chat uses Workers AI and D1 conversation history; the Python runtime and evidence store are not yet connected to this endpoint.
- Conversation history is private to the Access identity, but this first version does not yet offer export or deletion controls.
- The 30-message daily cap is an application safety limit; Cloudflare AI quotas can still be exhausted independently.
- No production migration, Access policy, secret change, or deployment has been performed by this code change.
