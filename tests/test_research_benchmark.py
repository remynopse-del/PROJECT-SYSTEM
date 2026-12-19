import pytest

from tools.research_benchmark import evaluate, score_record


def test_retrieval_metrics():
    result = score_record({
        "expected_ids": ["a", "b"],
        "retrieved_ids": ["x", "b", "a"],
        "latency_ms": 120,
        "input_tokens": 50,
        "output_tokens": 20,
        "citation_supported": True,
    })
    assert result["precision"] == pytest.approx(2 / 3)
    assert result["recall"] == 1
    assert result["reciprocal_rank"] == pytest.approx(1 / 2)


def test_empty_retrieval_and_empty_expected():
    result = score_record({"expected_ids": [], "retrieved_ids": []})
    assert result["precision"] == 0
    assert result["recall"] == 1


def test_aggregate_metrics():
    result = evaluate([
        {"expected_ids": ["a"], "retrieved_ids": ["a"], "latency_ms": 100},
        {"expected_ids": ["b"], "retrieved_ids": [], "latency_ms": 300},
    ])
    assert result["queries"] == 2
    assert result["mean_recall"] == pytest.approx(0.5)
    assert result["total_input_tokens"] == 0


def test_invalid_evidence_id():
    with pytest.raises(ValueError):
        score_record({"expected_ids": [""], "retrieved_ids": []})


def test_empty_benchmark_rejected():
    with pytest.raises(ValueError):
        evaluate([])
