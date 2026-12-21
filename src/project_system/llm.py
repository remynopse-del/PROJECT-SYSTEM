"""Provider-neutral model interface and simple failover composition."""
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


class FallbackChatModel:
    """Try configured providers in order when a provider is temporarily unavailable.

    Only transport/availability and configuration errors trigger failover. Invalid
    requests and malformed provider responses are surfaced rather than hidden.
    """
    def __init__(self, models: list[ChatModel]):
        if not models:
            raise ValueError("At least one model is required")
        self.models = tuple(models)

    def generate(self, *, system: str, prompt: str) -> str:
        last_error: Exception | None = None
        for model in self.models:
            try:
                return model.generate(system=system, prompt=prompt)
            except (OSError, TimeoutError, RuntimeError) as exc:
                last_error = exc
        if last_error is not None:
            raise RuntimeError(
                f"All {len(self.models)} configured model providers are unavailable"
            ) from last_error
        raise RuntimeError("No model provider produced a response")


class OpenAICompatibleChatModel:
    """OpenAI-compatible chat-completions adapter using only the Python standard library.

    Credentials are read from an environment variable at call time and are never
    stored in ModelConfig or written to logs. Inject transport in tests.
    """
    def __init__(self, *, model: str, endpoint: str,
                 api_key_env: str | None = None, timeout: float = 45.0,
                 transport=None):
        from urllib.parse import urlparse
        if not model.strip():
            raise ValueError("Model name is required")
        parsed = urlparse(endpoint)
        local_http = parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
        if parsed.scheme != "https" and not local_http:
            raise ValueError("Endpoint must use HTTPS (HTTP is allowed only for localhost)")
        if not parsed.netloc:
            raise ValueError("A valid endpoint URL is required")
        if timeout <= 0:
            raise ValueError("Timeout must be positive")
        self.model = model
        self.endpoint = endpoint.rstrip("/")
        self.api_key_env = api_key_env
        self.timeout = timeout
        self.transport = transport or self._http_transport

    @staticmethod
    def _http_transport(url, payload, headers, timeout):
        import json
        from urllib.request import Request, urlopen
        body = json.dumps(payload).encode("utf-8")
        request = Request(url, data=body, headers=headers, method="POST")
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    def generate(self, *, system: str, prompt: str) -> str:
        import os
        if not system.strip() or not prompt.strip():
            raise ValueError("System instructions and prompt are required")
        headers = {"Content-Type": "application/json"}
        if self.api_key_env:
            key = os.environ.get(self.api_key_env)
            if not key:
                raise RuntimeError(f"Required credential environment variable is not set: {self.api_key_env}")
            headers["Authorization"] = f"Bearer {key}"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }
        response = self.transport(f"{self.endpoint}/chat/completions", payload, headers, self.timeout)
        try:
            text = response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("Provider response did not contain a chat completion") from exc
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Provider returned an empty completion")
        return text
