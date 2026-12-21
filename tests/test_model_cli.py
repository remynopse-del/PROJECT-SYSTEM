import pytest

from project_system import model_cli


def test_model_test_requires_model_name(monkeypatch):
    monkeypatch.delenv("PROJECT_SYSTEM_MODEL", raising=False)
    with pytest.raises(SystemExit) as exc:
        model_cli.main([])
    assert exc.value.code == 2


def test_model_test_uses_local_ollama_defaults(monkeypatch, capsys):
    monkeypatch.setenv("PROJECT_SYSTEM_MODEL", "gemma4:e2b")
    monkeypatch.delenv("PROJECT_SYSTEM_ENDPOINT", raising=False)
    monkeypatch.delenv("PROJECT_SYSTEM_API_KEY_ENV", raising=False)
    captured = {}

    class FakeModel:
        def __init__(self, **kwargs):
            captured.update(kwargs)

        def generate(self, *, system, prompt):
            captured.update(system=system, prompt=prompt)
            return "local model connection successful"

    monkeypatch.setattr(model_cli, "OpenAICompatibleChatModel", FakeModel)
    assert model_cli.main([]) == 0
    assert captured["model"] == "gemma4:e2b"
    assert captured["endpoint"] == "http://localhost:11434/v1"
    assert captured["api_key_env"] is None
    assert "local model connection successful" in capsys.readouterr().out


def test_model_test_supports_custom_endpoint_and_prompt(monkeypatch):
    monkeypatch.setenv("PROJECT_SYSTEM_MODEL", "test-model")
    monkeypatch.setenv("PROJECT_SYSTEM_ENDPOINT", "https://models.example.test/v1")
    monkeypatch.setenv("PROJECT_SYSTEM_API_KEY_ENV", "MODEL_API_KEY")
    captured = {}

    class FakeModel:
        def __init__(self, **kwargs):
            captured.update(kwargs)

        def generate(self, *, system, prompt):
            captured["prompt"] = prompt
            return "ok"

    monkeypatch.setattr(model_cli, "OpenAICompatibleChatModel", FakeModel)
    assert model_cli.main(["--prompt", "ping"]) == 0
    assert captured["endpoint"] == "https://models.example.test/v1"
    assert captured["api_key_env"] == "MODEL_API_KEY"
    assert captured["prompt"] == "ping"
