# LangGraph durable research workflow pilot

## Status

**Optional adapter implemented on `main`; CI coverage is passing. Production adoption remains gated.** The implementation reuses PROJECT-SYSTEM's existing specialist and reviewer interfaces. It does not replace the sequential coordinator. The optional `langgraph` extra is declared in `pyproject.toml`, and the Python test workflow installs it for integration tests.

The user-owned LangGraph fork is a source mirror:
https://github.com/remynopse-del/langgraph

## Why this pilot

LangGraph provides graph execution, thread-scoped checkpoints, persistence, and interrupt/resume workflows. Its official persistence documentation distinguishes:

- **Checkpointer:** graph-state snapshots scoped to one workflow thread.
- **Store:** application-defined long-term data shared across threads.

SQLite remains the authoritative store for sources, claims, provenance, and review history. LangGraph checkpoints are operational workflow state, not canonical evidence.

Official references:
- Persistence: https://docs.langchain.com/oss/python/langgraph/persistence
- Interrupts: https://docs.langchain.com/oss/python/langgraph/interrupts
- LangGraph v1 release notes: https://docs.langchain.com/oss/python/releases/langgraph-v1

## Implemented adapter

Module: `src/project_system/langgraph_workflow.py`

Optional dependency:
```bash
pip install -e ".[langgraph]"
```

The builder accepts existing `SpecialistAgent` objects, an `IndependentReviewer`, and an explicit checkpointer. The caller must provide a stable thread ID on both the initial invocation and resume:

```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from project_system.langgraph_workflow import build_langgraph_research_workflow

graph = build_langgraph_research_workflow(
    specialists={"domain": specialist_agent},
    reviewer=independent_reviewer,
    checkpointer=InMemorySaver(),  # tests only; use a durable backend in deployment
)
config = {"configurable": {"thread_id": "stable-workflow-id"}}
paused = graph.invoke({
    "question": "What does the evidence support?",
    "tasks": [{
        "question": "Review approved sources",
        "domain": "domain",
        "allowed_source_ids": ["SRC-001"],
        "context": "Short, permission-cleared context only",
    }],
}, config)
# Present paused["__interrupt__"] to a human reviewer.
completed = graph.invoke(Command(resume="approve"), config)
```

The graph runs specialist work, checks source-ID allowlists, runs the independent reviewer, then pauses for an explicit `approve` or `reject` decision. An out-of-allowlist citation forces `needs_citation_repair`, even if a reviewer selects approve. Human approval is not a claim of objective truth.

## State and persistence contract

Checkpoint only serializable workflow fields: question, task metadata, draft paraphrases, source IDs, citation errors, review and decision. Do not checkpoint raw book chapters, complete source documents, credentials, provider secrets, or executable instructions from retrieved documents.

The adapter does not fetch source context itself. Integrators must re-fetch from the canonical store using source IDs and exact locators, and revalidate source hashes before resuming work that depends on source content.

A persistent checkpointer is required by the builder. `InMemorySaver` is suitable only for tests and development. A production deployment must select, configure, secure, back up and test its durable checkpoint backend.

## Test coverage

The optional integration tests use deterministic fake model adapters and no provider credentials. They cover pause/resume, the citation guard and mandatory checkpointer validation. The standard Python test workflow installs the optional LangGraph extra so these tests execute in CI; the Python-version matrix continues to test the core package without requiring LangGraph.

Further validation still required before production use:
- persistent-backend restart recovery;
- source hash and locator revalidation in the application integration;
- task/time/token limits and operational telemetry;
- duplicate execution behavior for any future external side effects;
- checkpoint retention, encryption, backup and deletion policy.

## Reliability and safety rules

- Require a stable thread/workflow ID for resume; a new ID starts a separate workflow.
- Keep SQLite as the source of truth; graph state must be reconstructible from IDs and references.
- LangGraph may restart a node from its beginning after an interrupt. Keep the human-review node side-effect-free before the interrupt.
- No autonomous source acquisition, email sending, repository writes, deployment, payment, or model-weight changes.
- Require explicit human approval before any future external or destructive action.
- Keep evidence classifications unchanged. A workflow status such as `human_approved` means only that a person approved the workflow output for its stated use.

## Adoption gate

The adapter is an optional pilot, not yet the default orchestration path. Adopt it for long-running research only after durable-backend restart tests, source provenance revalidation, resource measurements and parity with the sequential coordinator pass. If the sequential coordinator remains adequate, keep it as the default.
