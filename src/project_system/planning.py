"""Explicit, auditable query plans for multi-part research.

This module does not pretend to infer subquestions deterministically. A planner
(LLM or human) proposes them; this layer validates, preserves the parent question,
and executes each requirement through the existing hybrid retrieval interface.
"""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable, Sequence
from typing import Any

from .hybrid_search import hybrid_search_claims
from .retrieval import reciprocal_rank_fusion


@dataclass(frozen=True)
class EvidenceNeed:
    need_id: str
    question: str
    required: bool = True


@dataclass(frozen=True)
class ResearchPlan:
    question: str
    needs: tuple[EvidenceNeed, ...]
    planner: str = "human_or_external_model"
    status: str = "proposed"


def build_research_plan(
    question: str,
    subquestions: Sequence[str],
    *,
    planner: str = "human_or_external_model",
    max_needs: int = 8,
) -> ResearchPlan:
    """Validate a proposed decomposition; plans remain proposed until reviewed."""
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Parent question cannot be empty")
    if not 1 <= max_needs <= 20:
        raise ValueError("max_needs must be between 1 and 20")
    if not subquestions or len(subquestions) > max_needs:
        raise ValueError("Provide between 1 and max_needs subquestions")
    if not isinstance(planner, str) or not planner.strip():
        raise ValueError("Planner label cannot be empty")

    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in subquestions:
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("Every subquestion must be a non-empty string")
        value = " ".join(raw.split())
        key = value.casefold()
        if key not in seen:
            cleaned.append(value)
            seen.add(key)
    if not cleaned:
        raise ValueError("A plan must contain at least one unique need")
    needs = tuple(
        EvidenceNeed(need_id=f"need-{index:02d}", question=value)
        for index, value in enumerate(cleaned, start=1)
    )
    return ResearchPlan(
        question=" ".join(question.split()),
        needs=needs,
        planner=planner,
        status="proposed",
    )


def execute_research_plan(
    store: Any,
    plan: ResearchPlan,
    *,
    semantic_retriever: Callable[[str, int], Sequence[str]] | None = None,
    per_need_limit: int = 20,
    final_limit: int = 30,
) -> dict[str, Any]:
    """Retrieve per evidence need, fuse candidates, and expose review gaps.

    Candidate coverage means a retriever returned at least one claim; it does
    not mean that claim is verified. If the store supports evidence summaries,
    each result also carries its linked source and contradiction counts.
    """
    if not isinstance(plan, ResearchPlan):
        raise TypeError("plan must be a ResearchPlan")
    if not 1 <= per_need_limit <= 100 or not 1 <= final_limit <= 100:
        raise ValueError("Retrieval limits must be between 1 and 100")

    rankings: dict[str, list[str]] = {}
    need_results: dict[str, list[dict[str, Any]]] = {}
    by_id: dict[str, dict[str, Any]] = {}
    matched_needs: dict[str, list[str]] = {}

    for need in plan.needs:
        rows = hybrid_search_claims(
            store,
            need.question,
            semantic_retriever=semantic_retriever,
            limit=per_need_limit,
        )
        need_results[need.need_id] = rows
        rankings[need.need_id] = [row["claim_id"] for row in rows]
        for row in rows:
            claim_id = row["claim_id"]
            by_id[claim_id] = row
            matched_needs.setdefault(claim_id, []).append(need.need_id)

    fused = reciprocal_rank_fusion(rankings, limit=final_limit)
    results = []
    for claim_id, score in fused:
        if claim_id not in by_id:
            continue
        row = {
            **by_id[claim_id],
            "plan_score": score,
            "matched_needs": matched_needs.get(claim_id, []),
            "evidence_review": "unavailable",
        }
        evidence_summary = getattr(store, "evidence_summary_for_claim", None)
        if callable(evidence_summary):
            summary = evidence_summary(claim_id)
            contradictions = summary.get("contradicting_source_count", 0)
            support = summary.get("independent_support_count", 0)
            row["evidence_summary"] = summary
            row["evidence_review"] = (
                "contradiction_present" if contradictions
                else "linked_support_present" if support
                else "no_independent_support_linked"
            )
        results.append(row)

    coverage = {
        need.need_id: {
            "question": need.question,
            "status": "covered" if rankings[need.need_id] else "missing",
            "result_count": len(rankings[need.need_id]),
        }
        for need in plan.needs
    }
    required = [need for need in plan.needs if need.required]
    known = len(required)
    covered = sum(coverage[need.need_id]["status"] == "covered" for need in required)
    return {
        "question": plan.question,
        "plan_status": plan.status,
        "planner": plan.planner,
        "coverage": covered / known if known else None,
        "covered_needs": covered,
        "required_needs": known,
        "needs": coverage,
        "results": results,
    }
