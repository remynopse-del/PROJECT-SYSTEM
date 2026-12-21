"""Deterministic baseline-versus-candidate benchmark runner."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Callable, Iterable

from .experiments import ExperimentStore


AnswerFunction = Callable[[str], str]
Evaluator = Callable[[str, str], bool]


def exact_match(actual: str, expected: str) -> bool:
    """Compare answers after trimming surrounding whitespace."""
    return actual.strip() == expected.strip()


@dataclass(frozen=True, slots=True)
class BenchmarkCase:
    case_id: str
    category: str
    prompt: str
    expected: str

    def __post_init__(self) -> None:
        for field_name in ("case_id", "category", "prompt", "expected"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} cannot be empty")


@dataclass(frozen=True, slots=True)
class BenchmarkSuite:
    name: str
    version: str
    cases: tuple[BenchmarkCase, ...]

    def __post_init__(self) -> None:
        if not self.name.strip() or not self.version.strip():
            raise ValueError("Suite name and version cannot be empty")
        cases = tuple(self.cases)
        if not cases:
            raise ValueError("Benchmark suite must contain at least one case")
        case_ids = [case.case_id for case in cases]
        if len(case_ids) != len(set(case_ids)):
            raise ValueError("Benchmark case IDs must be unique")
        object.__setattr__(self, "cases", cases)


@dataclass(frozen=True, slots=True)
class CaseResult:
    case_id: str
    category: str
    passed: bool
    latency_ms: float
    actual: str | None = None
    error: str | None = None


@dataclass(frozen=True, slots=True)
class BenchmarkReport:
    suite_name: str
    suite_version: str
    case_count: int
    baseline_results: tuple[CaseResult, ...]
    candidate_results: tuple[CaseResult, ...]

    @property
    def baseline_accuracy(self) -> float:
        return _accuracy(self.baseline_results)

    @property
    def candidate_accuracy(self) -> float:
        return _accuracy(self.candidate_results)

    @property
    def accuracy_delta(self) -> float:
        return self.candidate_accuracy - self.baseline_accuracy

    @property
    def baseline_mean_latency_ms(self) -> float:
        return _mean_latency(self.baseline_results)

    @property
    def candidate_mean_latency_ms(self) -> float:
        return _mean_latency(self.candidate_results)


def _accuracy(results: Iterable[CaseResult]) -> float:
    items = tuple(results)
    if not items:
        return 0.0
    return sum(result.passed for result in items) / len(items)


def _mean_latency(results: Iterable[CaseResult]) -> float:
    items = tuple(results)
    if not items:
        return 0.0
    return sum(result.latency_ms for result in items) / len(items)


def _run_cases(
    cases: tuple[BenchmarkCase, ...],
    answer: AnswerFunction,
    evaluator: Evaluator,
) -> tuple[CaseResult, ...]:
    results: list[CaseResult] = []
    for case in cases:
        started = perf_counter()
        try:
            actual = answer(case.prompt)
            latency_ms = (perf_counter() - started) * 1000
            passed = evaluator(actual, case.expected)
            results.append(
                CaseResult(
                    case_id=case.case_id,
                    category=case.category,
                    passed=bool(passed),
                    latency_ms=latency_ms,
                    actual=actual,
                )
            )
        except Exception as exc:
            latency_ms = (perf_counter() - started) * 1000
            results.append(
                CaseResult(
                    case_id=case.case_id,
                    category=case.category,
                    passed=False,
                    latency_ms=latency_ms,
                    error=f"{type(exc).__name__}: {exc}",
                )
            )
    return tuple(results)


def run_benchmark(
    suite: BenchmarkSuite,
    baseline: AnswerFunction,
    candidate: AnswerFunction,
    evaluator: Evaluator = exact_match,
) -> BenchmarkReport:
    """Run baseline and candidate against the same fixed cases.

    This runner is synchronous and in-process. Only trusted callables should be
    passed. It records exceptions as failed cases and does not persist answer
    text automatically.
    """
    baseline_results = _run_cases(suite.cases, baseline, evaluator)
    candidate_results = _run_cases(suite.cases, candidate, evaluator)
    return BenchmarkReport(
        suite_name=suite.name,
        suite_version=suite.version,
        case_count=len(suite.cases),
        baseline_results=baseline_results,
        candidate_results=candidate_results,
    )


def record_benchmark_metrics(
    store: ExperimentStore,
    experiment_id: str,
    report: BenchmarkReport,
) -> None:
    """Persist aggregate metrics for a running experiment."""
    split = f"{report.suite_name}:{report.suite_version}"
    metrics = (
        ("baseline_accuracy", report.baseline_accuracy, "fraction"),
        ("candidate_accuracy", report.candidate_accuracy, "fraction"),
        ("accuracy_delta", report.accuracy_delta, "fraction"),
        ("baseline_mean_latency_ms", report.baseline_mean_latency_ms, "ms"),
        ("candidate_mean_latency_ms", report.candidate_mean_latency_ms, "ms"),
    )
    for name, value, unit in metrics:
        store.record_metric(
            experiment_id,
            name,
            value,
            unit=unit,
            split=split,
        )
