from project_system.sources import Source
from project_system.models import Claim
from project_system.store import KnowledgeStore
import pytest


def test_source_identity_is_stable():
    first = Source("Research paper", url="https://example.org/paper")
    second = Source("Renamed title", url="https://example.org/paper")
    assert first.source_id == second.source_id


def test_source_rejects_non_http_url():
    with pytest.raises(ValueError):
        Source("Unsafe scheme", url="javascript:alert(1)")


def test_source_claim_provenance_round_trip(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    claim = Claim("A claim")
    source = Source("Primary source", url="https://example.org/source")
    store.add_claim(claim)
    store.add_source(source)
    store.link_source(claim.claim_id, source.source_id, "supports")
    linked = store.sources_for_claim(claim.claim_id)
    assert len(linked) == 1
    assert linked[0]["relationship"] == "supports"
    assert linked[0]["url"] == "https://example.org/source"


def test_relationship_is_validated(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    with pytest.raises(ValueError):
        store.link_source("missing", "missing", "proves")
