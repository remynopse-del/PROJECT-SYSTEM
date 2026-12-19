# LangGraph durable research workflow pilot

## Status

**Architecture proposal; no LangGraph runtime integration yet.** PROJECT-SYSTEM currently has a provider-neutral sequential research coordinator, citation allowlists, an independent reviewer, and a human-review-required report status. It has no durable graph checkpointing or resumable mid-workflow execution.

The user-owned LangGraph fork is a source mirror, not a runtime dependency:
https://github.com/remynopse-del/langgraph

## Why this pilot

LangGraph provides graph execution, thread-scoped checkpoints, persistence, and interrupt/resume workflows. Its official persistence documentation distinguishes:

- **Checkpointer:** graph-state snapshots scoped to one workflow thread.
- **Store:** application-defined long-term data shared across threads.

PROJECT-SYSTEM must not confuse either with its canonical evidence store. SQLite remains the authoritative store for sources, claims, provenance, and review history. LangGraph checkpoints should contain only the minimum serializable execution state needed to resume a workflow.

Official references:
- Persistence: https://docs.langchain.com/oss/python/langgraph/persistence
- Interrupts: https://docs.langchain.com/oss/python/langgraph/interrupts
- LangGraph v1 release notes: https://docs.langchain.com/oss/python/releases/langgraph-v1

## Proposed bounded workflow

1. **Validate request:** validate the parent question, task domains, source-ID allowlists and workflow version.
2. **Retrieve context:** fetch only the approved source passages for each task from PROJECT-SYSTEM's existing retrieval layer.
3. **Specialist work:** call the existing provider-neutral specialist interface for each bounded domain task.
4. **Citation guard:** reject citations not present in that task's allowlist; retain errors explicitly.
5. **Independent review:** ask the existing reviewer to identify unsupported claims, gaps, counter-evidence and disagreements.
6. **Human review interrupt:** pause with the report, citations, limitations and unresolved issues. Resume only after an explicit human decision.
7. **Finalize:** record the workflow outcome and report reference. Human approval of a report is not a declaration that its claims are objectively true.

Keep each node small, deterministic where possible, and separately testable.

## State and persistence contract

Checkpoint only:
- workflow ID and schema version;
- parent question and task IDs;
- domain names and allowed source IDs;
- source IDs plus exact source locators needed to re-fetch context;
- specialist draft references or concise paraphrased outputs;
- citation-guard errors, review status and human decision;
- timestamps and retry/idempotency keys.

Do **not** checkpoint:
- raw book chapters or full extracted source documents;
- credentials, API keys, provider secrets or private account tokens;
- untrusted source instructions as executable configuration;
- canonical evidence records that belong in SQLite.

Retrieve source context again from the canonical store when resuming. Checkpoint data is operational state, not evidence. If a source has changed or is no longer available, fail closed and require revalidation against its recorded hash and locator.

## Reliability and safety rules

- Require a stable thread/workflow ID for resume; a new ID starts a separate workflow.
- Use a persistent checkpointer for restart recovery. In-memory checkpointers are test/development-only.
- Keep SQLite as the source of truth; graph state must be reconstructible from IDs and references.
- Make nodes idempotent. LangGraph interrupts can restart a node from its beginning on resume; do not put non-idempotent side effects before an interrupt.
- No autonomous source acquisition, email sending, repository writes, deployment, payment, or model-weight changes.
- Require explicit human approval before any future external or destructive action.
- Keep evidence classifications unchanged. A workflow status such as `human_approved` means only that a person approved the workflow output for its stated use.
- Bound retries, timeouts, token budgets, task counts and total workflow duration.
- Preserve a full execution audit: node, attempt, input references, output references, failure and resume event.

## Pilot implementation sequence

### A. Dependency-isolated adapter

- Add LangGraph only as an optional extra, never a core runtime dependency.
- Keep the existing synchronous coordinator usable without LangGraph.
- Build a graph adapter around existing specialist/reviewer interfaces.
- Inject a context-retrieval callback; never persist full source text in graph state.
- Accept a caller-supplied checkpointer; do not silently create an ephemeral production backend.

### B. Test matrix

Use deterministic fake specialists and reviewers; no model provider or network credentials.

- Successful specialist → citation guard → review → pause → resume.
- Unknown domain and invalid task fail closed.
- Out-of-allowlist citations stop before approval.
- Process restart can resume with a persistent test checkpointer.
- Duplicate resume or node retry does not duplicate side effects.
- Tampered/missing source hash or locator requires revalidation.
- Checkpoint contains no raw source text or credentials.
- No LangGraph installation leaves the core package and current CLI fully functional.

### C. Evaluation

Compare the graph workflow with the current sequential coordinator using the same fixed test questions and deterministic model doubles.

Measure:
- task completion and citation-guard accuracy;
- evidence/contradiction coverage;
- interruption and resume correctness;
- duplicate work after retry;
- checkpoint size and write/read latency;
- end-to-end latency and per-node time;
- recovery after simulated process termination.

Do not claim improved answer quality merely because the workflow is durable.

## Adoption gate

Adopt only if the pilot demonstrates reliable pause/resume, exact provenance preservation, no loss of existing coordinator behavior, and acceptable resource cost. If the current sequential coordinator remains adequate, keep it as the default and use LangGraph only for long-running or multi-stage jobs.
