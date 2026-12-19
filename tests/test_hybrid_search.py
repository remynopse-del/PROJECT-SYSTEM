from project_system.hybrid_search import hybrid_search_claims


class FakeStore:
    def __init__(self):
        self.rows = [
            {"claim_id": "a", "text": "alpha", "classification": "inference"},
            {"claim_id": "b", "text": "beta", "classification": "observed"},
            {"claim_id": "c", "text": "gamma", "classification": "verified"},
        ]

    def search_claims(self, query, limit=20):
        assert query == "system rules"
        return self.rows[:limit][:2]

    def list_claims(self):
        return self.rows


def test_lexical_baseline_is_available_without_semantic_model():
    results = hybrid_search_claims(FakeStore(), "system rules")
    assert [row["claim_id"] for row in results] == ["a", "b"]
    assert results[0]["retrieved_by"] == ["lexical"]
    assert results[0]["retrieval_score"] > 0


def test_semantic_and_lexical_results_are_fused_with_provenance():
    results = hybrid_search_claims(
        FakeStore(),
        "system rules",
        semantic_retriever=lambda _query, _limit: ["b", "c"],
    )
    by_id = {row["claim_id"]: row for row in results}
    assert by_id["b"]["retrieved_by"] == ["lexical", "semantic"]
    assert by_id["c"]["retrieved_by"] == ["semantic"]
    assert by_id["b"]["retrieval_score"] > by_id["a"]["retrieval_score"]


def test_unknown_semantic_ids_are_not_emitted():
    results = hybrid_search_claims(
        FakeStore(),
        "system rules",
        semantic_retriever=lambda _query, _limit: ["not-in-store"],
    )
    assert all(row["claim_id"] != "not-in-store" for row in results)


def test_invalid_limits_are_rejected():
    import pytest

    with pytest.raises(ValueError):
        hybrid_search_claims(FakeStore(), "system rules", limit=0)
    with pytest.raises(ValueError):
        hybrid_search_claims(FakeStore(), "system rules", limit=5, candidate_limit=4)
