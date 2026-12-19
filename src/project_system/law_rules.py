"""Evidence-gated import and activation of LAW/game rules.

This module stores concise rule records and provenance, never source-corpus text.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from typing import Any


class RuleClassification(str, Enum):
    LAW_VERIFIED = "law_verified"
    BOOK_CANON = "book_canon"
    INFERENCE = "inference"
    GAME_DESIGN = "game_design"
    UNVERIFIED = "unverified"


@dataclass(frozen=True, slots=True)
class LawRuleRecord:
    rule_id: str
    title: str
    summary: str
    classification: RuleClassification
    source_id: str
    source_revision: str
    locator: str
    reviewed: bool = False
    approved: bool = False
    unresolved_conflict: bool = False
    dependencies: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        required = (self.rule_id, self.title, self.summary, self.source_id,
                    self.source_revision, self.locator)
        if any(not value.strip() for value in required):
            raise ValueError("Rule identity, summary, source revision, and locator are required")
        if not isinstance(self.classification, RuleClassification):
            raise ValueError("Rule classification must be an explicit RuleClassification")
        if self.approved and not self.reviewed:
            raise ValueError("A rule cannot be approved before review")

    @property
    def activation_allowed(self) -> bool:
        """Only reviewed, approved, conflict-free LAW rules or game design can run."""
        return (
            self.classification in {
                RuleClassification.LAW_VERIFIED,
                RuleClassification.GAME_DESIGN,
            }
            and self.reviewed
            and self.approved
            and not self.unresolved_conflict
        )

    def activation_reason(self) -> str:
        if self.unresolved_conflict:
            return "blocked: unresolved source conflict"
        if self.classification == RuleClassification.UNVERIFIED:
            return "blocked: source is unverified"
        if self.classification in {
            RuleClassification.BOOK_CANON,
            RuleClassification.INFERENCE,
        }:
            return f"blocked: {self.classification.value} is reference-only"
        if not self.reviewed:
            return "blocked: human review is required"
        if not self.approved:
            return "blocked: explicit approval is required"
        return "allowed: reviewed and approved"

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "title": self.title,
            "summary": self.summary,
            "classification": self.classification.value,
            "source_id": self.source_id,
            "source_revision": self.source_revision,
            "locator": self.locator,
            "reviewed": self.reviewed,
            "approved": self.approved,
            "unresolved_conflict": self.unresolved_conflict,
            "dependencies": list(self.dependencies),
            "exceptions": list(self.exceptions),
        }


def load_rule_records(payload: str) -> tuple[LawRuleRecord, ...]:
    """Load validated JSON records; reject malformed or unknown classifications."""
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ValueError("Rule import must be valid JSON") from exc
    if not isinstance(data, list):
        raise ValueError("Rule import must be a JSON array")
    records = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Each rule record must be an object")
        try:
            records.append(LawRuleRecord(
                rule_id=str(item["rule_id"]),
                title=str(item["title"]),
                summary=str(item["summary"]),
                classification=RuleClassification(item["classification"]),
                source_id=str(item["source_id"]),
                source_revision=str(item["source_revision"]),
                locator=str(item["locator"]),
                reviewed=bool(item.get("reviewed", False)),
                approved=bool(item.get("approved", False)),
                unresolved_conflict=bool(item.get("unresolved_conflict", False)),
                dependencies=tuple(item.get("dependencies", ())),
                exceptions=tuple(item.get("exceptions", ())),
            ))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Rule record is incomplete or invalid") from exc
    return tuple(records)
