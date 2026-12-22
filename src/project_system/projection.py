"""Export human-approved knowledge records for a read-only mobile projection.

Approval means a human has reviewed the record for retrieval eligibility. It does
not mean the claim is scientifically verified or that its linked passages prove it.
Only metadata and provenance are exported; source text is never copied here.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from .store import KnowledgeStore

PROJECTION_SCHEMA_VERSION = 2
MAX_PROJECTION_ITEMS = 50


def reviewed_projection(store: KnowledgeStore) -> dict[str, Any]:
    """Build a consistently ordered, JSON-safe snapshot containing approved claims only."""
    claims = [
        claim for claim in store.list_claims()
        if claim.get("review_status") == "approved"
    ]
    if len(claims) > MAX_PROJECTION_ITEMS:
        raise ValueError(
            f"At most {MAX_PROJECTION_ITEMS} approved claims can be exported in one snapshot"
        )
    items: list[dict[str, Any]] = []
    for claim in claims:
        sources = store.sources_for_claim(claim["claim_id"])
        items.append({
            "claim_id": claim["claim_id"],
            "text": claim["text"],
            "classification": claim["classification"],
            "confidence": claim["confidence"],
            "rationale": claim["rationale"],
            "created_at": claim["created_at"],
            "review_status": claim["review_status"],
            "reviewed_at": claim["reviewed_at"],
            "reviewed_by": claim["reviewed_by"],
            "sources": [
                {
                    "source_id": source["source_id"],
                    "title": source["title"],
                    "url": source["url"],
                    "publisher": source["publisher"],
                    "published_at": source["published_at"],
                    "accessed_at": source["accessed_at"],
                    "access_notes": source["access_notes"],
                    "provider": source["provider"],
                    "external_id": source["external_id"],
                    "origin_id": source["origin_id"],
                    "relationship": source["relationship"],
                    "locator": source["locator"],
                    "reviewed_assessment": source["reviewed_assessment"],
                    "review_rationale": source["review_rationale"],
                    "source_reviewed_at": source["source_reviewed_at"],
                    "source_reviewed_by": source["source_reviewed_by"],
                }
                for source in sources
            ],
        })
    return {
        "schema_version": PROJECTION_SCHEMA_VERSION,
        "snapshot_id": str(uuid4()),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }
