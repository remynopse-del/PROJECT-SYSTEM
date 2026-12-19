import pytest
from project_system.llm import CallableChatModel, ModelConfig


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
