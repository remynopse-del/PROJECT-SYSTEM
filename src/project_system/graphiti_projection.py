"""Evidence-preserving export contract for a future Graphiti adapter.

This module deliberately has no Graphiti dependency. It projects canonical SQLite
claims and source links into a portable JSON document for review before any graph
service is contacted. Missing source locators are rejected, never guessed.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sqlite3
import tempfile
from typing import Any

PROJECTION_VERSION = 1


def build_temporal_projection(database_path: str | Path) -> dict[str, Any]:
    """Build a reviewable temporal-memory projection from the canonical SQLite DB.

    The recorded_at value is when PROJECT-SYSTEM recorded the claim. It is not
    asserted to be the date the claim became true. Validity intervals remain
    unknown until a reviewed source explicitly supplies them.
    """
    path = Path(database_path)
    if not path.is_file():
        raise FileNotFoundError(path)

    with sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        claim_rows = db.execute(
            "SELECT claim_id, text, classification, confidence, rationale, created_at "
            "FROM claims ORDER BY claim_id"
        ).fetchall()
        link_rows = db.execute(
            """SELECT cs.claim_id, cs.source_id, cs.relationship, cs.locator,
                      s.title, s.url, s.publisher, s.published_at, s.accessed_at,
                      s.origin_id
               FROM claim_sources cs JOIN sources s ON s.source_id = cs.source_id
               ORDER BY cs.claim_id, cs.source_id, cs.relationship"""
        ).fetchall()

    claims = {row["claim_id"]: dict(row) for row in claim_rows}
    links_by_claim: dict[str, list[dict[str, Any]]] = {key: [] for key in claims}
    for row in link_rows:
        links_by_claim[row["claim_id"]].append(dict(row))

    claim_nodes = []
    source_nodes: dict[str, dict[str, Any]] = {}
    episodes = []
    rejected_links = []
    unlinked_claim_ids = []

    for claim_id, claim in claims.items():
        claim_nodes.append({
            "id": claim_id,
            "kind": "claim",
            "text": claim["text"],
            "classification": claim["classification"],
            "confidence": claim["confidence"],
            "rationale": claim["rationale"],
            "recorded_at": claim["created_at"],
            "valid_from": None,
            "valid_to": None,
            "temporal_status": "validity_not_established",
        })
        links = links_by_claim[claim_id]
        if not links:
            unlinked_claim_ids.append(claim_id)
        for link in links:
            if not link["locator"].strip():
                rejected_links.append({
                    "claim_id": claim_id,
                    "source_id": link["source_id"],
                    "relationship": link["relationship"],
                    "reason": "missing_source_locator",
                })
                continue
            source_nodes[link["source_id"]] = {
                "id": link["source_id"],
                "kind": "source",
                "title": link["title"],
                "url": link["url"],
                "publisher": link["publisher"],
                "published_at": link["published_at"],
                "accessed_at": link["accessed_at"],
                "origin_id": link["origin_id"],
            }
            episodes.append({
                "id": f"{claim_id}:{link['source_id']}:{link['relationship']}",
                "claim_id": claim_id,
                "source_id": link["source_id"],
                "relationship": link["relationship"],
                "source_locator": link["locator"],
                "recorded_at": claim["created_at"],
                "valid_from": None,
                "valid_to": None,
                "temporal_status": "validity_not_established",
            })

    return {
        "projection_version": PROJECTION_VERSION,
        "authority": "project_system_sqlite",
        "graph_backend": "not_connected",
        "claims": claim_nodes,
        "sources": [source_nodes[key] for key in sorted(source_nodes)],
        "episodes": episodes,
        "rejected_links": rejected_links,
        "unlinked_claim_ids": unlinked_claim_ids,
        "summary": {
            "claim_count": len(claim_nodes),
            "source_count": len(source_nodes),
            "episode_count": len(episodes),
            "rejected_link_count": len(rejected_links),
            "unlinked_claim_count": len(unlinked_claim_ids),
        },
    }


def write_temporal_projection(
    database_path: str | Path, output_path: str | Path
) -> dict[str, Any]:
    """Write a deterministic JSON projection atomically; no network calls occur."""
    projection = build_temporal_projection(database_path)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(projection, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write("\n")
        os.replace(temporary_name, destination)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
    return projection
