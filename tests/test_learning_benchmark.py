import pytest

from tools.learning_benchmark import evaluate, score_record


def row(**overrides):
    value = {
        "task_id": "task-1",
        "memory_strategy": "episodic",
        "expected": "north",
        "predicted": "north",
        "available_episode_ids": ["episode-1"],
        "retrieved_episode_ids": ["episode-1"],
        "split": "held_out",
        "baseline_predicted": "unknown",
        "latency_ms": 100,
        "input_tokens": 20,
        "output_tokens": 5,
    }
    value.update(overrides)
    return value


def test_score_record_checks_retrieval_provenance():
    result = score_record(row(retrieved_episode_ids=["episode-1", "not-available"]))
    assert result["correct"] is True
    assert result["valid_retrieval_count"] == 1
    assert result["invalid_retrieval_count"] == 1


def test_evaluate_reports_transfer_and_negative_transfer():
    result = evaluate([
        row(task_id="good", baseline_predicted="unknown"),
        row(
            task_id="regression",
            expected="east",
            predicted="west",
            baseline_predicted="east",
            available_episode_ids=["episode-2"],
            retrieved_episode_ids=["episode-2"],
        ),
        row(
            task_id="improvement",
            expected="blue",
            predicted="blue",
            baseline_predicted="red",
            available_episode_ids=["episode-3"],
            retrieved_episode_ids=["episode-3"],
        ),
    ])
    metrics = result["strategies"]["episodic"]
    assert metrics["tasks"] == 3
    assert metrics["held_out_accuracy"] == pytest.approx(2 / 3)
    assert metrics["negative_transfer_count"] == 1
    assert metrics["negative_transfer_rate"] == pytest.approx(1.0)
    assert metrics["accuracy_delta_vs_baseline"] == pytest.approx(1 / 3)


def test_no_retrieval_does_not_claim_memory_application():
    metrics = evaluate([
        row(retrieved_episode_ids=[], available_episode_ids=[])
    ])["strategies"]["episodic"]
    assert metrics["memory_application_rate"] == 0
    assert metrics["retrieval_provenance_rate"] == 0


def test_invalid_retrieval_list_is_rejected():
    with pytest.raises(ValueError, match="list of strings"):
        score_record(row(retrieved_episode_ids="episode-1"))


def test_duplicate_task_for_same_strategy_is_rejected():
    with pytest.raises(ValueError, match="Duplicate task_id"):
        evaluate([row(), row()])


def test_empty_benchmark_is_rejected():
    with pytest.raises(ValueError, match="no records"):
        evaluate([])



def test_evaluate_reports_category_metrics():
    metrics = evaluate([
        row(task_id="a", category="temporal", split="held_out"),
        row(task_id="b", category="abstention", expected="unknown", predicted="unknown"),
    ])["strategies"]["episodic"]
    assert metrics["category_metrics"]["temporal"]["tasks"] == 1
    assert metrics["category_metrics"]["temporal"]["held_out_accuracy"] == 1.0
    assert metrics["category_metrics"]["abstention"]["accuracy"] == 1.0


def test_evaluate_reports_abstention_precision_recall():
    metrics = evaluate([
        row(task_id="a", should_abstain=True, abstained=True),
        row(task_id="b", expected="south", predicted="south",
            should_abstain=False, abstained=True),
        row(task_id="c", expected="west", predicted="west",
            should_abstain=True, abstained=False),
    ])["strategies"]["episodic"]["abstention"]
    assert metrics["tasks"] == 3
    assert metrics["accuracy"] == pytest.approx(1 / 3)
    assert metrics["precision"] == pytest.approx(1 / 2)
    assert metrics["recall"] == pytest.approx(1 / 2)
    assert metrics["false_abstentions"] == 1
    assert metrics["missed_abstentions"] == 1


def test_abstention_fields_must_be_supplied_together():
    with pytest.raises(ValueError, match="supplied together"):
        score_record(row(should_abstain=True))


def test_abstention_fields_must_be_boolean():
    with pytest.raises(ValueError, match="must be a boolean"):
        score_record(row(should_abstain="yes", abstained=True))
