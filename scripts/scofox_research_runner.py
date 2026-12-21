"""Run one bounded, metadata-only Scofox research job from the durable queue.

This runner never downloads article full text or executes discovered code. It
uses public scholarly catalogue APIs and stores only bibliographic metadata.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from project_system.providers import PROVIDERS

TOPICS = (
    "continual learning and memory for AI agents",
    "agent reliability evaluation and tool use",
    "cognitive architectures working memory attention and planning",
    "neuroscience memory consolidation and learning mechanisms",
    "consciousness theories global neuronal workspace integrated information",
    "complex adaptive systems emergence and artificial life",
    "causal inference world models and model-based planning",
    "evolutionary computation adaptation and transfer learning",
    "history of alchemy experimental practices and early chemistry",
    "anthropology ritual cognition and social coordination",
    "history of magic and comparative folklore primary sources",
    "parapsychology controlled experiments replication and meta-analysis",
    "AI software security sandboxing and safe autonomous agents",
    "database portability durable queues and distributed systems",
)


def topic_for_day(day: datetime) -> str:
    """Rotate through research domains deterministically, one theme per UTC day."""
    return TOPICS[day.date().toordinal() % len(TOPICS)]


def api_request(base_url: str, token: str, path: str, payload: dict) -> dict:
    request = Request(
        base_url.rstrip("/") + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Scofox-Research-Runner/0.1",
        },
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        content = response.read()
        return json.loads(content) if content else {}


def run_cycle(now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    base_url = os.environ.get("SCOFOX_CONTROL_URL", "").strip()
    token = os.environ.get("SCOFOX_API_TOKEN", "").strip()
    if not base_url or not token:
        raise RuntimeError("Set SCOFOX_CONTROL_URL and SCOFOX_API_TOKEN in repository secrets.")
    if not base_url.startswith("https://"):
        raise RuntimeError("SCOFOX_CONTROL_URL must use HTTPS.")

    run_id = os.environ.get("GITHUB_RUN_ID", "local")
    worker_id = "github-actions:" + run_id
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        api_request(base_url, token, "/v1/jobs", {
            "job_type": "research.metadata",
            "payload": {"scheduled_at": now.isoformat()},
            "idempotency_key": "manual-research:" + run_id,
            "max_attempts": 3,
        })

    claim = api_request(base_url, token, "/v1/jobs/claim", {
        "worker_id": worker_id,
        "lease_seconds": 900,
    })
    job = claim.get("job")
    if job is None:
        report = {
            "system": "Scofox",
            "run_at": now.isoformat(),
            "status": "idle",
            "paused": bool(claim.get("paused", False)),
            "message": "No queued research job was available.",
            "model_calls": 0,
            "full_text_downloaded": False,
        }
        Path("scofox-research-report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        return report

    job_id = job["job_id"]
    try:
        if job.get("job_type") != "research.metadata":
            raise RuntimeError("Runner received a job type it is not authorised to execute.")
        payload = job.get("payload") or {}
        scheduled_at = payload.get("scheduled_at")
        research_date = datetime.fromisoformat(scheduled_at.replace("Z", "+00:00")) if isinstance(scheduled_at, str) else now
        topic = payload.get("topic") if isinstance(payload.get("topic"), str) else topic_for_day(research_date)

        found: list[dict] = []
        failures: list[dict] = []
        counts: dict[str, int] = {}
        for name, provider_type in PROVIDERS.items():
            try:
                results = provider_type().search(topic, limit=5)
                counts[name] = len(results)
                for result in results:
                    if not result.external_id:
                        continue
                    found.append({
                        "title": result.title,
                        "url": result.url,
                        "publisher": result.publisher,
                        "published_at": result.published_at,
                        "provider": result.provider,
                        "external_id": result.external_id,
                        "origin_id": result.external_id,
                    })
            except (HTTPError, URLError, TimeoutError, ValueError, OSError) as exc:
                failures.append({"provider": name, "error": type(exc).__name__})
                counts[name] = 0

        if not found and failures:
            raise RuntimeError("All catalogue providers failed; no records were submitted.")
        storage = api_request(base_url, token, "/v1/sources/batch", {"items": found[:50]}) if found else {
            "received": 0, "inserted": 0, "duplicates": 0
        }
        report = {
            "system": "Scofox",
            "run_at": now.isoformat(),
            "job_id": job_id,
            "topic": topic,
            "provider_counts": counts,
            "candidate_records": len(found),
            "provider_failures": failures,
            "storage_result": storage,
            "evidence_class": "bibliographic_metadata_only",
            "full_text_downloaded": False,
            "model_calls": 0,
        }
        api_request(base_url, token, f"/v1/jobs/{job_id}/complete", {
            "worker_id": worker_id,
            "result": {
                "topic": topic,
                "candidate_records": len(found),
                "storage_result": storage,
                "provider_failures": failures,
            },
        })
    except Exception as exc:
        try:
            api_request(base_url, token, f"/v1/jobs/{job_id}/fail", {
                "worker_id": worker_id,
                "error": type(exc).__name__ + ": " + str(exc)[:700],
            })
        except Exception:
            # The lease expires and becomes reclaimable if the control plane is down.
            pass
        raise

    Path("scofox-research-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    try:
        report = run_cycle()
    except Exception as exc:
        print(f"Scofox research cycle failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
