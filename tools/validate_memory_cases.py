"""Validate a synthetic multi-session memory benchmark manifest.

The manifest contains task definitions, not model outputs. Never pass the
expected answers or held-out cases to a strategy being evaluated.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


VALID_SPLITS = {"development", "held_out"}


def validate_case(case: dict[str, Any]) -> None:
    for key in ("task_id", "category", "question", "expected"):
        value = case.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} must be a non-empty string")

    split = case.get("split")
    if not isinstance(split, str) or split not in VALID_SPLITS:
        raise ValueError("split must be development or held_out")
    if not isinstance(case.get("should_abstain"), bool):
        raise ValueError("should_abstain must be a boolean")

    episodes = case.get("episodes")
    if not isinstance(episodes, list):
        raise ValueError("episodes must be a list")
    episode_ids: set[str] = set()
    turns: list[int] = []
    for episode in episodes:
        if not isinstance(episode, dict):
            raise ValueError("each episode must be an object")
        episode_id = episode.get("episode_id")
        turn = episode.get("turn")
        text = episode.get("text")
        if not isinstance(episode_id, str) or not episode_id:
            raise ValueError("episode_id must be a non-empty string")
        if episode_id in episode_ids:
            raise ValueError(f"duplicate episode_id: {episode_id}")
        if isinstance(turn, bool) or not isinstance(turn, int) or turn < 0:
            raise ValueError(f"episode {episode_id} turn must be a non-negative integer")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"episode {episode_id} text must be non-empty")
        episode_ids.add(episode_id)
        turns.append(turn)
    if turns != sorted(turns):
        raise ValueError("episode turns must be ordered chronologically")

    required = case.get("required_episode_ids")
    if not isinstance(required, list) or any(
        not isinstance(item, str) or not item for item in required
    ):
        raise ValueError("required_episode_ids must be a list of non-empty strings")
    if len(required) != len(set(required)):
        raise ValueError("required_episode_ids must be unique")
    unknown = set(required).difference(episode_ids)
    if unknown:
        raise ValueError(f"required episode IDs are not in episodes: {sorted(unknown)}")


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    seen: set[str] = set()
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                case = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {line_number}: {exc}") from exc
            if not isinstance(case, dict):
                raise ValueError(f"line {line_number}: each case must be an object")
            try:
                validate_case(case)
            except ValueError as exc:
                raise ValueError(f"line {line_number}: {exc}") from exc
            task_id = case["task_id"]
            if task_id in seen:
                raise ValueError(f"line {line_number}: duplicate task_id: {task_id}")
            seen.add(task_id)
            cases.append(case)
    if not cases:
        raise ValueError("benchmark manifest contains no cases")
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    try:
        cases = load_cases(args.jsonl)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({
        "cases": len(cases),
        "splits": dict(sorted(Counter(case["split"] for case in cases).items())),
        "categories": dict(sorted(Counter(case["category"] for case in cases).items())),
        "abstention_cases": sum(case["should_abstain"] for case in cases),
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
