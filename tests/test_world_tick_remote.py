import json
from io import BytesIO
from urllib.error import HTTPError

import pytest

from project_system.world_tick_remote import RemoteWorldTickError, RemoteWorldTickJournal


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode()

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, _limit=-1):
        return self.payload


def test_remote_journal_commits_through_authenticated_worker_api(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["authorization"] = request.get_header("Authorization")
        captured["timeout"] = timeout
        captured["payload"] = json.loads(request.data)
        return FakeResponse({"committed": True, "replayed": False, "event_hash": "abc"})

    monkeypatch.setattr("project_system.world_tick_remote.urlopen", fake_urlopen)
    journal = RemoteWorldTickJournal(
        "https://scofox.example.workers.dev/",
        "secret-token",
        "worker-1",
        "123e4567-e89b-42d3-a456-426614174000",
        {"world_id": "123e4567-e89b-42d3-a456-426614174000", "tick": -1},
    )

    result = journal.commit(
        "123e4567-e89b-42d3-a456-426614174000",
        0,
        {"tick": 0},
        {"tick": 0},
        {"world_id": "123e4567-e89b-42d3-a456-426614174000", "tick": 0},
    )

    assert result["event_hash"] == "abc"
    assert captured["url"].endswith(
        "/v1/world-ticks/123e4567-e89b-42d3-a456-426614174000/complete"
    )
    assert captured["authorization"] == "Bearer secret-token"
    assert captured["payload"]["worker_id"] == "worker-1"
    assert "secret-token" not in json.dumps(captured["payload"])


def test_remote_journal_rejects_wrong_world_and_inconsistent_tick():
    world_id = "123e4567-e89b-42d3-a456-426614174000"
    journal = RemoteWorldTickJournal(
        "https://scofox.example.workers.dev",
        "token",
        "worker",
        world_id,
        {"world_id": world_id, "tick": -1},
    )

    with pytest.raises(RemoteWorldTickError, match="different world"):
        journal.load_state("other-world")
    with pytest.raises(RemoteWorldTickError, match="ticks must agree"):
        journal.commit(world_id, 0, {"tick": 1}, {"tick": 0}, {"world_id": world_id, "tick": 0})


def test_remote_journal_requires_https():
    with pytest.raises(ValueError, match="HTTPS"):
        RemoteWorldTickJournal(
            "http://scofox.example.workers.dev",
            "token",
            "worker",
            "world",
            {"tick": -1},
        )


def test_remote_journal_reports_worker_api_http_errors(monkeypatch):
    def fake_urlopen(_request, timeout):
        raise HTTPError("https://example.test", 409, "Conflict", {}, BytesIO(b'{"error":"lease conflict"}'))

    monkeypatch.setattr("project_system.world_tick_remote.urlopen", fake_urlopen)
    journal = RemoteWorldTickJournal(
        "https://scofox.example.workers.dev",
        "token",
        "worker",
        "world",
        {"tick": -1},
    )
    with pytest.raises(RemoteWorldTickError) as error:
        journal.commit("world", 0, {"tick": 0}, {"tick": 0}, {"world_id": "world", "tick": 0})
    assert error.value.status_code == 409
