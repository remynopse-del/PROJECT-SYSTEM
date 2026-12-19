# Mobile research interface

PROJECT-SYSTEM includes an installable, mobile-first web interface for browsing local claims and source metadata.

## Run locally

Install the project, initialise the knowledge database, and start the server:

```bash
pip install -e .
project-system init
project-system-web
```

Open `http://127.0.0.1:8765` on the same device. To use it from another device on a trusted private network, explicitly set `--host 0.0.0.0` and use the computer's LAN address. Do not expose this unauthenticated server to the public internet.

On a compatible phone browser, use the browser menu's **Add to Home screen** / **Install app** action.

## API

- `GET /api/health` — health and read-only mode.
- `GET /api/claims` — claims currently stored.
- `GET /api/claims/search?q=...` — full-text search.
- `GET /api/sources` — registered source metadata.

The interface is deliberately read-only. It has no endpoints for modifying evidence, uploading books, invoking models, changing permissions, or controlling the simulation. Continue to use the CLI and review workflow for changes.

## Security boundary

The server binds to localhost by default. The optional LAN bind is for trusted local networks only. Before any hosted or public deployment, implement authentication, authorisation, TLS, rate limits, audit logging, backup/restore, and explicit user consent. The service worker caches only the static application shell, never private API responses.
