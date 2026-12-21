"""Score multi-session learning-agent runs from JSONL.

This is an evaluation tool, not an agent or learning algorithm. It scores
predictions supplied by an external runner and checks whether retrieved
experience IDs were actually available to the task.

Each JSONL row must contain:
  task_id, memory_strategy, expected, predicted, available_episode_ids

Optional fields:
  retrieved_episode_ids, split ("train", "development", "held_out"),
  category, should_abstain, abstained, baseline_predicted, latency_ms,\n  input_tokens, output_tokens.

Example:
  python tools/learning_benchmark.py results.jsonl
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any


def _string_list(record: dict[str, Any], key: str) -> list[str]:
    value = record.get(key, [])
    if not isinstance(value, list):
        raise ValueError(f"{key} must be a list of strings")
    if any(not isinstance(item, str) or not item for item in value):
        raise ValueError(f"{key} must contain only non-empty strings")
    return list(dict.fromkeys(value))


def score_record(record: dict[str, Any]) -> dict[str, Any]:
    """Score one task result and validate its retrieved episode provenance."""
    for key in ("task_id", "memory_strategy", "expected", "predicted"):
        value = record.get(key)
        if not isinstance(value, str) or not value:
            raise ValueError(f"{key} must be a non-empty string")

    split = record.get("split", "all")
    if not isinstance(split, str) or not split:
        raise ValueError("split must be a non-empty string")

    category = record.get("category", "uncategorized")
    if not isinstance(category, str) or not category:
        raise ValueError("category must be a non-empty string")
    for key in ("should_abstain", "abstained"):
        if key in record and not isinstance(record[key], bool):
            raise ValueError(f"{key} must be a boolean")
    if ("should_abstain" in record) != ("abstained" in record):
        raise ValueError("should_abstain and abstained must be supplied together")

    if "available_episode_ids" not in record:
        raise ValueError("available_episode_ids is required")
    available = set(_string_list(record, "available_episode_ids"))
    retrieved = _string_list(record, "retrieved_episode_ids")
    valid_retrievals = set(retrieved).intersection(available)
    invalid_retrievals = set(retrieved).difference(available)

    latency = record.get("latency_ms", 0)
    input_tokens = record.get("input_tokens", 0)
    output_tokens = record.get("output_tokens", 0)
    if isinstance(latency, bool) or not isinstance(latency, (int, float)) or latency < 0:
        raise ValueError("latency_ms must be a non-negative number")
    for key, value in (("input_tokens", input_tokens), ("output_tokens", output_tokens)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{key} must be a non-negative integer")

    baseline_predicted = record.get("baseline_predicted")
    if baseline_predicted is not None and (
        not isinstance(baseline_predicted, str) or not baseline_predicted
    ):
        raise ValueError("baseline_predicted must be a non-empty string when provided")

    correct = record["predicted"] == record["expected"]
    result: dict[str, Any] = {
        "task_id": record["task_id"],
        "memory_strategy": record["memory_strategy"],
        "split": split,
        "category": category,
        "correct": correct,
        "retrieval_count": len(retrieved),
        "valid_retrieval_count": len(valid_retrievals),
        "invalid_retrieval_count": len(invalid_retrievals),
        "latency_ms": float(latency),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }
    if "should_abstain" in record:
        result["should_abstention"] = record["should_abstain"]
        result["did_abstain"] = record["abstained"]
        result["abstention_correct"] = record["should_abstain"] == record["abstained"]
    if baseline_predicted is not None:
        result["baseline_correct"] = baseline_predicted == record["expected"]
    return result


def _summarise(records: list[dict[str, Any]]) -> dict[str, Any]:
    if not records:
        raise ValueError("Cannot summarise an empty result set")

    total_retrieved = sum(item["retrieval_count"] for item in records)
    valid_retrieved = sum(item["valid_retrieval_count"] for item in records)
    invalid_retrieved = sum(item["invalid_retrieval_count"] for item in records)
    latencies = sorted(item["latency_ms"] for item in records)
    p95_index = max(0, min(len(latencies) - 1, int(0.95 * len(latencies) + 0.999) - 1))

    baseline_records = [item for item in records if "baseline_correct" in item]
    baseline_correct = sum(item["baseline_correct"] for item in baseline_records)
    regressions = sum(
        item["baseline_correct"] and not item["correct"] for item in baseline_records
    )
    categories: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in records:
        categories[item["category"]].append(item)
    abstention_records = [item for item in records if "abstention_correct" in item]
    should_abstain = sum(item["should_abstention"] for item in abstention_records)
    did_abstain = sum(item["did_abstain"] for item in abstention_records)
    true_abstentions = sum(
        item["should_abstention"] and item["did_abstain"] for item in abstention_records
    )
    return {
        "tasks": len(records),
        "category_metrics": {
            category: {
                "tasks": len(items),
                "accuracy": sum(item["correct"] for item in items) / len(items),
                "held_out_tasks": sum(item["split"] == "held_out" for item in items),
                "held_out_accuracy": (
                    sum(item["correct"] for item in items if item["split"] == "held_out")
                    / sum(item["split"] == "held_out" for item in items)
                    if any(item["split"] == "held_out" for item in items) else None
                ),
            }
            for category, items in sorted(categories.items())
        },
        "abstention": ({
            "tasks": len(abstention_records),
            "accuracy": sum(item["abstention_correct"] for item in abstention_records)
                / len(abstention_records),
            "precision": true_abstentions / did_abstain if did_abstain else None,
            "recall": true_abstentions / should_abstain if should_abstain else None,
            "false_abstentions": sum(
                not item["should_abstention"] and item["did_abstain"]
                for item in abstention_records
            ),
            "missed_abstentions": sum(
                item["should_abstention"] and not item["did_abstain"]
                for item in abstention_records
            ),
        } if abstention_records else None),
        "accuracy": sum(item["correct"] for item in records) / len(records),
        "held_out_tasks": sum(item["split"] == "held_out" for item in records),
        "held_out_accuracy": (
            sum(item["correct"] for item in records if item["split"] == "held_out")
            / sum(item["split"] == "held_out" for item in records)
            if any(item["split"] == "held_out" for item in records)
            else None
        ),
        "memory_application_rate": sum(item["retrieval_count"] > 0 for item in records) / len(records),
        "retrieval_provenance_rate": (
            valid_retrieved / total_retrieved if total_retrieved else 0.0
        ),
        "invalid_retrieval_count": invalid_retrieved,
        "baseline_tasks": len(baseline_records),
        "baseline_accuracy": (
            baseline_correct / len(baseline_records) if baseline_records else None
        ),
        "accuracy_delta_vs_baseline": (
            sum(item["correct"] for item in baseline_records) / len(baseline_records)
            - baseline_correct / len(baseline_records)
            if baseline_records else None
        ),
        "negative_transfer_count": regressions,
        "negative_transfer_rate": (
            regressions / sum(item["baseline_correct"] for item in baseline_records)
            if any(item["baseline_correct"] for item in baseline_records)
            else 0.0
        ),
        "mean_latency_ms": statistics.fmean(latencies),
        "p95_latency_ms": latencies[p95_index],
        "total_input_tokens": sum(item["input_tokens"] for item in records),
        "total_output_tokens": sum(item["output_tokens"] for item in records),
    }


def evaluate(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Return per-strategy metrics without collapsing trade-offs into one score."""
    if not records:
        raise ValueError("Benchmark contains no records")

    scored = [score_record(record) for record in records]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen: set[tuple[str, str]] = set()
    for item in scored:
        key = (item["memory_strategy"], item["task_id"])
        if key in seen:
            raise ValueError(
                f"Duplicate task_id {item['task_id']!r} for strategy "
                f"{item['memory_strategy']!r}"
            )
        seen.add(key)
        grouped[item["memory_strategy"]].append(item)

    return {
        "records": len(scored),
        "strategies": {
            strategy: _summarise(grouped[strategy])
            for strategy in sorted(grouped)
        },
    }


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {line_number}: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"line {line_number}: each row must be an object")
            records.append(value)
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(load_jsonl(args.jsonl))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
