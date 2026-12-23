from datetime import datetime, timezone

from project_system.world_snapshot import WorldSnapshot
from scripts import scofox_world_tick_runner as runner


WORLD_ID = "123e4567-e89b-42d3-a456-426614174000"


def snapshot():
    return WorldSnapshot(
        world_id=WORLD_ID,
        world_seed=7,
        tick=-1,
        hour=7,
        location="Quiet Valley",
        player_action_tags=("player_called",),
    )


class FakeJournal:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.commits = []

    def load_state(self, world_id):
        return dict(self.kwargs["claimed_snapshot"])

    def commit(self, world_id, tick, request, report, state):
        self.commits.append((world_id, tick, request, report, state))
        return {
            "committed": True,
            "replayed": False,
            "event_hash": "event-hash",
            "next_tick_at": "2026-12-23T09:00:00Z",
        }


def set_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("SCOFOX_CONTROL_URL", "https://scofox.example.workers.dev")
    monkeypatch.setenv("SCOFOX_API_TOKEN", "test-secret")
    monkeypatch.setenv("GITHUB_RUN_ID", "12345")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    monkeypatch.chdir(tmp_path)


def test_runner_is_idle_when_no_world_is_due(monkeypatch, tmp_path):
    set_environment(monkeypatch, tmp_path)
    monkeypatch.setattr(runner, "api_request", lambda *_args, **_kwargs: {"world": None})

    report = runner.run_cycle(datetime(2026, 12, 23, tzinfo=timezone.utc))

    assert report["status"] == "idle"
    assert report["worlds_claimed"] == 0
    assert report["model_calls"] == 0
    assert (tmp_path / "scofox-world-tick-report.json").exists()


def test_runner_claims_and_commits_one_world(monkeypatch, tmp_path):
    set_environment(monkeypatch, tmp_path)
    current = snapshot()
    claim_count = 0
    journal = FakeJournal()

    def fake_api(_base, _token, path, _payload):
        nonlocal claim_count
        if path == "/v1/world-ticks/claim":
            claim_count += 1
            if claim_count == 1:
                return {
                    "world": {
                        "world_id": WORLD_ID,
                        "snapshot": current.to_dict(),
                        "last_tick": -1,
                        "tick_interval_seconds": 3600,
                    }
                }
            return {"world": None}
        raise AssertionError(f"Unexpected API path: {path}")

    monkeypatch.setattr(runner, "api_request", fake_api)
    monkeypatch.setattr(runner, "RemoteWorldTickJournal", lambda **_kwargs: journal)

    report = runner.run_cycle(datetime(2026, 12, 23, tzinfo=timezone.utc))

    assert report["status"] == "completed"
    assert report["worlds_claimed"] == 1
    assert report["worlds_completed"] == 1
    assert report["completed"][0]["tick"] == 0
    assert report["completed"][0]["event_hash"] == "event-hash"
    assert journal.commits[0][4]["player_action_tags"] == []
    assert journal.commits[0][4]["tick"] == 0


def test_runner_releases_invalid_claim_and_records_failure(monkeypatch, tmp_path):
    set_environment(monkeypatch, tmp_path)
    claim_count = 0
    failed = []

    def fake_api(_base, _token, path, payload):
        nonlocal claim_count
        if path == "/v1/world-ticks/claim":
            claim_count += 1
            if claim_count == 1:
                return {
                    "world": {
                        "world_id": WORLD_ID,
                        "snapshot": {"schema_version": 99},
                        "last_tick": -1,
                    }
                }
            return {"world": None}
        if path == f"/v1/world-ticks/{WORLD_ID}/fail":
            failed.append(payload)
            return {"status": "active"}
        raise AssertionError(f"Unexpected API path: {path}")

    monkeypatch.setattr(runner, "api_request", fake_api)

    report = runner.run_cycle(datetime(2026, 12, 23, tzinfo=timezone.utc))

    assert report["status"] == "partial"
    assert report["worlds_failed"] == 1
    assert failed and failed[0]["worker_id"] == "github-actions:12345:1"


def test_runner_includes_claimed_action_tags_and_ids_in_tick(monkeypatch, tmp_path):
    set_environment(monkeypatch, tmp_path)
    current = snapshot()
    claim_count = 0
    journal = FakeJournal()

    def fake_api(_base, _token, path, _payload):
        nonlocal claim_count
        if path == "/v1/world-ticks/claim":
            claim_count += 1
            if claim_count == 1:
                return {
                    "world": {
                        "world_id": WORLD_ID,
                        "snapshot": current.to_dict(),
                        "last_tick": -1,
                        "tick_interval_seconds": 3600,
                        "actions": [
                            {"action_id": "123e4567-e89b-42d3-a456-426614174001",
                             "sequence": 1, "tags": ["player:observed_tracks", "location:old_road"]},
                            {"action_id": "123e4567-e89b-42d3-a456-426614174002",
                             "sequence": 2, "tags": ["player:asked_guard"]},
                        ],
                    }
                }
            return {"world": None}
        raise AssertionError(f"Unexpected API path: {path}")

    monkeypatch.setattr(runner, "api_request", fake_api)
    monkeypatch.setattr(runner, "RemoteWorldTickJournal", lambda **_kwargs: journal)

    report = runner.run_cycle(datetime(2026, 12, 23, tzinfo=timezone.utc))

    request = journal.commits[0][2]
    assert report["worlds_completed"] == 1
    assert request["action_ids"] == [
        "123e4567-e89b-42d3-a456-426614174001",
        "123e4567-e89b-42d3-a456-426614174002",
    ]
    assert request["player_action_tags"] == [
        "player_called", "player:observed_tracks", "location:old_road", "player:asked_guard"
    ]
    assert journal.commits[0][4]["player_action_tags"] == []

