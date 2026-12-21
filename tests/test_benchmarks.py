import pytest

from project_system.benchmarks import (
    BenchmarkCase,
    BenchmarkSuite,
    record_benchmark_metrics,
    run_benchmark,
)
from project_system.experiments import ExperimentStore


def _suite():
    return BenchmarkSuite(
        name="memory-transfer",
        version="v1",
        cases=(
            BenchmarkCase("remember-1", "recall", "What is the code?", "blue"),
            BenchmarkCase("transfer-1", "transfer", "Apply the rule.", "two"),
        ),
    )


def test_candidate_is_compared_with_baseline_on_same_cases():
    report = run_benchmark(
        _suite(),
        baseline=lambda prompt: "unknown",
        candidate=lambda prompt: "blue" if "code" in prompt else "two",
    )

    assert report.case_count == 2
    assert report.baseline_accuracy == 0.0
    assert report.candidate_accuracy == 1.0
    assert report.accuracy_delta == 1.0
    assert report.candidate_mean_latency_ms >= 0.0


def test_runner_records_callable_errors_as_failed_cases():
    def broken(_prompt):
        raise RuntimeError("simulated failure")

    report = run_benchmark(
        _suite(),
        baseline=lambda _prompt: "unknown",
        candidate=broken,
    )

    assert report.candidate_accuracy == 0.0
    assert all(result.error == "RuntimeError: simulated failure" for result in report.candidate_results)


def test_benchmark_suite_rejects_duplicate_case_ids():
    case = BenchmarkCase("same", "recall", "Question?", "answer")
    with pytest.raises(ValueError, match="unique"):
        BenchmarkSuite("duplicate-test", "v1", (case, case))


def test_benchmark_metrics_can_be_recorded_in_running_experiment(tmp_path):
    store = ExperimentStore(tmp_path / "experiments.db")
    experiment = store.create_experiment(
        "Candidate memory improves recall.",
        "No memory",
        "Persistent memory",
        "memory-suite-v1",
    )
    store.start_experiment(experiment.experiment_id)
    report = run_benchmark(
        _suite(),
        baseline=lambda _prompt: "unknown",
        candidate=lambda prompt: "blue" if "code" in prompt else "two",
    )

    record_benchmark_metrics(store, experiment.experiment_id, report)
    result = store.get_experiment(experiment.experiment_id)

    assert len(result["metrics"]) == 5
    assert any(
        metric["name"] == "accuracy_delta" and metric["value"] == pytest.approx(1.0)
        for metric in result["metrics"]
    )
