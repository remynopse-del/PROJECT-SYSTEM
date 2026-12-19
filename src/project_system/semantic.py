"""Optional local dense retrieval backed by a pluggable sentence encoder.

The module has no mandatory ML dependency. A SentenceTransformer model can be
loaded from a local path for offline use; tests and other runtimes can inject an
encoder implementing encode.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
import sqlite3
import struct
from collections.abc import Sequence
from typing import Any


DEFAULT_MODEL_ID = "BAAI/bge-small-en-v1.5"
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


def _as_vector(raw: Any) -> list[float]:
    if hasattr(raw, "tolist"):
        raw = raw.tolist()
    if not isinstance(raw, (list, tuple)) or not raw:
        raise ValueError("Encoder must return a non-empty vector")
    if isinstance(raw[0], (list, tuple)):
        raise ValueError("Expected one embedding vector, received a batch")
    vector = [float(value) for value in raw]
    if any(not math.isfinite(value) for value in vector):
        raise ValueError("Embedding contains a non-finite value")
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        raise ValueError("Embedding vector cannot be zero")
    return [value / norm for value in vector]


def _pack(vector: Sequence[float]) -> bytes:
    return struct.pack(f"<{len(vector)}f", *vector)


def _unpack(blob: bytes, dimension: int) -> list[float]:
    if len(blob) != dimension * 4:
        raise ValueError("Stored embedding has an invalid byte length")
    return list(struct.unpack(f"<{dimension}f", blob))


class LocalSemanticClaimRetriever:
    """Cache normalised claim embeddings in the store's SQLite database."""

    def __init__(
        self,
        store: Any,
        encoder: Any,
        *,
        model_id: str = DEFAULT_MODEL_ID,
        query_instruction: str = QUERY_INSTRUCTION,
    ):
        if not getattr(store, "database", None):
            raise ValueError("Store must expose its SQLite database path")
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("model_id cannot be empty")
        self.store = store
        self.encoder = encoder
        self.model_id = model_id
        self.query_instruction = query_instruction
        self._initialise()

    @classmethod
    def from_sentence_transformers(
        cls,
        store: Any,
        model_path: str | Path,
        *,
        model_id: str | None = None,
        device: str = "cpu",
    ) -> "LocalSemanticClaimRetriever":
        """Load an already-downloaded model path; no model is bundled."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError(
                "Install the optional semantic extra: pip install project-system[semantic]"
            ) from exc
        path = str(model_path)
        model = SentenceTransformer(path, device=device)
        return cls(store, model, model_id=model_id or path)

    def _initialise(self) -> None:
        with sqlite3.connect(self.store.database) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS claim_embeddings (
                    model_id TEXT NOT NULL,
                    claim_id TEXT NOT NULL,
                    content_hash TEXT NOT NULL,
                    dimension INTEGER NOT NULL,
                    vector BLOB NOT NULL,
                    PRIMARY KEY (model_id, claim_id)
                )
            """)
            db.execute("""
                CREATE INDEX IF NOT EXISTS idx_claim_embeddings_model
                ON claim_embeddings(model_id)
            """)

    def _encode(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        raw = self.encoder.encode(list(texts), normalize_embeddings=True)
        if hasattr(raw, "tolist"):
            raw = raw.tolist()
        if len(raw) != len(texts):
            raise ValueError("Encoder returned the wrong number of vectors")
        return [_as_vector(vector) for vector in raw]

    def _refresh(self) -> list[dict[str, Any]]:
        claims = self.store.list_claims()
        current: dict[str, tuple[str, str]] = {}
        for claim in claims:
            claim_id = claim["claim_id"]
            text = claim["text"]
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            current[claim_id] = (text, digest)

        with sqlite3.connect(self.store.database) as db:
            cached = {
                claim_id: (content_hash, dimension)
                for claim_id, content_hash, dimension in db.execute(
                    "SELECT claim_id, content_hash, dimension FROM claim_embeddings WHERE model_id=?",
                    (self.model_id,),
                )
            }
            stale = [
                claim_id for claim_id, (_text, digest) in current.items()
                if claim_id not in cached or cached[claim_id][0] != digest
            ]
            if stale:
                vectors = self._encode([current[claim_id][0] for claim_id in stale])
                for claim_id, vector in zip(stale, vectors):
                    old_dimension = cached.get(claim_id, (None, None))[1]
                    if old_dimension is not None and old_dimension != len(vector):
                        db.execute(
                            "DELETE FROM claim_embeddings WHERE model_id=? AND claim_id=?",
                            (self.model_id, claim_id),
                        )
                    db.execute("""
                        INSERT INTO claim_embeddings
                            (model_id, claim_id, content_hash, dimension, vector)
                        VALUES (?, ?, ?, ?, ?)
                        ON CONFLICT(model_id, claim_id) DO UPDATE SET
                            content_hash=excluded.content_hash,
                            dimension=excluded.dimension,
                            vector=excluded.vector
                    """, (
                        self.model_id, claim_id, current[claim_id][1],
                        len(vector), _pack(vector),
                    ))
        return claims

    def __call__(self, query: str, limit: int) -> list[str]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Semantic query cannot be empty")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")
        claims = self._refresh()
        if not claims:
            return []
        query_vector = self._encode([self.query_instruction + query])[0]
        scores: list[tuple[str, float]] = []
        with sqlite3.connect(self.store.database) as db:
            rows = db.execute("""
                SELECT claim_id, dimension, vector FROM claim_embeddings
                WHERE model_id=?
            """, (self.model_id,)).fetchall()
        active_ids = {claim["claim_id"] for claim in claims}
        for claim_id, dimension, blob in rows:
            if claim_id not in active_ids:
                continue
            vector = _unpack(blob, dimension)
            if len(vector) != len(query_vector):
                continue
            score = sum(left * right for left, right in zip(query_vector, vector))
            scores.append((claim_id, score))
        scores.sort(key=lambda item: (-item[1], item[0]))
        return [claim_id for claim_id, _score in scores[:limit]]
