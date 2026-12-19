import pytest
from project_system.models import Claim, Classification
from project_system.review import inspect_claim


def test_verified_claim_needs_independent_review():
    findings = inspect_claim(Claim("Claim", Classification.VERIFIED))
    assert "verified_without_independent_review" in {f.code for f in findings}


def test_contradictions_are_flagged_without_resolving_them():
    findings = inspect_claim(Claim("Claim"), supporting_sources=1,
                             contradicting_sources=2)
    assert "contradictory_evidence" in {f.code for f in findings}


def test_documented_claim_gets_scope_reminder():
    findings = inspect_claim(Claim("A report exists", Classification.DOCUMENTED),
                             supporting_sources=1)
    assert "documented_scope_check" in {f.code for f in findings}


def test_negative_source_counts_rejected():
    with pytest.raises(ValueError):
        inspect_claim(Claim("Claim"), supporting_sources=-1)
