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


def test_cycle_stores_only_metadata_and_writes_report(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SCOFOX_CONTROL_URL", "https://scofox.example.workers.dev")
    monkeypatch.setenv("SCOFOX_API_TOKEN", "test-token")
    monkeypatch.setattr(
        runner,
        "PROVIDERS",
        {
            "crossref": lambda: FakeProvider("crossref"),
            "openalex": lambda: FakeProvider("openalex"),
            "arxiv": lambda: FakeProvider("arxiv"),
        },
    )
    posted = {}

    def fake_post(base_url, token, items):
        posted.update(base_url=base_url, token=token, items=items)
        return {"received": len(items), "inserted": len(items), "duplicates": 0}

    monkeypatch.setattr(runner, "post_sources", fake_post)
    result = runner.run_cycle(datetime(2026, 12, 21, tzinfo=timezone.utc))

    assert result["candidate_records"] == 3
    assert result["full_text_downloaded"] is False
    assert result["model_calls"] == 0
    assert posted["base_url"] == "https://scofox.example.workers.dev"
    assert posted["token"] == "test-token"
    assert len(posted["items"]) == 3
    assert all("title" in item and "external_id" in item for item in posted["items"])
    report = json.loads((tmp_path / "scofox-research-report.json").read_text())
    assert report["system"] == "Scofox"


def test_cycle_refuses_missing_credentials(monkeypatch):
    monkeypatch.delenv("SCOFOX_CONTROL_URL", raising=False)
    monkeypatch.delenv("SCOFOX_API_TOKEN", raising=False)
    try:
        runner.run_cycle(datetime(2026, 12, 21, tzinfo=timezone.utc))
    except RuntimeError as exc:
        assert "SCOFOX_CONTROL_URL" in str(exc)
    else:
        raise AssertionError("Expected missing credentials to stop the run")
