import pytest
from project_system.evaluation import evaluate_retrieval


def test_recall_and_citation_precision():
    metrics = evaluate_retrieval(["A", "B"], ["A", "C"], ["A", "X"])
    assert metrics.recall_at_k == 0.5
    assert metrics.citation_precision == 0.5


def test_empty_expected_set_is_perfect_recall_by_convention():
    assert evaluate_retrieval([], []).recall_at_k == 1.0


def test_duplicate_retrieval_is_rejected():
    with pytest.raises(ValueError):
        evaluate_retrieval(["A"], ["A", "A"])
