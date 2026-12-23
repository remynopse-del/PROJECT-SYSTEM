"""Authenticated server-side sync for the reviewed knowledge projection."""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from typing import Any

from .projection import reviewed_projection
from .store import KnowledgeStore

MAX_SYNC_BYTES = 64 * 1024


def sync_reviewed_knowledge(
    store: KnowledgeStore,
    endpoint: str,
    token: str,
    *,
    timeout: float = 20.0,
) -> dict[str, Any]:
    """Send one complete reviewed snapshot; never expose the bearer token in payloads."""
    parsed = urlsplit(endpoint)
    if parsed.scheme != "https" or not parsed.netloc or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        raise ValueError("Endpoint must be an HTTPS base URL without query or fragment")
    if not isinstance(token, str) or not token.strip():
        raise ValueError("A server-side API token is required")
    if timeout <= 0:
        raise ValueError("Timeout must be positive")

    payload = reviewed_projection(store)
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(encoded) > MAX_SYNC_BYTES:
        raise ValueError(f"Reviewed snapshot exceeds the {MAX_SYNC_BYTES}-byte sync limit")
    request = Request(
        endpoint.rstrip("/") + "/v1/knowledge/projection/sync",
        data=encoded,
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(f"Knowledge sync failed with HTTP {exc.code}") from None
    except (URLError, TimeoutError, OSError):
        raise RuntimeError("Knowledge sync could not reach the control plane") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RuntimeError("Knowledge sync returned an invalid response") from None

    if not isinstance(result, dict) or result.get("active") is not True:
        raise RuntimeError("The snapshot was not made active; retry with a fresh export")
    return result
