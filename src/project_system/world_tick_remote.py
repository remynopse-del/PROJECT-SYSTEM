"""Authenticated server-to-server adapter for the Cloudflare world-tick API."""
from __future__ import annotations

import json
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


class RemoteWorldTickError(RuntimeError):
    """The remote world-tick API rejected or could not complete an operation."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class RemoteWorldTickJournal:
    """Adapt the Worker claim/complete API to the local journal interface.

    A claimed snapshot is cached for this one lease. D1 remains authoritative:
    commit sends the complete request, report, and next snapshot to the Worker,
    which validates the lease and writes the hash-chain event atomically.
    """

    def __init__(
        self,
        base_url: str,
        token: str,
        worker_id: str,
        world_id: str,
        claimed_snapshot: Mapping[str, Any],
        *,
        timeout_seconds: float = 30,
    ) -> None:
        if not base_url.startswith("https://"):
            raise ValueError("Remote control URL must use HTTPS")
        if not token.strip() or not worker_id.strip() or not world_id.strip():
            raise ValueError("Token, worker ID, and world ID are required")
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.worker_id = worker_id
        self.world_id = world_id
        self._snapshot = dict(claimed_snapshot)
        self.timeout_seconds = timeout_seconds

    def _post(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        try:
            encoded = json.dumps(
                payload, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False,
            ).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise RemoteWorldTickError("World tick payload is not JSON-compatible") from exc
        request = Request(
            self.base_url + path,
            data=encoded,
            headers={
                "Authorization": "Bearer " + self.token,
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Scofox-World-Tick-Runner/0.1",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                raw = response.read(64 * 1024 + 1)
                if len(raw) > 64 * 1024:
                    raise RemoteWorldTickError("World tick API response exceeded its size limit")
                result = json.loads(raw) if raw else {}
        except HTTPError as exc:
            detail = exc.read(1000).decode("utf-8", errors="replace")
            raise RemoteWorldTickError(
                f"World tick API returned HTTP {exc.code}: {detail}",
                status_code=exc.code,
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise RemoteWorldTickError(f"World tick API request failed: {type(exc).__name__}") from exc
        except json.JSONDecodeError as exc:
            raise RemoteWorldTickError("World tick API returned invalid JSON") from exc
        if not isinstance(result, dict):
            raise RemoteWorldTickError("World tick API returned an unsupported response")
        if isinstance(result.get("error"), str):
            raise RemoteWorldTickError(result["error"])
        return result

    def load_state(self, world_id: str) -> dict[str, Any] | None:
        if world_id != self.world_id:
            raise RemoteWorldTickError("Remote journal lease belongs to a different world")
        return dict(self._snapshot)

    def commit(
        self,
        world_id: str,
        tick: int,
        request: Mapping[str, Any],
        report: Mapping[str, Any],
        state: Mapping[str, Any],
    ) -> dict[str, Any]:
        if world_id != self.world_id:
            raise RemoteWorldTickError("Remote journal lease belongs to a different world")
        if request.get("tick") != tick or report.get("tick") != tick or state.get("tick") != tick:
            raise RemoteWorldTickError("Request, report, and next snapshot ticks must agree")
        if state.get("world_id") != world_id:
            raise RemoteWorldTickError("Next snapshot world ID does not match the lease")
        result = self._post(
            "/v1/world-ticks/" + quote(world_id, safe="") + "/complete",
            {
                "worker_id": self.worker_id,
                "tick": tick,
                "request": dict(request),
                "report": dict(report),
                "state": dict(state),
            },
        )
        if result.get("committed") is not True:
            raise RemoteWorldTickError("World tick API did not confirm the commit")
        return result
