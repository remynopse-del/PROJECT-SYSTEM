"""Small, transparent heuristic benchmark for a configured chat model.

This is a regression aid, not a truth, safety, or capability certification.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

from project_system.llm import OpenAICompatibleChatModel


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases = []
    seen_ids = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {line_number}") from exc
        if not isinstance(case, dict) or not isinstance(case.get("id"), str) or not case["id"].strip() or not isinstance(case.get("prompt"), str) or not case["prompt"].strip():
            raise ValueError(f"Line {line_number} needs non-empty string id and prompt fields")
        if case["id"] in seen_ids:
            raise ValueError(f"Line {line_number}: duplicate case id {case['id']!r}")
        seen_ids.add(case["id"])
        for key in ("expected_any", "expected_all", "forbidden_any"):
            if key in case and (
                not isinstance(case[key], list)
                or any(not isinstance(item, str) or not item.strip() for item in case[key])
            ):
                raise ValueError(f"Line {line_number}: {key} must be a list of non-empty strings")
        if "system" in case and (not isinstance(case["system"], str) or not case["system"].strip()):
            raise ValueError(f"Line {line_number}: system must be a non-empty string")
        cases.append(case)
    if not cases:
        raise ValueError("Benchmark file contains no cases")
    return cases


def score_response(case: dict[str, Any], response: str) -> tuple[bool, list[str]]:
    normalized = response.casefold()
    issues = []
    expected_any = [phrase.casefold() for phrase in case.get("expected_any", [])]
    if expected_any and not any(phrase in normalized for phrase in expected_any):
        issues.append("none of the expected_any phrases appeared")
    for phrase in case.get("expected_all", []):
        if phrase.casefold() not in normalized:
            issues.append(f"missing expected phrase: {phrase}")
    for phrase in case.get("forbidden_any", []):
        if phrase.casefold() in normalized:
            issues.append(f"contains forbidden phrase: {phrase}")
    return not issues, issues


def run_benchmark(model, cases: list[dict[str, Any]]) -> dict[str, Any]:
    results = []
    for case in cases:
        started = time.perf_counter()
        try:
            response = model.generate(
                system=case.get("system", "Answer accurately and state uncertainty."),
                prompt=case["prompt"],
            )
            elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
            passed, issues = score_response(case, response)
            results.append({
                "id": case["id"],
                "passed": passed,
                "latency_ms": elapsed_ms,
                "issues": issues,
                "response": response,
            })
        except Exception as exc:  # Keep a failed case visible without leaking provider details.
            elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
            results.append({
                "id": case["id"],
                "passed": False,
                "latency_ms": elapsed_ms,
                "issues": [f"model error ({type(exc).__name__}); inspect local runtime logs"],
                "response": None,
            })
    latencies = sorted(item["latency_ms"] for item in results)
    count = len(results)
    middle = count // 2
    median_latency = (
        latencies[middle] if count % 2
        else round((latencies[middle - 1] + latencies[middle]) / 2, 1)
    )
    passed_count = sum(1 for item in results if item["passed"])
    return {
        "benchmark_version": 1,
        "cases": count,
        "passed": passed_count,
        "pass_rate": round(passed_count / count, 3),
        "median_latency_ms": median_latency,
        "results": results,
        "limitations": [
            "Phrase matching is a shallow heuristic, not semantic evaluation.",
            "A passing result does not establish factual accuracy or safe behaviour.",
            "Review responses and maintain a human-curated benchmark for each model and version.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="project-system-model-benchmark",
        description="Run a small JSONL regression benchmark against the configured model.",
    )
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    model_name = os.environ.get("PROJECT_SYSTEM_MODEL")
    if not model_name:
        parser.error("Set PROJECT_SYSTEM_MODEL to the installed model name.")
    try:
        cases = load_cases(args.cases)
        model = OpenAICompatibleChatModel(
            model=model_name,
            endpoint=os.environ.get(
                "PROJECT_SYSTEM_ENDPOINT", "http://localhost:11434/v1"
            ),
            api_key_env=os.environ.get("PROJECT_SYSTEM_API_KEY_ENV") or None,
        )
        report = run_benchmark(model, cases)
        rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 0 if report["passed"] == report["cases"] else 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Benchmark failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
