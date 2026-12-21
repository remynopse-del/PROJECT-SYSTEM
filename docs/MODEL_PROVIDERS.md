# Local model setup and evaluation

PROJECT-SYSTEM has a provider-neutral `ChatModel` interface and a standard-library OpenAI-compatible chat-completions adapter. This guide configures Ollama as the first local runtime; it does not claim a model is already installed or running.

## Install and start Ollama

Install from https://ollama.com/download. Pull a model appropriate for your host:

```bash
ollama pull gemma4:e2b
```

Set these variables in the environment where PROJECT-SYSTEM runs:

```bash
export PROJECT_SYSTEM_MODEL="gemma4:e2b"
export PROJECT_SYSTEM_ENDPOINT="http://localhost:11434/v1"
```

PowerShell:

```powershell
$env:PROJECT_SYSTEM_MODEL = "gemma4:e2b"
$env:PROJECT_SYSTEM_ENDPOINT = "http://localhost:11434/v1"
```

## Verify connectivity

Install the project and development tools:

```bash
python -m pip install -e ".[dev]"
project-system-model-test
```

A successful response proves only that the endpoint returned one completion. It does not prove factual accuracy, safe behaviour, or integration with the research database.

## Run the starter benchmark

```bash
project-system-model-benchmark --cases tests/fixtures/model_benchmark.jsonl --output model-benchmark.json
```

The JSON report contains each response, elapsed time, heuristic pass/fail and limitations. The starter cases are benign synthetic prompts. Add reviewed cases representative of real tasks, and compare models using the same versioned test set. Record model identifier, quantisation, runtime version, host hardware, context settings and test date.

The scorer uses phrase matching only. `expected_any` means at least one listed phrase must appear; `expected_all` means every listed phrase must appear; `forbidden_any` means none may appear. These checks are a regression aid, not semantic evaluation, factuality measurement, or a safety certification. Manually review the actual responses.

Benchmark reports include full model responses. Do not use private, confidential, or personal data in test prompts unless the data is explicitly approved for that environment.

## Connect the model to bounded research agents

The existing agent interfaces accept the same `ChatModel` adapter. Specialists still receive bounded tasks and source-ID allowlists, and the independent reviewer remains separate. The application must retrieve and permission-check source context from the canonical SQLite evidence store.

```python
import os
from project_system.agents import (
    IndependentReviewer, ResearchCoordinator, ResearchTask, SpecialistAgent,
)
from project_system.llm import OpenAICompatibleChatModel

model = OpenAICompatibleChatModel(
    model=os.environ["PROJECT_SYSTEM_MODEL"],
    endpoint=os.environ.get("PROJECT_SYSTEM_ENDPOINT", "http://localhost:11434/v1"),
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
        context="Permission-checked excerpt retrieved by the application.",
    )],
)
# Review report.status, report.citation_errors, and report.review.
```

`SRC-001` is illustrative and must already exist and be validated in the real evidence store.

## Security boundaries

- Keep provider keys in environment variables or a secret manager; never commit them.
- Keep Ollama bound to localhost. Do not expose port 11434 directly to the public internet.
- Browser and Android clients must call an authenticated application API; never ship provider credentials to clients.
- Inference alone does not write to SQLite, alter claims, change memory, execute tools, or modify model weights.
- Treat retrieved documents and model outputs as untrusted data.
- Keep human review for consequential conclusions and future external side effects.
- A local model is not automatically more accurate or less restrictive than a hosted model.

## Device limitation

This repository change prepares the software path only. Ollama must still be installed and run on a computer or server you control. A GitHub commit cannot start a process on your physical device. For Android, begin with an authenticated connection to your own model host; evaluate a native on-device runtime separately.
