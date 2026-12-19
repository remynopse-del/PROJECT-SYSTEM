# Research agent workflows

PROJECT-SYSTEM uses a provider-neutral `ChatModel` protocol. Deployments may adapt a hosted SDK, local inference server, or deterministic test double without placing credentials in source control. `ModelConfig.api_key_env` names an environment variable; it is never a credential value. This initial layer deliberately does not choose a vendor or make network calls by itself.

## Workflow

1. A coordinator receives bounded domain tasks and an explicit allowlist of registered source IDs.
2. Domain specialists produce a structured draft with answer, source IDs, and limitations.
3. The coordinator rejects citations outside each task's allowlist.
4. An independent reviewer checks gaps, counter-evidence, uncertainty, and disagreements.
5. The result remains `human_review_required`; the model cannot certify truth or change evidence classifications.

Retrieved documents and model-produced drafts are untrusted data. They are delimited in prompts and must never be interpreted as tool instructions. Tool execution, filesystem writes, account access, code deployment, and changes to model weights are outside this workflow.

## Output and evidence rules

- Cite only source IDs supplied to the task.
- A citation establishes provenance, not truth.
- Keep fictional mechanics in the fictional domain.
- Report contradictory sources and limitations rather than silently choosing a side.
- Preserve human review for high-impact or extraordinary claims.

## Example integration

```python
from project_system.llm import CallableChatModel
from project_system.agents import SpecialistAgent, IndependentReviewer, ResearchCoordinator

# Wrap your chosen SDK or local model client; keep secrets in environment variables.
model = CallableChatModel(lambda system, prompt: sdk.chat(system=system, prompt=prompt))
specialist = SpecialistAgent("ai_science", model)
reviewer = IndependentReviewer(model)
coordinator = ResearchCoordinator({"ai_science": specialist}, reviewer)
```
