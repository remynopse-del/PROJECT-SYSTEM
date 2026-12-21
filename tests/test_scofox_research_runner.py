from datetime import datetime, timezone
import json

from project_system.providers import SearchResult
from scripts import scofox_research_runner as runner


class FakeProvider:
    def __init__(self, provider_name):
        self.provider_name = provider_name

    def search(self, query, limit=10):
        assert query
        assert limit == 5
        return [
            SearchResult(
                title=f"{self.provider_name} result",
                url=f"https://example.org/{self.provider_name}/1",
                publisher=self.provider_name,
                published_at="2026-01-01",
                provider=self.provider_name,
                external_id=f"{self.provider_name}:1",
            )
        ]


def test_topic_rotation_is_deterministic():
    moment = datetime(2026, 12, 21, tzinfo=timezone.utc)
    assert runner.topic_for_day(moment) == runner.topic_for_day(moment)
    assert runner.topic_for_day(moment) in runner.TOPICS


def test_cycle_claims_research_job_and_persists_metadata(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SCOFOX_CONTROL_URL", "https://scofox.example.workers.dev")
    monkeypatch.setenv("SCOFOX_API_TOKEN", "test-token")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "repository_dispatch")
    monkeypatch.setenv("GITHUB_RUN_ID", "12345")
    monkeypatch.setattr(
        runner,
        "PROVIDERS",
        {
            "crossref": lambda: FakeProvider("crossref"),
            "openalex": lambda: FakeProvider("openalex"),
            "arxiv": lambda: FakeProvider("arxiv"),
        },
    )
    calls = []

    def fake_api(base_url, token, path, payload):
        calls.append((path, payload))
        if path == "/v1/jobs/claim":
            return {"job": {
                "job_id": "job-1",
                "job_type": "research.metadata",
                "payload": {"scheduled_at": "2026-12-21T08:00:00+00:00"},
            }}
        if path == "/v1/sources/batch":
            return {"received": len(payload["items"]), "inserted": len(payload["items"]), "duplicates": 0}
        if path == "/v1/jobs/job-1/complete":
            return {"job": {"status": "completed"}}
        raise AssertionError(path)

    monkeypatch.setattr(runner, "api_request", fake_api)
    result = runner.run_cycle(datetime(2026, 12, 21, tzinfo=timezone.utc))

    assert result["candidate_records"] == 3
    assert result["full_text_downloaded"] is False
    assert result["model_calls"] == 0
    assert calls[0][0] == "/v1/jobs/claim"
    assert calls[1][0] == "/v1/sources/batch"
    assert calls[2][0] == "/v1/jobs/job-1/complete"
    assert len(calls[1][1]["items"]) == 3
    report = json.loads((tmp_path / "scofox-research-report.json").read_text())
    assert report["system"] == "Scofox"


def test_manual_run_enqueues_before_claiming(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SCOFOX_CONTROL_URL", "https://scofox.example.workers.dev")
    monkeypatch.setenv("SCOFOX_API_TOKEN", "test-token")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "workflow_dispatch")
    monkeypatch.setenv("GITHUB_RUN_ID", "manual-99")
    calls = []

    def fake_api(base_url, token, path, payload):
        calls.append((path, payload))
        if path == "/v1/jobs/claim":
            return {"job": None, "paused": False}
        return {"job": {"job_id": "new-job"}}

    monkeypatch.setattr(runner, "api_request", fake_api)
    result = runner.run_cycle(datetime(2026, 12, 21, tzinfo=timezone.utc))
    assert calls[0][0] == "/v1/jobs"
    assert calls[0][1]["idempotency_key"] == "manual-research:manual-99"
    assert calls[1][0] == "/v1/jobs/claim"
    assert result["status"] == "idle"


def test_cycle_refuses_missing_credentials(monkeypatch):
    monkeypatch.delenv("SCOFOX_CONTROL_URL", raising=False)
    monkeypatch.delenv("SCOFOX_API_TOKEN", raising=False)
    try:
        runner.run_cycle(datetime(2026, 12, 21, tzinfo=timezone.utc))
    except RuntimeError as exc:
        assert "SCOFOX_CONTROL_URL" in str(exc)
    else:
        raise AssertionError("Expected missing credentials to stop the run")
