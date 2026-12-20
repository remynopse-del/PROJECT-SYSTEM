import math
import sqlite3

import pytest

from project_system.experiments import ExperimentStatus, ExperimentStore
from project_system.models import Claim, Classification
from project_system.store import KnowledgeStore


def _planned_experiment(store: ExperimentStore):
    return store.create_experiment(
        hypothesis="A typed episodic memory improves transfer to a new task.",
        baseline="No persistent memory",
        candidate="Episodic plus semantic retrieval",
        dataset_version="transfer-suite-v1",
        environment={"model": "test-model", "seed": 17},
    )


def test_experiment_lifecycle_records_metrics_and_provenance(tmp_path):
    store = ExperimentStore(tmp_path / "knowledge.db")
    experiment = _planned_experiment(store)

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
    store.add_reference(
        experiment.experiment_id,
        "source-cl-bench",
        "method",
        "benchmark design section",
    )
    store.finish_experiment(
        experiment.experiment_id,
        "Candidate improved held-out transfer in this run.",
    )

    result = store.get_experiment(experiment.experiment_id)
    assert result["status"] == ExperimentStatus.COMPLETED.value
    assert result["environment"] == {"model": "test-model", "seed": 17}
    assert result["metrics"][0]["name"] == "transfer_gain"
    assert result["metrics"][0]["value"] == pytest.approx(0.12)
    assert result["notes"][0]["note_type"] == "limitation"
    assert result["references"][0]["source_id"] == "source-cl-bench"


def test_experiment_state_transitions_are_enforced(tmp_path):
    store = ExperimentStore(tmp_path / "experiments.db")
    experiment = _planned_experiment(store)

    with pytest.raises(ValueError, match="running"):
        store.finish_experiment(experiment.experiment_id, "Not started.")

    store.start_experiment(experiment.experiment_id)
    store.finish_experiment(
        experiment.experiment_id,
        "Run failed due to an environment error.",
        status=ExperimentStatus.FAILED,
    )

    with pytest.raises(ValueError, match="running"):
        store.start_experiment(experiment.experiment_id)


def test_metrics_must_be_finite_and_unique_per_split(tmp_path):
    store = ExperimentStore(tmp_path / "experiments.db")
    experiment = _planned_experiment(store)
    store.start_experiment(experiment.experiment_id)

    for value in (math.inf, -math.inf, math.nan):
        with pytest.raises(ValueError, match="finite"):
            store.record_metric(experiment.experiment_id, "accuracy", value)

    store.record_metric(experiment.experiment_id, "accuracy", 0.8, split="validation")
    with pytest.raises(sqlite3.IntegrityError):
        store.record_metric(experiment.experiment_id, "accuracy", 0.9, split="validation")


def test_unknown_experiment_and_invalid_references_are_rejected(tmp_path):
    store = ExperimentStore(tmp_path / "experiments.db")

    with pytest.raises(KeyError, match="Unknown experiment"):
        store.get_experiment("missing")

    experiment = _planned_experiment(store)
    with pytest.raises(ValueError, match="Reference role"):
        store.add_reference(experiment.experiment_id, "source-1", "untrusted-role")

    with pytest.raises(ValueError, match="Note type"):
        store.add_note(experiment.experiment_id, "freeform", "Unclassified note")


def test_experiment_store_can_share_knowledge_database(tmp_path):
    database = tmp_path / "shared.db"
    knowledge = KnowledgeStore(database)
    claim = Claim("A source-backed claim remains available.", Classification.DOCUMENTED)
    knowledge.add_claim(claim)

    experiments = ExperimentStore(database)
    experiment = _planned_experiment(experiments)

    assert knowledge.list_claims()[0]["claim_id"] == claim.claim_id
    assert experiments.get_experiment(experiment.experiment_id)["status"] == "planned"


def test_environment_must_be_valid_json_without_non_finite_numbers(tmp_path):
    store = ExperimentStore(tmp_path / "experiments.db")

    with pytest.raises(ValueError):
        store.create_experiment(
            "Hypothesis",
            "Baseline",
            "Candidate",
            "dataset-v1",
            environment={"invalid": math.nan},
        )
