# Experiment Ledger Implementation

**Status:** Initial SQLite implementation in review  
**Module:** `project_system.experiments`  
**Tests:** `tests/test_experiments.py`

## Purpose

The experiment ledger stores hypotheses, baselines, candidate designs, dataset versions, environment metadata, metrics, notes and source references. It does not run experiments or claim that a candidate has improved the System.

## Lifecycle

`planned → running → completed | failed | rejected`

- A new experiment is created in the planned state.
- It must be explicitly started before metrics can be recorded.
- A running experiment can be completed, failed or rejected.
- Terminal experiments cannot be restarted.
- Metrics are unique by experiment, metric name and evaluation split.
- Metric values must be finite numbers.
- Notes are typed as observation, limitation, decision, failure or reproduction.
- References preserve a source identifier and locator. When sharing a database with KnowledgeStore, the identifier can point to a source record; referential integrity is not enforced by the experiment ledger.

## Minimal usage

```python
from pathlib import Path

from project_system.experiments import ExperimentStore

store = ExperimentStore(Path("data/knowledge.db"))
experiment = store.create_experiment(
    hypothesis="Episodic memory improves transfer.",
    baseline="No persistent memory",
    candidate="Episodic plus semantic retrieval",
    dataset_version="transfer-suite-v1",
    environment={"model": "candidate-model", "seed": 17},
)

store.start_experiment(experiment.experiment_id)
store.record_metric(
    experiment.experiment_id,
    "transfer_gain",
    0.12,
    unit="absolute_accuracy",
    split="held_out",
)
store.add_note(
    experiment.experiment_id,
    "limitation",
    "Only one task family was evaluated.",
)
store.finish_experiment(
    experiment.experiment_id,
    "Candidate improved held-out transfer in this run.",
)
```

## Storage and provenance

The module creates four tables prefixed with `experiment_` and can share a database file with `KnowledgeStore`. It does not alter claim or source tables.

The environment field is JSON metadata. Do not store API keys, credentials, private user data or raw datasets in it. Use source IDs and dataset version identifiers to point to separately governed records.

## Current limitations

- No experiment execution scheduler.
- No CLI commands yet.
- No statistical significance or confidence-interval calculator.
- No automatic baseline/candidate comparison.
- No dataset ingestion.
- No automatic policy adoption.

The next milestone is a deterministic benchmark runner that reads registered experiment definitions, executes a small fixed suite, records results and produces a comparison report. Human review remains required before any candidate policy is adopted.

## Deterministic benchmark runner

Module: `project_system.benchmarks`

- `BenchmarkCase` stores a stable case ID, category, prompt and expected answer.
- `BenchmarkSuite` groups a versioned, non-empty set of unique cases.
- `run_benchmark` runs a baseline and candidate callable against the same cases and reports accuracy and mean latency.
- A custom evaluator can replace exact-match comparison.
- Callable exceptions are captured as failed cases.
- `record_benchmark_metrics` writes aggregate metrics to a running experiment.

The runner is synchronous and in-process; only trusted callables should be supplied. Baseline and candidate implementations should use isolated state and equivalent resources. The runner does not enforce timeouts, sandbox code, calculate statistical significance or persist raw answer text. Use a separate experiment ID for each independent replicate because metric names are unique within an experiment and split.
