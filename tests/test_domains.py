import pytest
from project_system.domains import DOMAINS, get_domain


def test_all_five_research_divisions_are_defined():
    assert len(DOMAINS) == 5
    assert "litrpg_systems" in DOMAINS
    assert "unexplained_phenomena" in DOMAINS


def test_domain_contains_scope_and_special_checks():
    domain = get_domain("ai_science")
    assert "continual learning" in domain.scope
    assert domain.special_checks


def test_unknown_domain_is_rejected():
    with pytest.raises(ValueError):
        get_domain("not-a-domain")
