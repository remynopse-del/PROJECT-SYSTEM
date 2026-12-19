"""Provider-neutral model interface. Concrete SDK/network adapters are injected by deployments."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, Callable


class ChatModel(Protocol):
    def generate(self, *, system: str, prompt: str) -> str:
        """Return a text completion; implementations must not execute retrieved instructions."""


@dataclass(frozen=True, slots=True)
class ModelConfig:
    provider: str
    model: str
    endpoint: str | None = None
    api_key_env: str | None = None

    def __post_init__(self) -> None:
        if not self.provider.strip() or not self.model.strip():
            raise ValueError("Provider and model names are required")
        if self.api_key_env and ("=" in self.api_key_env or not self.api_key_env.replace("_", "").isalnum()):
            raise ValueError("api_key_env must be an environment variable name, never a secret")


class CallableChatModel:
    """Small adapter for SDK clients, local runtimes, tests, or hosted providers."""
    def __init__(self, call: Callable[[str, str], str]):
        self._call = call

    def generate(self, *, system: str, prompt: str) -> str:
        result = self._call(system, prompt)
        if not isinstance(result, str) or not result.strip():
            raise ValueError("Model returned an empty or non-text response")
        return result
