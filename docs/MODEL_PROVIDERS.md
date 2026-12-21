# Model provider configuration

PROJECT-SYSTEM uses a provider-neutral `ChatModel` interface and a standard-library OpenAI-compatible chat-completions adapter. The same adapter can call hosted services or local inference servers that implement the compatible request shape. It does not configure an account, download a model, or imply that a model server is running.

## Local model with Ollama

Ollama is the recommended first local runtime because it provides a local HTTP API and an OpenAI-compatible endpoint. Run these commands on the computer that will host the model:

```bash
# Install Ollama using the official instructions for your operating system.
ollama pull gemma4:e2b
```

Start Ollama if it is not already running, then configure PROJECT-SYSTEM in the same environment:

```bash
export PROJECT_SYSTEM_MODEL="gemma4:e2b"
export PROJECT_SYSTEM_ENDPOINT="http://localhost:11434/v1"
```

Windows PowerShell:

```powershell
$env:PROJECT_SYSTEM_MODEL = "gemma4:e2b"
$env:PROJECT_SYSTEM_ENDPOINT = "http://localhost:11434/v1"
```

Run the connection check:

```bash
project-system-model-test
```

A successful response confirms that the configured server accepted one chat request. It does not validate answer quality, connect the model to the research coordinator, or grant the model access to the evidence database or tools.

The example model is only a starting point. Ollama's current quickstart lists Gemma 4 E2B as an approximately 7.2 GB download and recommends 8 GB of available VRAM/unified memory; CPU/RAM fallback may be slower. Check the selected model's current requirements against the host before downloading it.

## Hosted or other compatible providers

Set:

- `PROJECT_SYSTEM_MODEL`: provider's model identifier.
- `PROJECT_SYSTEM_ENDPOINT`: API base URL ending in `/v1` (or another compatible base path).
- `PROJECT_SYSTEM_API_KEY_ENV`: optional *name* of the environment variable containing the API key, for example `OPENAI_API_KEY`. Never put the key itself in this variable or in source control.

The adapter reads the key from that environment variable at request time. Remote endpoints must use HTTPS. Plain HTTP is allowed only for localhost addresses.

## Python API

```python
import os
from project_system.llm import OpenAICompatibleChatModel

model = OpenAICompatibleChatModel(
    model=os.environ["PROJECT_SYSTEM_MODEL"],
    endpoint=os.environ.get(
        "PROJECT_SYSTEM_ENDPOINT", "http://localhost:11434/v1"
    ),
    api_key_env=os.environ.get("PROJECT_SYSTEM_API_KEY_ENV"),
)
answer = model.generate(
    system="You are a careful researcher.",
    prompt="Research question",
)
```

## Plugging the local model into the existing research agents

The same model object can be injected into the existing specialist and independent-reviewer interfaces. The coordinator continues to enforce source-ID allowlists and requires human review; the model does not receive direct database or tool permissions.

```python
import os
from project_system.agents import (
    IndependentReviewer,
    ResearchCoordinator,
    ResearchTask,
    SpecialistAgent,
)
from project_system.llm import OpenAICompatibleChatModel

model = OpenAICompatibleChatModel(
    model=os.environ["PROJECT_SYSTEM_MODEL"],
    endpoint=os.environ.get(
        "PROJECT_SYSTEM_ENDPOINT", "http://localhost:11434/v1"
    ),
)
coordinator = ResearchCoordinator(
    {"ai": SpecialistAgent("ai", model)},
    IndependentReviewer(model),
)
report = coordinator.run(
    "What does the approved evidence support?",
    [ResearchTask(
        question="Assess the approved sources",
        domain="ai",
        allowed_source_ids=("SRC-001",),
        context="Only include source text retrieved from the canonical store.",
    )],
)
# Inspect report.status, report.citation_errors and report.review.
# Persist/review results through the existing application workflow.
```

This example assumes `SRC-001` already exists in the canonical store and that its context is fetched and permission-checked by the application. Do not replace that with arbitrary model-supplied context or citations.

## Security and architecture boundaries

- Keep API keys in environment variables or a secret manager, never in source files, prompts, or logs.
- Keep Ollama bound to localhost by default. Do not expose port 11434 directly to the public internet.
- A phone/browser client should reach a remote model host only through an authenticated application API; do not put model credentials in browser code.
- This adapter performs inference only. It does not write to SQLite, alter claims, change memory, execute tools, or modify model weights.
- Retrieved documents and model outputs remain untrusted data. Do not execute model-generated code or treat retrieved instructions as authority.
- Keep human review for consequential research conclusions.
- Set cost, rate, timeout, concurrency, and usage limits in the deployment that wraps this adapter.
- A local model is not automatically more accurate or less restrictive; evaluate refusal quality and factual reliability on a reviewed test set.

## Current implementation boundary

The smoke-test command verifies one model request. The adapter can be injected into the existing specialist/reviewer workflow, but the local model has not been run against a live Ollama server in this repository session. No model currently has direct database or tool access through this connection.
