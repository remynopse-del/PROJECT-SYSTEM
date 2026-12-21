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


def test_load_cases_rejects_duplicate_ids_and_non_string_checks(tmp_path):
    path = tmp_path / "cases.jsonl"
    path.write_text(
        '{"id":"same","prompt":"one"}\n'
        '{"id":"same","prompt":"two"}\n',
        encoding="utf-8",
    )
    try:
        load_cases(path)
    except ValueError as exc:
        assert "duplicate case id" in str(exc)
    else:
        raise AssertionError("Expected duplicate ID to fail")

    path.write_text(
        '{"id":"bad-check","prompt":"question","expected_all":[3]}\n',
        encoding="utf-8",
    )
    try:
        load_cases(path)
    except ValueError as exc:
        assert "non-empty strings" in str(exc)
    else:
        raise AssertionError("Expected invalid check phrase to fail")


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


def test_run_benchmark_uses_true_median_and_sanitizes_provider_errors(monkeypatch):
    import project_system.model_benchmark as benchmark

    ticks = iter([0.0, 0.001, 1.0, 1.004, 2.0, 2.002])
    monkeypatch.setattr(benchmark.time, "perf_counter", lambda: next(ticks))

    class FakeModel:
        def generate(self, *, system, prompt):
            if prompt == "fail":
                raise RuntimeError("sensitive provider response with token=secret")
            return "ok"

    report = run_benchmark(
        FakeModel(),
        [
            {"id": "a", "prompt": "pass"},
            {"id": "b", "prompt": "fail"},
            {"id": "c", "prompt": "pass"},
        ],
    )
    assert report["median_latency_ms"] == 2.0
    assert "secret" not in str(report)
    assert report["results"][1]["passed"] is False
