"""Transparent pre-review checks; never auto-certifies factual truth."""
from dataclasses import dataclass
from .models import Claim, Classification


@dataclass(frozen=True, slots=True)
class ReviewFinding:
    code: str
    severity: str
    message: str


def inspect_claim(claim: Claim, supporting_sources: int = 0,
                  contradicting_sources: int = 0,
                  independently_verified: bool = False) -> list[ReviewFinding]:
    """Return review prompts, not a truth score or automatic classification."""
    findings: list[ReviewFinding] = []
    if supporting_sources < 0 or contradicting_sources < 0:
        raise ValueError("Source counts cannot be negative")
    if claim.classification == Classification.VERIFIED and not independently_verified:
        findings.append(ReviewFinding(
            "verified_without_independent_review", "high",
            "The verified label requires documented independent corroboration and human review."
        ))
    if supporting_sources == 0:
        findings.append(ReviewFinding(
            "no_supporting_sources", "high",
            "No supporting source is linked; keep the claim unverified."
        ))
    if contradicting_sources:
        findings.append(ReviewFinding(
            "contradictory_evidence", "medium",
            f"{contradicting_sources} contradicting source link(s) require examination."
        ))
    if claim.classification == Classification.DOCUMENTED:
        findings.append(ReviewFinding(
            "documented_scope_check", "low",
            "Confirm the wording says what the source documents, not that its explanation is proven."
        ))
    if claim.classification == Classification.FICTIONAL:
        findings.append(ReviewFinding(
            "fiction_reality_boundary", "low",
            "Keep this record in the fictional domain; do not promote it as real-world evidence."
        ))
    if claim.confidence is not None and claim.confidence > 0.8 and supporting_sources < 2:
        findings.append(ReviewFinding(
            "high_confidence_low_support", "medium",
            "High confidence with fewer than two supporting sources needs a written rationale."
        ))
    return findings
