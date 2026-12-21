# Durable SQLite job queue

```python
from project_system.job_queue import SQLiteJobQueue

queue = SQLiteJobQueue(".project-system/jobs.db")
job = queue.enqueue(
    "research.metadata",
    {"query": "continual learning agents", "limit": 10},
    idempotency_key="research:continual-learning:2026-12-21",
)
claimed = queue.claim("github-actions-runner", lease_seconds=600)
if claimed is not None:
    # Dispatch only allowlisted job types in the runner.
    queue.complete(claimed.job_id, "github-actions-runner", {"result_count": 10})
```

## Guarantees

- A unique idempotency key prevents duplicate enqueue operations.
- Claims are protected by SQLite write transactions and use expiring worker leases.
- Only the current lease owner may heartbeat, complete, or fail a job.
- Failed jobs return to the queue until the configured attempt ceiling, then enter the dead-letter state.
- An expired final-attempt lease is dead-lettered on the next claim attempt.
- A persistent pause flag prevents new claims without deleting queued work. Use it when a provider quota is exhausted or during a migration.
- The queue is independent of the research domain and can be used as the local adapter for future provider contract tests.

## Status lifecycle

`queued → running → completed`

A running job can return to `queued` after a retryable failure, become `dead_letter` after its retry ceiling, or become `cancelled` by an operator. An expired lease can be reclaimed by another worker while attempts remain.

## Important boundaries

- The SQLite adapter is for local development and tests; it is not a cloud deployment.
- The queue does not execute payloads. A future runner must map allowlisted job types to fixed handlers and must never interpret payload strings as shell commands or executable code.
- A lease reduces concurrent duplicate work but cannot guarantee exactly-once external side effects. Handlers must be idempotent and persist results before acknowledging completion.
- The pause switch is an operational safety control, not a provider quota detector. Provider adapters must update it from authoritative quota responses.
- The queue stores operational metadata and JSON payloads. Do not place secrets, access tokens, raw book text, or unnecessary personal data in job payloads.
- Keep database files and backups private; do not commit live operational databases to the repository.

## Contract-test expectations for future adapters

A D1 or other provider adapter must pass equivalent tests for enqueue idempotency, exclusive claim, lease expiry/reclaim, owner-only heartbeat and completion, retry ceiling, cancellation, persistent pause, and survival across process restarts. Provider migration must pause claims, export and verify records, import to the destination, run these tests, and only then switch configuration.
