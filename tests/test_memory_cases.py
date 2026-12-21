import json
from pathlib import Path

import pytest

from tools.validate_memory_cases import load_cases, validate_case


FIXTURE = Path(__file__).parent / "fixtures" / "memory_temporal_cases.jsonl"


def test_committed_memory_fixture_is_valid():
    cases = load_cases(FIXTURE)
    assert len(cases) == 8
    assert {case["split"] for case in cases} == {"development", "held_out"}
    assert sum(case["should_abstain"] for case in cases) == 1


def test_case_rejects_required_episode_not_in_manifest():
    case = {
        "task_id": "bad",
        "category": "recall",
        "split": "development",
        "question": "What happened?",
        "expected": "unknown",
        "should_abstain": False,
        "episodes": [{"episode_id": "e1", "turn": 1, "text": "A fact."}],
        "required_episode_ids": ["missing"],
    }
    with pytest.raises(ValueError, match="not in episodes"):
        validate_case(case)


def test_case_rejects_duplicate_episode_ids():
    case = {
        "task_id": "bad",
        "category": "recall",
        "split": "development",
        "question": "What happened?",
        "expected": "unknown",
        "should_abstain": False,
        "episodes": [
            {"episode_id": "e1", "turn": 1, "text": "A fact."},
            {"episode_id": "e1", "turn": 2, "text": "Another fact."},
        ],
        "required_episode_ids": [],
    }
    with pytest.raises(ValueError, match="duplicate episode_id"):
        validate_case(case)


def test_manifest_rejects_duplicate_task_ids(tmp_path):
    case = {
        "task_id": "same",
        "category": "recall",
        "split": "development",
        "question": "What happened?",
        "expected": "unknown",
        "should_abstain": True,
        "episodes": [],
        "required_episode_ids": [],
    }
    path = tmp_path / "cases.jsonl"
    path.write_text(json.dumps(case) + "\n" + json.dumps(case) + "\n")
    with pytest.raises(ValueError, match="duplicate task_id"):
        load_cases(path)


def test_manifest_rejects_invalid_split():
    case = {
        "task_id": "bad",
        "category": "recall",
        "split": "test",
        "question": "What happened?",
        "expected": "unknown",
        "should_abstain": True,
        "episodes": [],
        "required_episode_ids": [],
    }
    with pytest.raises(ValueError, match="split must be"):
        validate_case(case)



def test_case_rejects_unordered_episode_turns():
    case = {
        "task_id": "bad",
        "category": "temporal",
        "split": "development",
        "question": "What happened first?",
        "expected": "The first event.",
        "should_abstain": False,
        "episodes": [
            {"episode_id": "later", "turn": 3, "text": "Later event."},
            {"episode_id": "earlier", "turn": 1, "text": "Earlier event."},
        ],
        "required_episode_ids": ["earlier"],
    }
    with pytest.raises(ValueError, match="chronologically"):
        validate_case(case)
