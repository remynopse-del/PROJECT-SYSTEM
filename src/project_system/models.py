"""Core data models and validation for evidence-aware claims."""
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


class Classification(str, Enum):
    VERIFIED = "verified"
    DOCUMENTED = "documented"
    SCIENTIFIC_THEORY = "scientific_theory"
    HYPOTHESIS = "hypothesis"
    ANECDOTAL = "anecdotal"
    DISPUTED = "disputed"
    FICTIONAL = "fictional"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class Claim:
    text: str
    classification: Classification = Classification.UNKNOWN
    claim_id: str = ""
    confidence: float | None = None
    rationale: str = ""
    created_at: str = ""

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("Claim text cannot be empty")
        if self.confidence is not None and not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        if not self.claim_id:
            object.__setattr__(self, "claim_id", str(uuid4()))
        if not self.created_at:
            object.__setattr__(
                self, "created_at", datetime.now(timezone.utc).isoformat()
            )
