import pytest
from project_system.llm import (
    CallableChatModel, FallbackChatModel, ModelConfig,
)


def test_callable_adapter_returns_text():
    model = CallableChatModel(lambda system, prompt: "answer")
    assert model.generate(system="s", prompt="p") == "answer"


def test_callable_adapter_rejects_empty_output():
    model = CallableChatModel(lambda system, prompt: " ")
    with pytest.raises(ValueError):
        model.generate(system="s", prompt="p")


def test_config_rejects_secret_as_env_name():
    with pytest.raises(ValueError):
        ModelConfig("provider", "model", api_key_env="sk-secret")


def test_fallback_uses_next_provider_after_transient_failure():
    primary = CallableChatModel(lambda system, prompt: (_ for _ in ()).throw(OSError("offline")))
    backup = CallableChatModel(lambda system, prompt: "backup answer")
    model = FallbackChatModel([primary, backup])
    assert model.generate(system="s", prompt="p") == "backup answer"


def test_fallback_does_not_hide_invalid_provider_response():
    primary = CallableChatModel(lambda system, prompt: " ")
    backup = CallableChatModel(lambda system, prompt: "backup answer")
    model = FallbackChatModel([primary, backup])
    with pytest.raises(ValueError, match="empty"):
        model.generate(system="s", prompt="p")


def test_fallback_reports_when_all_providers_are_unavailable():
    primary = CallableChatModel(lambda system, prompt: (_ for _ in ()).throw(OSError("secret host detail")))
    backup = CallableChatModel(lambda system, prompt: (_ for _ in ()).throw(TimeoutError("secret timeout detail")))
    model = FallbackChatModel([primary, backup])
    with pytest.raises(RuntimeError, match="All 2 configured") as exc:
        model.generate(system="s", prompt="p")
    assert "secret host detail" not in str(exc.value)


def test_fallback_requires_at_least_one_provider():
    with pytest.raises(ValueError, match="At least one model"):
        FallbackChatModel([])
