"""Small deterministic retrieval and citation-quality metrics."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable, Sequence


@dataclass(frozen=True, slots=True)
class RetrievalMetrics:
    recall_at_k: float
    citation_precision: float
    retrieved: int
    expected: int


def evaluate_retrieval(expected_source_ids: Iterable[str],
                       retrieved_source_ids: Sequence[str],
                       cited_source_ids: Sequence[str] = ()) -> RetrievalMetrics:
    expected = set(expected_source_ids)
    retrieved = list(retrieved_source_ids)
    cited = list(cited_source_ids)
    if len(retrieved) != len(set(retrieved)):
        raise ValueError("Retrieved source IDs must be unique")
    if len(cited) != len(set(cited)):
        raise ValueError("Cited source IDs must be unique")
    recall = (len(expected.intersection(retrieved)) / len(expected)) if expected else 1.0
    precision = (len(set(cited).intersection(set(retrieved))) / len(cited)) if cited else 1.0
    return RetrievalMetrics(recall, precision, len(retrieved), len(expected))
