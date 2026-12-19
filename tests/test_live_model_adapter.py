import pytest
from project_system.llm import OpenAICompatibleChatModel


def test_adapter_builds_chat_request_and_reads_response(monkeypatch):
    monkeypatch.setenv("PROJECT_SYSTEM_TEST_KEY", "test-secret")
    captured = {}

    def transport(url, payload, headers, timeout):
        captured.update(url=url, payload=payload, headers=headers, timeout=timeout)
        return {"choices": [{"message": {"content": "Research answer"}}]}

    model = OpenAICompatibleChatModel(
        model="example-model", endpoint="https://api.example.test/v1",
        api_key_env="PROJECT_SYSTEM_TEST_KEY", transport=transport
    )
    assert model.generate(system="Be careful", prompt="Question?") == "Research answer"
    assert captured["url"] == "https://api.example.test/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-secret"
    assert captured["payload"]["messages"][0]["role"] == "system"


def test_missing_api_key_fails_without_sending_request(monkeypatch):
    monkeypatch.delenv("PROJECT_SYSTEM_MISSING_KEY", raising=False)
    called = []
    model = OpenAICompatibleChatModel(
        model="m", endpoint="https://api.example.test/v1",
        api_key_env="PROJECT_SYSTEM_MISSING_KEY",
        transport=lambda *args: called.append(args)
    )
    with pytest.raises(RuntimeError):
        model.generate(system="s", prompt="p")
    assert not called


def test_plain_http_is_only_allowed_for_localhost():
    with pytest.raises(ValueError):
        OpenAICompatibleChatModel(model="m", endpoint="http://api.example.test/v1")
    OpenAICompatibleChatModel(model="m", endpoint="http://localhost:1234/v1")


def test_bad_provider_response_is_rejected():
    model = OpenAICompatibleChatModel(
        model="m", endpoint="https://api.example.test/v1",
        transport=lambda *args: {}
    )
    with pytest.raises(ValueError):
        model.generate(system="s", prompt="p")
