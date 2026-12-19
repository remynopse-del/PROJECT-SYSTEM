from project_system.models import Claim, Classification
from project_system.sources import Source
from project_system.store import KnowledgeStore


def test_fts_search_finds_claims(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    store.add_claim(Claim("Continual learning systems update knowledge over time",
                          Classification.HYPOTHESIS))
    store.add_claim(Claim("Ancient pottery is studied by archaeologists"))
    matches = store.search_claims("continual learning")
    assert len(matches) == 1
    assert "Continual learning" in matches[0]["text"]


def test_fts_index_migrates_existing_claims(tmp_path):
    path = tmp_path / "knowledge.db"
    store = KnowledgeStore(path)
    claim = Claim("Existing record before index rebuild")
    store.add_claim(claim)
    # Reinitialisation must be safe and must not duplicate FTS rows.
    store.initialise()
    assert len(store.search_claims("existing record")) == 1


def test_source_registration_is_idempotent(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    source = Source("A metadata record", url="https://example.org/record",
                    provider="crossref", external_id="doi:10/example")
    assert store.add_source(source) is True
    assert store.add_source(source) is False
    assert len(store.list_sources()) == 1


def test_sources_without_urls_have_distinct_stable_ids():
    a = Source("Paper A", publisher="Press A")
    b = Source("Paper B", publisher="Press B")
    assert a.source_id != b.source_id
