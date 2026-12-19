"""Read-only, phone-friendly web interface for the local knowledge store.

The server binds to localhost by default. It deliberately exposes no mutation,
simulation-control, model, or file-upload endpoints.
"""
from __future__ import annotations

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import __version__
from .store import KnowledgeStore

STATIC_DIR = Path(__file__).with_name("web_static")


def create_handler(database: str | Path):
    store = KnowledgeStore(database)

    class Handler(BaseHTTPRequestHandler):
        server_version = f"PROJECT-SYSTEM/{__version__}"

        def _send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; connect-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status: int, payload: dict | list) -> None:
            self._send(status, json.dumps(payload, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/health":
                self._json(200, {"status": "ok", "version": __version__, "mode": "read_only"})
            elif parsed.path == "/api/claims":
                claims = store.list_claims()
                self._json(200, {"items": claims, "count": len(claims)})
            elif parsed.path == "/api/sources":
                sources = store.list_sources()
                self._json(200, {"items": sources, "count": len(sources)})
            elif parsed.path == "/api/claims/search":
                query = parse_qs(parsed.query).get("q", [""])[0].strip()
                if not query:
                    self._json(400, {"error": "Provide a non-empty q search parameter"})
                    return
                try:
                    items = store.search_claims(query, 50)
                except Exception as exc:
                    self._json(400, {"error": str(exc)})
                    return
                self._json(200, {"items": items, "count": len(items)})
            elif parsed.path in {"/", "/index.html", "/app.js", "/styles.css", "/manifest.webmanifest", "/service-worker.js"}:
                names = {"/": "index.html", "/index.html": "index.html", "/app.js": "app.js",
                         "/styles.css": "styles.css", "/manifest.webmanifest": "manifest.webmanifest",
                         "/service-worker.js": "service-worker.js"}
                name = names[parsed.path]
                content_types = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                                 ".css": "text/css; charset=utf-8", ".webmanifest": "application/manifest+json"}
                try:
                    body = (STATIC_DIR / name).read_bytes()
                except OSError:
                    self._json(500, {"error": "Web assets are missing from this installation"})
                    return
                self._send(200, body, content_types[Path(name).suffix])
            else:
                self._json(404, {"error": "Not found"})

        def do_POST(self) -> None:
            self._json(405, {"error": "This interface is read-only"})

        def log_message(self, format: str, *args) -> None:
            if os.environ.get("PROJECT_SYSTEM_WEB_LOG") == "1":
                super().log_message(format, *args)

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local read-only PROJECT-SYSTEM mobile web interface")
    parser.add_argument("--db", default=".project-system/knowledge.db")
    parser.add_argument("--host", default="127.0.0.1", help="Defaults to localhost; do not expose publicly without authentication and TLS")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), create_handler(args.db))
    print(f"PROJECT-SYSTEM read-only web interface: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
