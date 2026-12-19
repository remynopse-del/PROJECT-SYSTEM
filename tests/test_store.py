from project_system.models import Claim, Classification
from project_system.store import KnowledgeStore


def test_store_round_trip(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    claim = Claim("A claim with traceable status", Classification.DOCUMENTED,
                  confidence=0.7, rationale="Example test rationale")
    store.add_claim(claim)
    records = store.list_claims()
    assert len(records) == 1
    assert records[0]["claim_id"] == claim.claim_id
    assert records[0]["classification"] == "documented"
    assert records[0]["confidence"] == 0.7


def test_store_initialisation_is_repeatable(tmp_path):
    path = tmp_path / "knowledge.db"
    KnowledgeStore(path)
    KnowledgeStore(path)
