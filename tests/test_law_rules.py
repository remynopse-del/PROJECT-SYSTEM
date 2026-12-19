import json
import pytest

from project_system.law_rules import (
    LawRuleRecord, RuleClassification, load_rule_records,
)


def make_rule(**kwargs):
    values = dict(
        rule_id="LAW-001", title="Verified rule",
        summary="Concise paraphrase of a verified rule.",
        classification=RuleClassification.LAW_VERIFIED,
        source_id="LAW-DUNGEON", source_revision="abc123",
        locator="codex/section-2", reviewed=True, approved=True,
    )
    values.update(kwargs)
    return LawRuleRecord(**values)


def test_reviewed_approved_law_rule_can_activate():
    assert make_rule().activation_allowed
    assert make_rule().activation_reason() == "allowed: reviewed and approved"


@pytest.mark.parametrize("classification", [
    RuleClassification.BOOK_CANON,
    RuleClassification.INFERENCE,
    RuleClassification.UNVERIFIED,
])
def test_reference_only_classes_never_activate(classification):
    record = make_rule(classification=classification)
    assert not record.activation_allowed


def test_unreviewed_or_unapproved_rule_fails_closed():
    assert not make_rule(reviewed=False, approved=False).activation_allowed
    assert not make_rule(approved=False).activation_allowed


def test_conflict_blocks_even_approved_rule():
    record = make_rule(unresolved_conflict=True)
    assert not record.activation_allowed
    assert "conflict" in record.activation_reason()


def test_approval_requires_review():
    with pytest.raises(ValueError):
        make_rule(reviewed=False, approved=True)


def test_json_import_preserves_provenance_and_dependencies():
    payload = json.dumps([{
        "rule_id": "LAW-002", "title": "Prerequisite",
        "summary": "Requires another verified rule.",
        "classification": "law_verified", "source_id": "LAW-DUNGEON",
        "source_revision": "deadbeef", "locator": "codex/section-3",
        "reviewed": True, "approved": True,
        "dependencies": ["LAW-001"], "exceptions": ["exception-A"],
    }])
    record = load_rule_records(payload)[0]
    assert record.dependencies == ("LAW-001",)
    assert record.exceptions == ("exception-A",)
    assert record.to_dict()["source_revision"] == "deadbeef"


def test_unknown_classification_is_rejected():
    payload = json.dumps([{
        "rule_id": "X", "title": "X", "summary": "X",
        "classification": "probably_true", "source_id": "X",
        "source_revision": "1", "locator": "section",
    }])
    with pytest.raises(ValueError):
        load_rule_records(payload)


def test_raw_text_is_not_a_required_or_persisted_field():
    record = make_rule()
    assert "raw_text" not in record.to_dict()
