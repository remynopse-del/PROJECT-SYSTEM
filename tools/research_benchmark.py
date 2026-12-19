"""Evaluate retrieval runs from JSONL without external dependencies.

Each line is an object with:
  expected_ids: list[str]
  retrieved_ids: list[str]
Optional:
  latency_ms: number
  input_tokens: int
  output_tokens: int
  citation_supported: bool

Example:
  python tools/research_benchmark.py run.jsonl
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any


def score_record(record: dict[str, Any]) -> dict[str, float | int]:
    expected = list(dict.fromkeys(record.get("expected_ids", [])))
    retrieved = list(dict.fromkeys(record.get("retrieved_ids", [])))
    if any(not isinstance(x, str) or not x for x in expected + retrieved):
        raise ValueError("Evidence IDs must be non-empty strings")
    relevant = set(expected).intersection(retrieved)
    precision = len(relevant) / len(retrieved) if retrieved else 0.0
    recall = len(relevant) / len(expected) if expected else 1.0
    reciprocal_rank = 0.0
    for rank, item in enumerate(retrieved, start=1):
        if item in set(expected):
            reciprocal_rank = 1.0 / rank
            break
    return {
        "precision": precision,
        "recall": recall,
        "reciprocal_rank": reciprocal_rank,
        "evidence_coverage": recall,
        "latency_ms": float(record.get("latency_ms", 0)),
        "input_tokens": int(record.get("input_tokens", 0)),
        "output_tokens": int(record.get("output_tokens", 0)),
        "citation_supported": int(bool(record.get("citation_supported", False))),
    }


def evaluate(records: list[dict[str, Any]]) -> dict[str, float | int]:
    if not records:
        raise ValueError("Benchmark file contains no records")
    scores = [score_record(record) for record in records]
    def mean(key: str) -> float:
        return statistics.fmean(float(item[key]) for item in scores)
    latencies = sorted(float(item["latency_ms"]) for item in scores)
    p95_index = max(0, min(len(latencies) - 1, int(0.95 * len(latencies) + 0.999) - 1))
    return {
        "queries": len(scores),
        "mean_precision": mean("precision"),
        "mean_recall": mean("recall"),
        "mean_reciprocal_rank": mean("reciprocal_rank"),
        "mean_evidence_coverage": mean("evidence_coverage"),
        "citation_support_rate": mean("citation_supported"),
        "mean_latency_ms": mean("latency_ms"),
        "p95_latency_ms": latencies[p95_index],
        "total_input_tokens": sum(int(x["input_tokens"]) for x in scores),
        "total_output_tokens": sum(int(x["output_tokens"]) for x in scores),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    records = []
    with args.jsonl.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError("Each JSONL row must be an object")
                records.append(value)
            except (json.JSONDecodeError, ValueError) as exc:
                parser.error(f"line {line_number}: {exc}")
    try:
        result = evaluate(records)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
