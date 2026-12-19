"""Dependency-free ranked-list fusion and evidence coverage utilities."""
from __future__ import annotations
from collections.abc import Mapping, Sequence


def reciprocal_rank_fusion(rankings: Mapping[str, Sequence[str]], *, k: int = 60,
                           weights: Mapping[str, float] | None = None,
                           limit: int = 20) -> list[tuple[str, float]]:
    """Fuse ranked lists with weighted reciprocal-rank fusion."""
    if k < 1 or limit < 1:
        raise ValueError("k and limit must be positive")
    if weights is not None:
        unknown = set(weights).difference(rankings)
        if unknown:
            raise ValueError(f"Weights supplied for unknown retrievers: {sorted(unknown)}")
        if any(value < 0 for value in weights.values()):
            raise ValueError("Retriever weights cannot be negative")
    scores: dict[str, float] = {}
    first_seen: dict[str, int] = {}
    sequence = 0
    for name, ranking in rankings.items():
        weight = 1.0 if weights is None else weights.get(name, 1.0)
        seen: set[str] = set()
        for rank, item in enumerate(ranking, start=1):
            if not isinstance(item, str) or not item:
                raise ValueError("Evidence IDs must be non-empty strings")
            if item in seen:
                continue
            seen.add(item)
            first_seen.setdefault(item, sequence)
            sequence += 1
            scores[item] = scores.get(item, 0.0) + weight / (k + rank)
    ordered = sorted(scores, key=lambda item: (-scores[item], first_seen[item]))
    return [(item, scores[item]) for item in ordered[:limit]]


def evidence_requirement_coverage(requirements: Mapping[str, Sequence[str]],
                                  retrieved_ids: Sequence[str]) -> dict[str, object]:
    """Report coverage for each required evidence component of a question."""
    retrieved = set(retrieved_ids)
    details: dict[str, dict[str, object]] = {}
    covered_count = known_count = 0
    for requirement, expected_ids in requirements.items():
        expected = set(expected_ids)
        if not expected:
            details[requirement] = {"status": "unknown", "matched_ids": [], "missing_ids": []}
            continue
        known_count += 1
        matched = sorted(expected.intersection(retrieved))
        missing = sorted(expected.difference(retrieved))
        covered = bool(matched)
        covered_count += int(covered)
        details[requirement] = {
            "status": "covered" if covered else "missing",
            "matched_ids": matched,
            "missing_ids": missing,
        }
    return {
        "coverage": covered_count / known_count if known_count else None,
        "covered_requirements": covered_count,
        "known_requirements": known_count,
        "requirements": details,
    }
