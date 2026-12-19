import pytest
from project_system.models import Claim, Classification


def test_claim_gets_id_and_timestamp():
    claim = Claim("A testable statement", Classification.HYPOTHESIS)
    assert claim.claim_id
    assert claim.created_at


def test_claim_rejects_blank_text():
    with pytest.raises(ValueError):
        Claim("   ")


@pytest.mark.parametrize("confidence", [-0.1, 1.1])
def test_claim_rejects_invalid_confidence(confidence):
    with pytest.raises(ValueError):
        Claim("Claim", confidence=confidence)


def test_claim_accepts_confidence_bounds():
    assert Claim("Low", confidence=0.0).confidence == 0.0
    assert Claim("High", confidence=1.0).confidence == 1.0
