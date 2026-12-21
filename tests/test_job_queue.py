import pytest

from project_system.job_queue import SQLiteJobQueue


def test_enqueue_is_idempotent(tmp_path):
    queue = SQLiteJobQueue(tmp_path / "jobs.db")
    first = queue.enqueue("research.metadata", {"query": "agents"}, "daily:agents")
    second = queue.enqueue("research.metadata", {"query": "different"}, "daily:agents")
    assert first.job_id == second.job_id
    assert second.payload == {"query": "agents"}
    assert second.status == "queued"


def test_claim_complete_and_persist_across_instances(tmp_path):
    path = tmp_path / "jobs.db"
    queue = SQLiteJobQueue(path)
    job = queue.enqueue("research.metadata", {"limit": 5}, "run-1")
    claimed = queue.claim("runner-a", lease_seconds=60)
    assert claimed is not None
    assert claimed.job_id == job.job_id
    assert claimed.status == "running"
    assert claimed.attempt_count == 1
    assert queue.heartbeat(job.job_id, "runner-a", lease_seconds=60)

    completed = queue.complete(job.job_id, "runner-a", {"sources": 5})
    assert completed.status == "completed"
    assert completed.result == {"sources": 5}
    assert SQLiteJobQueue(path).get(job.job_id).result == {"sources": 5}
    assert queue.claim("runner-b") is None


def test_wrong_worker_cannot_complete_or_extend_lease(tmp_path):
    queue = SQLiteJobQueue(tmp_path / "jobs.db")
    job = queue.enqueue("task", {}, "wrong-worker")
    queue.claim("runner-a", lease_seconds=60)
    assert not queue.heartbeat(job.job_id, "runner-b")
    with pytest.raises(ValueError, match="not held"):
        queue.complete(job.job_id, "runner-b")


def test_failure_retries_then_dead_letters(tmp_path):
    queue = SQLiteJobQueue(tmp_path / "jobs.db")
    job = queue.enqueue("task", {}, "retry-me", max_attempts=2)

    first = queue.claim("runner-a")
    assert first is not None
    retry = queue.fail(job.job_id, "runner-a", "temporary outage")
    assert retry.status == "queued"
    assert retry.last_error == "temporary outage"

    second = queue.claim("runner-b")
    assert second is not None
    dead = queue.fail(job.job_id, "runner-b", "still failing")
    assert dead.status == "dead_letter"
    assert queue.claim("runner-c") is None


def test_expired_lease_can_be_reclaimed(tmp_path):
    queue = SQLiteJobQueue(tmp_path / "jobs.db")
    job = queue.enqueue("task", {}, "lease-expiry")
    first = queue.claim("runner-a", lease_seconds=1)
    assert first is not None
    with queue._connect() as db:
        db.execute(
            "UPDATE system_jobs SET lease_until = '2000-01-01T00:00:00+00:00' WHERE job_id = ?",
            (job.job_id,),
        )
    second = queue.claim("runner-b", lease_seconds=60)
    assert second is not None
    assert second.job_id == job.job_id
    assert second.attempt_count == 2
    with pytest.raises(ValueError, match="lease has expired"):
        queue.complete(job.job_id, "runner-a")


def test_final_expired_lease_becomes_dead_letter(tmp_path):
    queue = SQLiteJobQueue(tmp_path / "jobs.db")
    job = queue.enqueue("task", {}, "last-attempt", max_attempts=1)
    assert queue.claim("runner-a", lease_seconds=1) is not None
    with queue._connect() as db:
        db.execute(
            "UPDATE system_jobs SET lease_until = '2000-01-01T00:00:00+00:00' WHERE job_id = ?",
            (job.job_id,),
        )
    assert queue.claim("runner-b") is None
    assert queue.get(job.job_id).status == "dead_letter"


def test_persisted_pause_prevents_claims_without_losing_jobs(tmp_path):
    path = tmp_path / "jobs.db"
    queue = SQLiteJobQueue(path)
    job = queue.enqueue("research", {}, "pause-safe")
    queue.set_paused(True, "provider quota exhausted")
    assert queue.claim("runner-a") is None
    assert SQLiteJobQueue(path).pause_state()["reason"] == "provider quota exhausted"
    assert queue.get(job.job_id).status == "queued"
    queue.set_paused(False)
    assert queue.claim("runner-a") is not None


def test_cancel_invalidates_running_lease(tmp_path):
    queue = SQLiteJobQueue(tmp_path / "jobs.db")
    job = queue.enqueue("task", {}, "cancel-me")
    queue.claim("runner-a")
    cancelled = queue.cancel(job.job_id)
    assert cancelled.status == "cancelled"
    assert not queue.heartbeat(job.job_id, "runner-a")


def test_invalid_payload_and_limits_are_rejected(tmp_path):
    queue = SQLiteJobQueue(tmp_path / "jobs.db")
    with pytest.raises(ValueError):
        queue.enqueue("task", {"bad": float("nan")}, "nan")
    with pytest.raises(ValueError):
        queue.enqueue("task", {}, "bad-attempts", max_attempts=0)
    with pytest.raises(ValueError):
        queue.list_jobs(limit=0)
