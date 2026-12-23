"""Process a bounded number of due worlds through the authenticated D1 API."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from project_system.world_snapshot import WorldSnapshot
from project_system.world_tick_remote import RemoteWorldTickJournal
from project_system.world_tick_runtime import WorldTickRuntime

MAX_WORLDS_PER_RUN = 5
LEASE_SECONDS = 300


def api_request(base_url: str, token: str, path: str, payload: dict) -> dict:
    request = Request(
        base_url.rstrip("/") + path,
        data=json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Scofox-World-Tick-Runner/0.1",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            raw = response.read(512 * 1024 + 1)
            if len(raw) > 512 * 1024:
                raise RuntimeError("Control plane response exceeded 512 KiB.")
            result = json.loads(raw) if raw else {}
    except HTTPError as exc:
        detail = exc.read(1000).decode("utf-8", errors="replace")
        raise RuntimeError(f"Control plane returned HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"Control plane request failed: {type(exc).__name__}") from exc
    if not isinstance(result, dict):
        raise RuntimeError("Control plane returned an unsupported response.")
    if isinstance(result.get("error"), str):
        raise RuntimeError(result["error"])
    return result


def run_cycle(now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    base_url = os.environ.get("SCOFOX_CONTROL_URL", "").strip()
    token = os.environ.get("SCOFOX_API_TOKEN", "").strip()
    if not base_url.startswith("https://") or not token:
        raise RuntimeError("Set HTTPS SCOFOX_CONTROL_URL and SCOFOX_API_TOKEN in repository secrets.")

    run_id = os.environ.get("GITHUB_RUN_ID", "local")
    run_attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "1")
    worker_id = f"github-actions:{run_id}:{run_attempt}"
    completed: list[dict] = []
    failures: list[dict] = []
    claimed = 0

    for _ in range(MAX_WORLDS_PER_RUN):
        claim = api_request(base_url, token, "/v1/world-ticks/claim", {
            "worker_id": worker_id,
            "lease_seconds": LEASE_SECONDS,
        })
        world = claim.get("world")
        if world is None:
            break
        if not isinstance(world, dict):
            raise RuntimeError("Claim endpoint returned an invalid world record.")
        world_id = world.get("world_id")
        if not isinstance(world_id, str) or not world_id:
            raise RuntimeError("Claimed world has no valid ID.")
        claimed += 1

        try:
            snapshot_data = world.get("snapshot")
            if not isinstance(snapshot_data, dict):
                raise RuntimeError("Claimed world has no snapshot object.")
            snapshot = WorldSnapshot.from_dict(snapshot_data)
            if snapshot.world_id != world_id or snapshot.tick != world.get("last_tick"):
                raise RuntimeError("Claimed world snapshot does not match its stored tick head.")

            raw_actions = world.get("actions", [])
            if not isinstance(raw_actions, list) or len(raw_actions) > 20:
                raise RuntimeError("Claimed world actions are invalid.")
            action_ids: list[str] = []
            action_tags: list[str] = list(snapshot.player_action_tags)
            for action in raw_actions:
                if not isinstance(action, dict):
                    raise RuntimeError("Claimed world action is invalid.")
                action_id = action.get("action_id")
                tags = action.get("tags")
                if not isinstance(action_id, str) or not action_id:
                    raise RuntimeError("Claimed world action has no valid ID.")
                if not isinstance(tags, list) or not tags or len(tags) > 8 or any(
                    not isinstance(tag, str) or not tag or len(tag) > 64
                    for tag in tags
                ):
                    raise RuntimeError("Claimed world action tags are invalid.")
                action_ids.append(action_id)
                for tag in tags:
                    if tag not in action_tags:
                        action_tags.append(tag)

            journal = RemoteWorldTickJournal(
                base_url=base_url,
                token=token,
                worker_id=worker_id,
                world_id=world_id,
                claimed_snapshot=snapshot.to_dict(),
            )
            runtime = WorldTickRuntime(journal)
            next_hour = (snapshot.hour + 1) % 24
            execution, next_snapshot = runtime.advance_snapshot(
                snapshot, hour=next_hour, player_action_tags=tuple(action_tags),
                action_ids=tuple(action_ids),
            )
            completed.append({
                "world_id": world_id,
                "tick": next_snapshot.tick,
                "status": "committed",
                "replayed": bool(execution.commit.get("replayed", False)),
                "event_hash": execution.commit.get("event_hash"),
                "next_tick_at": execution.commit.get("next_tick_at"),
                "npc_decisions": len(execution.report.npc_decisions),
                "encounter_created": execution.report.encounter is not None,
            })
        except Exception as exc:
            try:
                api_request(
                    base_url, token,
                    "/v1/world-ticks/" + quote(world_id, safe="") + "/fail",
                    {"worker_id": worker_id, "error": type(exc).__name__ + ": " + str(exc)[:700]},
                )
            except Exception:
                # If the control plane is unavailable or the lease expired,
                # the lease timeout makes the world reclaimable.
                pass
            failures.append({"world_id": world_id, "error_type": type(exc).__name__})

    status = "idle" if claimed == 0 else ("partial" if failures else "completed")
    report = {
        "system": "Scofox",
        "run_at": now.isoformat(),
        "status": status,
        "worker_id": worker_id,
        "worlds_claimed": claimed,
        "worlds_completed": len(completed),
        "worlds_failed": len(failures),
        "completed": completed,
        "failures": failures,
        "model_calls": 0,
        "full_text_downloaded": False,
    }
    Path("scofox-world-tick-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    try:
        report = run_cycle()
    except Exception as exc:
        print(f"Scofox world tick cycle failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if report["worlds_failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
