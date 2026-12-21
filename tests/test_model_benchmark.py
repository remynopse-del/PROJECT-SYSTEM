from project_system.model_benchmark import load_cases, run_benchmark, score_response


def test_score_response_checks_expected_any_as_alternatives():
    passed, issues = score_response(
        {"expected_any": ["evidence", "source"], "forbidden_any": ["guaranteed"]},
        "The evidence is limited.",
    )
    assert passed
    assert issues == []


def test_score_response_checks_expected_all_and_forbidden_phrases():
    passed, issues = score_response(
        {"expected_all": ["source", "limited"], "forbidden_any": ["certain"]},
        "This source is certain.",
    )
    assert not passed
    assert len(issues) == 2


def test_load_cases_rejects_invalid_case(tmp_path):
    path = tmp_path / "cases.jsonl"
    path.write_text('{"id":"missing-prompt"}\n', encoding="utf-8")
    try:
        load_cases(path)
    except ValueError as exc:
        assert "id and prompt" in str(exc)
    else:
        raise AssertionError("Expected invalid case to fail")


def test_run_benchmark_reports_per_case_results():
    class FakeModel:
        def generate(self, *, system, prompt):
            return "A source supports this limited answer."

    report = run_benchmark(
        FakeModel(),
        [{"id": "one", "prompt": "question", "expected_any": ["source", "evidence"]}],
    )
    assert report["cases"] == 1
    assert report["passed"] == 1
    assert report["pass_rate"] == 1.0
