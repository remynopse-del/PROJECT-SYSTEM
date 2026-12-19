# Model provider configuration

PROJECT-SYSTEM now includes an OpenAI-compatible chat-completions adapter that uses the Python standard library. It can target hosted services implementing the chat-completions request shape or local inference servers. This is an interface implementation, not a claim that an account, API key, model choice, or live connection has been configured.

## Security

- Store API keys in environment variables, never in source files, repository settings committed as code, prompts, or logs.
- The adapter reads the configured environment variable at call time.
- HTTPS is required for remote endpoints. Plain HTTP is accepted only for localhost addresses.
- Set cost, rate, timeout, and usage limits in the deployment that wraps this adapter.
- Do not pass untrusted source instructions to tools or execute model output as code.
- Keep human review for consequential research conclusions.

## Example

```python
import os
from project_system.llm import OpenAICompatibleChatModel

model = OpenAICompatibleChatModel(
    model=os.environ["PROJECT_SYSTEM_MODEL"],
    endpoint=os.environ["PROJECT_SYSTEM_ENDPOINT"],
    api_key_env="PROJECT_SYSTEM_API_KEY",
)
answer = model.generate(system="You are a careful researcher.", prompt="Research question")
```

Set `PROJECT_SYSTEM_MODEL`, `PROJECT_SYSTEM_ENDPOINT`, and (if required) `PROJECT_SYSTEM_API_KEY` in the runtime environment. Do not commit these values. Local endpoints may omit the API key if the local server does not require one.
