"""Persistent, auditable records for PROJECT-SYSTEM experiments."""

from __future__ import annotations

import json
import math
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Mapping
from uuid import uuid4


class ExperimentStatus(str, Enum):
    """Lifecycle states for an experiment."""

    PLANNED = "planned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"


TERMINAL_STATUSES = {
    ExperimentStatus.COMPLETED,
    ExperimentStatus.FAILED,
    ExperimentStatus.REJECTED,
}
REFERENCE_ROLES = {"background", "dataset", "method", "result", "review"}
NOTE_TYPES = {"observation", "limitation", "decision", "failure", "reproduction"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _required_text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} cannot be empty")
    return value.strip()


@dataclass(frozen=True, slots=True)
class Experiment:
    """Immutable summary of a registered experiment."""

    experiment_id: str
    hypothesis: str
    baseline: str
    candidate: str
    dataset_version: str
    status: ExperimentStatus
    created_at: str


class ExperimentStore:
    """SQLite ledger for hypotheses, experiment runs, metrics and provenance.

    The store may share a database file with KnowledgeStore. It creates only
    experiment-prefixed tables and does not modify claims or source records.
    """

    def __init__(self, database: str | Path) -> None:
        self.database = str(database)
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self.initialise()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialise(self) -> None:
        with self._connect() as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS experiments (
                    experiment_id TEXT PRIMARY KEY,
                    hypothesis TEXT NOT NULL,
                    baseline TEXT NOT NULL,
                    candidate TEXT NOT NULL,
                    dataset_version TEXT NOT NULL,
                    environment_json TEXT NOT NULL DEFAULT '{}',
                    status TEXT NOT NULL CHECK (
                        status IN ('planned', 'running', 'completed', 'failed', 'rejected')
                    ),
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    finished_at TEXT,
                    summary TEXT NOT NULL DEFAULT ''
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS experiment_metrics (
                    metric_id TEXT PRIMARY KEY,
                    experiment_id TEXT NOT NULL REFERENCES experiments(experiment_id)
                        ON DELETE CASCADE,
                    name TEXT NOT NULL,
                    value REAL NOT NULL,
                    unit TEXT NOT NULL DEFAULT '',
                    split TEXT NOT NULL DEFAULT 'overall',
                    recorded_at TEXT NOT NULL,
                    UNIQUE (experiment_id, name, split)
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS experiment_notes (
                    note_id TEXT PRIMARY KEY,
                    experiment_id TEXT NOT NULL REFERENCES experiments(experiment_id)
                        ON DELETE CASCADE,
                    note_type TEXT NOT NULL CHECK (
                        note_type IN ('observation', 'limitation', 'decision', 'failure', 'reproduction')
                    ),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS experiment_references (
                    reference_id TEXT PRIMARY KEY,
                    experiment_id TEXT NOT NULL REFERENCES experiments(experiment_id)
                        ON DELETE CASCADE,
                    source_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (
                        role IN ('background', 'dataset', 'method', 'result', 'review')
                    ),
                    locator TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    UNIQUE (experiment_id, source_id, role, locator)
                )"""
            )
            db.execute(
                """CREATE INDEX IF NOT EXISTS experiment_status_created_idx
                ON experiments(status, created_at DESC)"""
            )
            db.execute(
                """CREATE INDEX IF NOT EXISTS experiment_metrics_lookup_idx
                ON experiment_metrics(experiment_id, name)"""
            )

    def create_experiment(
        self,
        hypothesis: str,
        baseline: str,
        candidate: str,
        dataset_version: str,
        environment: Mapping[str, Any] | None = None,
    ) -> Experiment:
        """Register a planned experiment without executing it."""
        hypothesis = _required_text(hypothesis, "Hypothesis")
        baseline = _required_text(baseline, "Baseline")
        candidate = _required_text(candidate, "Candidate")
        dataset_version = _required_text(dataset_version, "Dataset version")
        environment_json = json.dumps(
            dict(environment or {}),
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        experiment = Experiment(
            experiment_id=str(uuid4()),
            hypothesis=hypothesis,
            baseline=baseline,
            candidate=candidate,
            dataset_version=dataset_version,
            status=ExperimentStatus.PLANNED,
            created_at=_now(),
        )
        with self._connect() as db:
            db.execute(
                """INSERT INTO experiments (
                    experiment_id, hypothesis, baseline, candidate, dataset_version,
                    environment_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    experiment.experiment_id,
                    experiment.hypothesis,
                    experiment.baseline,
                    experiment.candidate,
                    experiment.dataset_version,
                    environment_json,
                    experiment.status.value,
                    experiment.created_at,
                ),
            )
        return experiment

    def start_experiment(self, experiment_id: str) -> None:
        """Move a planned experiment to running."""
        self._transition(
            experiment_id,
            expected=ExperimentStatus.PLANNED,
            target=ExperimentStatus.RUNNING,
            timestamp_field="started_at",
        )

    def finish_experiment(
        self,
        experiment_id: str,
        summary: str,
        status: ExperimentStatus = ExperimentStatus.COMPLETED,
    ) -> None:
        """Finish a running experiment with a terminal status and summary."""
        if status not in TERMINAL_STATUSES:
            raise ValueError("Final status must be completed, failed, or rejected")
        if not isinstance(summary, str):
            raise ValueError("Summary must be a string")
        with self._connect() as db:
            row = db.execute(
                "SELECT status FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Unknown experiment: {experiment_id}")
            if row["status"] != ExperimentStatus.RUNNING.value:
                raise ValueError("Only a running experiment can be finished")
            db.execute(
                """UPDATE experiments
                SET status = ?, finished_at = ?, summary = ?
                WHERE experiment_id = ?""",
                (status.value, _now(), summary.strip(), experiment_id),
            )

    def _transition(
        self,
        experiment_id: str,
        expected: ExperimentStatus,
        target: ExperimentStatus,
        timestamp_field: str,
    ) -> None:
        if timestamp_field not in {"started_at"}:
            raise ValueError("Unsupported lifecycle timestamp")
        with self._connect() as db:
            row = db.execute(
                "SELECT status FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Unknown experiment: {experiment_id}")
            if row["status"] != expected.value:
                raise ValueError(
                    f"Cannot move experiment from {row['status']} to {target.value}"
                )
            db.execute(
                f"UPDATE experiments SET status = ?, {timestamp_field} = ? "
                "WHERE experiment_id = ?",
                (target.value, _now(), experiment_id),
            )

    def record_metric(
        self,
        experiment_id: str,
        name: str,
        value: float,
        unit: str = "",
        split: str = "overall",
    ) -> str:
        """Record one finite metric value for a named evaluation split."""
        name = _required_text(name, "Metric name")
        split = _required_text(split, "Metric split")
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError("Metric value must be a finite number")
        if not isinstance(unit, str):
            raise ValueError("Metric unit must be a string")
        metric_id = str(uuid4())
        with self._connect() as db:
            row = db.execute(
                "SELECT status FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Unknown experiment: {experiment_id}")
            if row["status"] != ExperimentStatus.RUNNING.value:
                raise ValueError("Metrics can only be recorded for running experiments")
            db.execute(
                """INSERT INTO experiment_metrics (
                    metric_id, experiment_id, name, value, unit, split, recorded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (metric_id, experiment_id, name, float(value), unit.strip(), split, _now()),
            )
        return metric_id

    def add_note(self, experiment_id: str, note_type: str, content: str) -> str:
        """Add a typed observation, limitation, decision or reproduction note."""
        if note_type not in NOTE_TYPES:
            raise ValueError(f"Note type must be one of: {', '.join(sorted(NOTE_TYPES))}")
        content = _required_text(content, "Note content")
        note_id = str(uuid4())
        with self._connect() as db:
            exists = db.execute(
                "SELECT 1 FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if exists is None:
                raise KeyError(f"Unknown experiment: {experiment_id}")
            db.execute(
                """INSERT INTO experiment_notes (
                    note_id, experiment_id, note_type, content, created_at
                ) VALUES (?, ?, ?, ?, ?)""",
                (note_id, experiment_id, note_type, content, _now()),
            )
        return note_id

    def add_reference(
        self,
        experiment_id: str,
        source_id: str,
        role: str,
        locator: str = "",
    ) -> str:
        """Link an experiment to an existing source ID and optional locator."""
        source_id = _required_text(source_id, "Source ID")
        if role not in REFERENCE_ROLES:
            raise ValueError(f"Reference role must be one of: {', '.join(sorted(REFERENCE_ROLES))}")
        if not isinstance(locator, str):
            raise ValueError("Source locator must be a string")
        reference_id = str(uuid4())
        with self._connect() as db:
            exists = db.execute(
                "SELECT 1 FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if exists is None:
                raise KeyError(f"Unknown experiment: {experiment_id}")
            db.execute(
                """INSERT INTO experiment_references (
                    reference_id, experiment_id, source_id, role, locator, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)""",
                (reference_id, experiment_id, source_id, role, locator.strip(), _now()),
            )
        return reference_id

    def get_experiment(self, experiment_id: str) -> dict[str, Any]:
        """Return an experiment and its metrics, notes and source references."""
        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Unknown experiment: {experiment_id}")
            metrics = db.execute(
                """SELECT name, value, unit, split, recorded_at
                FROM experiment_metrics WHERE experiment_id = ?
                ORDER BY name, split""",
                (experiment_id,),
            ).fetchall()
            notes = db.execute(
                """SELECT note_type, content, created_at
                FROM experiment_notes WHERE experiment_id = ?
                ORDER BY created_at, note_id""",
                (experiment_id,),
            ).fetchall()
            references = db.execute(
                """SELECT source_id, role, locator, created_at
                FROM experiment_references WHERE experiment_id = ?
                ORDER BY role, source_id""",
                (experiment_id,),
            ).fetchall()
        result = dict(row)
        result["environment"] = json.loads(result.pop("environment_json"))
        result["metrics"] = [dict(item) for item in metrics]
        result["notes"] = [dict(item) for item in notes]
        result["references"] = [dict(item) for item in references]
        return result

    def list_experiments(
        self,
        status: ExperimentStatus | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """List recent experiments, optionally filtered by lifecycle status."""
        if not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000")
        if status is not None and not isinstance(status, ExperimentStatus):
            raise ValueError("Status must be an ExperimentStatus value")
        with self._connect() as db:
            if status is None:
                rows = db.execute(
                    """SELECT experiment_id, hypothesis, baseline, candidate,
                    dataset_version, status, created_at, started_at, finished_at
                    FROM experiments ORDER BY created_at DESC, experiment_id LIMIT ?""",
                    (limit,),
                ).fetchall()
            else:
                rows = db.execute(
                    """SELECT experiment_id, hypothesis, baseline, candidate,
                    dataset_version, status, created_at, started_at, finished_at
                    FROM experiments WHERE status = ?
                    ORDER BY created_at DESC, experiment_id LIMIT ?""",
                    (status.value, limit),
                ).fetchall()
        return [dict(row) for row in rows]
