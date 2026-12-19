"""Hybrid claim search that combines the existing SQLite FTS retriever with optional retrievers.

The module deliberately does not provide embeddings: callers may supply a semantic
retriever later, while the dependency-free lexical baseline remains usable offline.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from .retrieval import reciprocal_rank_fusion


Retriever = Callable[[str, int], Sequence[str]]


def hybrid_search_claims(
    store: Any,
    query: str,
    *,
    semantic_retriever: Retriever | None = None,
    limit: int = 20,
    candidate_limit: int = 100,
    weights: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    """Search claims lexically and optionally semantically, then fuse rankings.

    The semantic retriever must return claim IDs, not generated claim text. Every
    returned item is resolved against the store, so missing IDs are never emitted.
    The result includes retrieval provenance and the fused score.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty")
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")
    if not limit <= candidate_limit <= 100:
        raise ValueError("Candidate limit must be between limit and 100")

    lexical_rows = store.search_claims(query, limit=candidate_limit)
    lexical_ids = [row["claim_id"] for row in lexical_rows]
    rankings: dict[str, Sequence[str]] = {"lexical": lexical_ids}
    if semantic_retriever is not None:
        rankings["semantic"] = semantic_retriever(query, candidate_limit)

    fused = reciprocal_rank_fusion(
        rankings, weights=weights, limit=limit
    )
    claims_by_id = {row["claim_id"]: row for row in store.list_claims()}
    provenance = {
        claim_id: [name for name, ranked in rankings.items() if claim_id in ranked]
        for claim_id, _score in fused
    }
    return [
        {
            **claims_by_id[claim_id],
            "retrieval_score": score,
            "retrieved_by": provenance[claim_id],
        }
        for claim_id, score in fused
        if claim_id in claims_by_id
    ]
