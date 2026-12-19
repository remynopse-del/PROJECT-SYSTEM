import pytest
from project_system.retrieval import evidence_requirement_coverage, reciprocal_rank_fusion


def test_rrf_promotes_documents_ranked_by_multiple_retrievers():
    result = reciprocal_rank_fusion({
        "lexical": ["exact", "shared", "lexical-only"],
        "dense": ["shared", "semantic-only", "exact"],
    })
    assert {item for item, _ in result[:2]} == {"exact", "shared"}


def test_rrf_is_deterministic_and_deduplicates_each_list():
    rankings = {"fts": ["a", "a", "b"], "dense": ["b", "c"]}
    assert reciprocal_rank_fusion(rankings) == reciprocal_rank_fusion(rankings)
    assert len(reciprocal_rank_fusion(rankings)) == 3


def test_rrf_weights_and_limit():
    result = reciprocal_rank_fusion({"lexical": ["a"], "dense": ["b"]},
                                    weights={"lexical": 0.0, "dense": 2.0}, limit=1)
    assert result[0][0] == "b"


@pytest.mark.parametrize("kwargs", [
    {"k": 0}, {"limit": 0}, {"weights": {"missing": 1.0}},
    {"weights": {"fts": -1.0}},
])
def test_rrf_rejects_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        reciprocal_rank_fusion({"fts": ["a"]}, **kwargs)


def test_rrf_rejects_empty_ids():
    with pytest.raises(ValueError):
        reciprocal_rank_fusion({"fts": [""]})


def test_requirement_coverage_reports_gaps_and_unknowns():
    result = evidence_requirement_coverage(
        {"origin": ["s1"], "mechanics": ["s2", "s3"], "unknown": []}, ["s1", "s3"])
    assert result["coverage"] == 1.0
    assert result["requirements"]["origin"]["status"] == "covered"
    assert result["requirements"]["mechanics"]["missing_ids"] == ["s2"]
    assert result["requirements"]["unknown"]["status"] == "unknown"


def test_all_unknown_requirements_do_not_claim_success():
    assert evidence_requirement_coverage({"x": []}, [])["coverage"] is None



@pytest.mark.parametrize("kwargs", [
    {"k": 1.5},
    {"k": True},
    {"limit": 1.5},
    {"limit": False},
    {"weights": {"fts": float("nan")}},
    {"weights": {"fts": float("inf")}},
    {"weights": {"fts": True}},
])
def test_rrf_rejects_non_finite_or_non_integer_parameters(kwargs):
    with pytest.raises(ValueError):
        reciprocal_rank_fusion({"fts": ["a"]}, **kwargs)
