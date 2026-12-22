import sqlite3

import pytest

from project_system.models import Claim, Classification
from project_system.projection import reviewed_projection
from project_system.sources import Source
from project_system.store import KnowledgeStore


def test_projection_exports_only_human_approved_claims_with_all_relationships(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    approved = Claim(
        "A carefully scoped research claim",
        Classification.DISPUTED,
        confidence=0.55,
        rationale="Conflicting primary reports remain.",
    )
    pending = Claim("An unreviewed candidate", Classification.HYPOTHESIS)
    store.add_claim(approved)
    store.add_claim(pending)

    support = Source(
        title="Primary report",
        url="https://example.org/report",
        publisher="Example Institute",
        provider="example",
        external_id="report-1",
        origin_id="chain-1",
    )
    contradiction = Source(
        title="Independent counter-report",
        url="https://example.net/counter",
        publisher="Example Review",
        provider="example",
        external_id="report-2",
        origin_id="chain-2",
    )
    context = Source(
        title="Background context",
        url="https://example.com/context",
        publisher="Example Archive",
        provider="example",
        external_id="context-3",
        origin_id="chain-3",
    )
    assert store.add_source(support)
    assert store.add_source(contradiction)
    assert store.add_source(context)
    store.link_source(approved.claim_id, support.source_id, "supports", "p. 4, section 2")
    store.link_source(approved.claim_id, contradiction.source_id, "contradicts", "table 1")
    store.link_source(approved.claim_id, context.source_id, "context", "introduction")
    store.set_claim_review(approved.claim_id, "approved", "human-reviewer")

    payload = reviewed_projection(store)
    assert payload["schema_version"] == 1
    assert [item["claim_id"] for item in payload["items"]] == [approved.claim_id]
    exported = payload["items"][0]
    assert exported["classification"] == "disputed"
    assert exported["review_status"] == "approved"
    assert exported["reviewed_by"] == "human-reviewer"
    assert {source["relationship"] for source in exported["sources"]} == {
        "supports", "contradicts", "context"
    }
    assert next(s for s in exported["sources"] if s["relationship"] == "supports")["locator"] == "p. 4, section 2"
    assert all("text_content" not in source for source in exported["sources"])


def test_claim_cannot_be_approved_without_a_source_link(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    claim = Claim("Unreferenced claim")
    store.add_claim(claim)
    with pytest.raises(ValueError, match="at least one linked source"):
        store.set_claim_review(claim.claim_id, "approved", "reviewer")


def test_review_status_migration_preserves_existing_claims(tmp_path):
    path = tmp_path / "legacy.db"
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE claims (
            claim_id TEXT PRIMARY KEY, text TEXT NOT NULL,
            classification TEXT NOT NULL, confidence REAL,
            rationale TEXT NOT NULL, created_at TEXT NOT NULL)""")
        db.execute(
            "INSERT INTO claims VALUES (?, ?, ?, ?, ?, ?)",
            ("legacy-1", "Legacy record", "unknown", None, "", "2026-01-01T00:00:00Z"),
        )

    store = KnowledgeStore(path)
    record = next(item for item in store.list_claims() if item["claim_id"] == "legacy-1")
    assert record["review_status"] == "pending"
    assert record["reviewed_at"] is None
    assert record["reviewed_by"] is None


def test_new_provenance_invalidates_previous_approval(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    claim = Claim("A claim whose evidence can change")
    store.add_claim(claim)
    first = Source(title="First source", url="https://example.org/first")
    second = Source(title="Second source", url="https://example.net/second")
    store.add_source(first)
    store.add_source(second)
    store.link_source(claim.claim_id, first.source_id, "supports", "section 1")
    store.set_claim_review(claim.claim_id, "approved", "reviewer")
    assert reviewed_projection(store)["items"]

    store.link_source(claim.claim_id, second.source_id, "contradicts", "section 8")
    record = next(item for item in store.list_claims() if item["claim_id"] == claim.claim_id)
    assert record["review_status"] == "pending"
    assert record["reviewed_at"] is None
    assert record["reviewed_by"] is None
    assert reviewed_projection(store)["items"] == []
