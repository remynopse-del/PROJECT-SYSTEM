import json

import pytest

from project_system.models import Claim
from project_system.sources import Source
from project_system.store import KnowledgeStore
from project_system import sync as sync_module


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return None

    def read(self):
        return self.payload


def test_sync_sends_complete_snapshot_with_server_token_only_in_header(tmp_path, monkeypatch):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    claim = Claim("Reviewed claim for mobile retrieval")
    store.add_claim(claim)
    source = Source(title="Source", url="https://example.org/source")
    store.add_source(source)
    store.link_source(claim.claim_id, source.source_id, "supports", "section 3")
    store.review_source_link(claim.claim_id, source.source_id, "supports", "supports", "Inspected section directly supports the claim.", "reviewer")
    store.set_claim_review(claim.claim_id, "approved", "reviewer")

    captured = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["authorization"] = request.get_header("Authorization")
        captured["timeout"] = timeout
        captured["body"] = json.loads(request.data.decode("utf-8"))
        return FakeResponse(json.dumps({"active": True, "received": 1}).encode("utf-8"))

    monkeypatch.setattr(sync_module, "urlopen", fake_urlopen)
    result = sync_module.sync_reviewed_knowledge(
        store, "https://scofox.example", "secret-token"
    )

    assert result["active"] is True
    assert captured["url"] == "https://scofox.example/v1/knowledge/projection/sync"
    assert captured["authorization"] == "Bearer secret-token"
    assert captured["body"]["items"][0]["claim_id"] == claim.claim_id
    assert "secret-token" not in json.dumps(captured["body"])


def test_sync_rejects_insecure_endpoint_before_network_call(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.db")
    with pytest.raises(ValueError, match="HTTPS"):
        sync_module.sync_reviewed_knowledge(store, "http://example.org", "token")
