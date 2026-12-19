import json

from project_system.models import Claim, Classification
from project_system.sources import Source
from project_system.store import KnowledgeStore
from project_system.graphiti_projection import (
    build_temporal_projection,
    write_temporal_projection,
)


def make_store(path):
    store = KnowledgeStore(path)
    claim = Claim(
        "A reviewed claim with an explicit source locator",
        Classification.DOCUMENTED,
        claim_id="claim-001",
        created_at="2026-12-20T10:00:00+00:00",
    )
    source = Source(
        "Research source",
        url="https://example.org/research",
        source_id="source-001",
        accessed_at="2026-12-20T10:05:00+00:00",
    )
    store.add_claim(claim)
    store.add_source(source)
    return store


def test_projection_preserves_ids_classification_and_locator(tmp_path):
    database = tmp_path / "knowledge.db"
    store = make_store(database)
    store.link_source("claim-001", "source-001", "supports", "chapter 4, section 2")

    result = build_temporal_projection(database)

    assert result["authority"] == "project_system_sqlite"
    assert result["graph_backend"] == "not_connected"
    assert result["claims"][0]["id"] == "claim-001"
    assert result["claims"][0]["classification"] == "documented"
    assert result["episodes"][0]["source_locator"] == "chapter 4, section 2"
    assert result["episodes"][0]["relationship"] == "supports"
    assert result["episodes"][0]["valid_from"] is None
    assert result["episodes"][0]["temporal_status"] == "validity_not_established"


def test_projection_rejects_unlocated_evidence_links(tmp_path):
    database = tmp_path / "knowledge.db"
    store = make_store(database)
    store.link_source("claim-001", "source-001", "supports")

    result = build_temporal_projection(database)

    assert result["episodes"] == []
    assert result["sources"] == []
    assert result["rejected_links"] == [{
        "claim_id": "claim-001",
        "source_id": "source-001",
        "relationship": "supports",
        "reason": "missing_source_locator",
    }]


def test_projection_reports_unlinked_claims(tmp_path):
    database = tmp_path / "knowledge.db"
    store = KnowledgeStore(database)
    store.add_claim(Claim("No source yet", Classification.UNKNOWN, claim_id="orphan"))

    result = build_temporal_projection(database)

    assert result["unlinked_claim_ids"] == ["orphan"]
    assert result["summary"]["episode_count"] == 0


def test_projection_json_is_deterministic_and_portable(tmp_path):
    database = tmp_path / "knowledge.db"
    output = tmp_path / "exports" / "graphiti-projection.json"
    store = make_store(database)
    store.link_source("claim-001", "source-001", "supports", "p. 12")

    first = write_temporal_projection(database, output)
    first_bytes = output.read_bytes()
    second = write_temporal_projection(database, output)

    assert first == second
    assert output.read_bytes() == first_bytes
    assert json.loads(output.read_text())["projection_version"] == 1
