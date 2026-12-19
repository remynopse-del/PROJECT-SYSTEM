import pytest

from project_system.semantic import LocalSemanticClaimRetriever


class FakeStore:
    def __init__(self, database, rows):
        self.database = str(database)
        self.rows = rows

    def list_claims(self):
        return self.rows


class FakeEncoder:
    def __init__(self):
        self.calls = []

    def encode(self, texts, normalize_embeddings=True):
        self.calls.append(list(texts))
        vectors = []
        for text in texts:
            lowered = text.lower()
            if "weather" in lowered or "sunny" in lowered:
                vectors.append([1.0, 0.0, 0.0])
            elif "combat" in lowered or "sword" in lowered:
                vectors.append([0.0, 1.0, 0.0])
            else:
                vectors.append([0.0, 0.0, 1.0])
        return vectors


def test_semantic_retriever_ranks_related_claims_and_caches(tmp_path):
    store = FakeStore(tmp_path / "knowledge.db", [
        {"claim_id": "weather", "text": "sunny weather"},
        {"claim_id": "combat", "text": "sword combat"},
    ])
    encoder = FakeEncoder()
    retriever = LocalSemanticClaimRetriever(store, encoder, model_id="test-model")

    assert retriever("weather forecast", 2)[0] == "weather"
    first_call_count = len(encoder.calls)
    assert retriever("weather forecast", 2)[0] == "weather"
    assert len(encoder.calls) == first_call_count + 1


def test_semantic_retriever_reembeds_changed_claim_text(tmp_path):
    store = FakeStore(tmp_path / "knowledge.db", [
        {"claim_id": "item", "text": "sunny weather"},
    ])
    encoder = FakeEncoder()
    retriever = LocalSemanticClaimRetriever(store, encoder, model_id="test-model")
    retriever("weather", 1)
    before = len(encoder.calls)
    store.rows[0]["text"] = "sword combat"
    assert retriever("combat", 1) == ["item"]
    assert len(encoder.calls) == before + 2


def test_semantic_retriever_validates_query_and_limit(tmp_path):
    store = FakeStore(tmp_path / "knowledge.db", [])
    retriever = LocalSemanticClaimRetriever(store, FakeEncoder())
    with pytest.raises(ValueError):
        retriever("", 1)
    with pytest.raises(ValueError):
        retriever("query", 0)


def test_semantic_retriever_rejects_bad_encoder_vectors(tmp_path):
    class BadEncoder:
        def encode(self, texts, normalize_embeddings=True):
            return [[0.0, 0.0] for _ in texts]

    store = FakeStore(tmp_path / "knowledge.db", [
        {"claim_id": "item", "text": "one claim"},
    ])
    retriever = LocalSemanticClaimRetriever(store, BadEncoder())
    with pytest.raises(ValueError, match="zero"):
        retriever("query", 1)
