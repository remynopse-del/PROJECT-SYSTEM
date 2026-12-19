from project_system.models import Claim
from project_system.sources import Source
from project_system.store import KnowledgeStore


def test_same_origin_is_not_counted_as_independent_support(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    claim = Claim("A reported event")
    first = Source("Original report", url="https://example.org/original", origin_id="report-42")
    repost = Source("Secondary article repeating report", url="https://example.net/repost", origin_id="report-42")
    independent = Source("Independent observation", url="https://example.edu/observation", origin_id="observation-9")
    for source in (first, repost, independent):
        store.add_source(source)
        store.link_source(claim.claim_id, source.source_id, "supports")
    store.add_claim(claim)
    summary = store.evidence_summary_for_claim(claim.claim_id)
    assert summary["supporting_source_count"] == 3
    assert summary["independent_support_count"] == 2


def test_conflicting_sources_are_counted_separately(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    claim = Claim("A disputed explanation")
    supporting = Source("Support", url="https://example.org/support")
    contradicting = Source("Contrary", url="https://example.org/contrary")
    store.add_claim(claim)
    store.add_source(supporting)
    store.add_source(contradicting)
    store.link_source(claim.claim_id, supporting.source_id, "supports")
    store.link_source(claim.claim_id, contradicting.source_id, "contradicts")
    summary = store.evidence_summary_for_claim(claim.claim_id)
    assert summary["independent_support_count"] == 1
    assert summary["contradicting_source_count"] == 1
