import pytest

from project_system.planning import (
    ResearchPlan,
    build_research_plan,
    execute_research_plan,
)


class FakeStore:
    def __init__(self):
        self.rows = [
            {"claim_id": "a", "text": "alpha", "classification": "inference"},
            {"claim_id": "b", "text": "beta", "classification": "observed"},
            {"claim_id": "c", "text": "gamma", "classification": "verified"},
        ]

    def search_claims(self, query, limit=20):
        if "origin" in query:
            return self.rows[:2]
        if "cost" in query:
            return self.rows[1:3]
        return []

    def list_claims(self):
        return self.rows

    def evidence_summary_for_claim(self, claim_id):
        return {
            "sources": [],
            "independent_support_count": 1 if claim_id == "a" else 0,
            "contradicting_source_count": 1 if claim_id == "b" else 0,
        }


def test_build_plan_normalises_and_deduplicates_subquestions():
    plan = build_research_plan(
        "  How does the system work? ",
        [" How does it begin? ", "How does it begin?", "What does it cost?"],
    )
    assert plan.question == "How does the system work?"
    assert [need.need_id for need in plan.needs] == ["need-01", "need-02"]
    assert plan.status == "proposed"


def test_build_plan_rejects_empty_or_excessive_subquestions():
    with pytest.raises(ValueError):
        build_research_plan("question", [])
    with pytest.raises(ValueError):
        build_research_plan("question", ["x", "y"], max_needs=1)


def test_execution_reports_per_need_gaps_and_fuses_results():
    plan = build_research_plan(
        "How does it work and what does it cost?",
        ["origin of the system", "cost of the system", "unanswered topic"],
    )
    result = execute_research_plan(FakeStore(), plan)
    assert result["coverage"] == pytest.approx(2 / 3)
    assert result["needs"]["need-03"]["status"] == "missing"
    by_id = {row["claim_id"]: row for row in result["results"]}
    assert by_id["b"]["matched_needs"] == ["need-01", "need-02"]


def test_execution_rejects_unvalidated_plan_type():
    with pytest.raises(TypeError):
        execute_research_plan(FakeStore(), object())



def test_execution_surfaces_contradictions_without_claiming_verification():
    plan = build_research_plan("How does it work?", ["origin of the system"])
    result = execute_research_plan(FakeStore(), plan)
    by_id = {row["claim_id"]: row for row in result["results"]}
    assert by_id["a"]["evidence_review"] == "linked_support_present"
    assert by_id["b"]["evidence_review"] == "contradiction_present"
    assert by_id["c"]["evidence_review"] == "no_independent_support_linked"
