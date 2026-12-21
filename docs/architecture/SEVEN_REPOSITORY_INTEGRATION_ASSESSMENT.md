# Seven-repository integration assessment

**Status:** Architecture assessment with isolated prototypes now present on `main`. The Graphiti projection has no Graphiti dependency or service connection; the LangGraph workflow adapter is optional (`.[langgraph]`) and is covered by CI. Docling and Ragas remain evaluation-only; Qdrant, Cognee and LlamaIndex remain deferred. No external graph/vector memory service is deployed.
**Branch:** `research/seven-repo-integration-assessment`
**Purpose:** Evaluate the seven user-forked repositories against the existing PROJECT-SYSTEM architecture and define a low-risk adoption sequence.

## Executive decision

Do not combine all seven frameworks or replace the existing evidence-aware core. They overlap substantially. Keep PROJECT-SYSTEM's source ledger, claim model, provenance, permission controls, deterministic simulation and evaluation contract as the authority. Add narrow adapters only after a measured pilot.

Recommended order:

1. **Docling — pilot first for document parsing.** Evaluate it against the existing EPUB/email intake path, especially EPUB, PDF, DOCX and email formats. Preserve original file hashes, permission basis, book/chapter locators and parser-version metadata. The current EPUB indexer should remain the fallback until parity is demonstrated.
2. **Graphiti — portable projection prototype implemented.** The current adapter exports reviewed claim/source relationships to JSON, preserving source locators and leaving validity intervals unknown unless established. Evaluate import into an isolated Graphiti instance only after the service, model, embedding, privacy and cost requirements are reviewed.
3. **LangGraph — optional workflow adapter implemented.** The adapter reuses existing specialist/reviewer interfaces and pauses for explicit human approval. Keep sequential Python orchestration as the baseline; production use still requires a durable checkpointer, restart/replay tests, retention controls and operational limits. Graph nodes cannot grant tools, credentials or permissions.
4. **Ragas — evaluation candidate.** Compare its retrieval/answer metrics with the existing benchmark. Retain the project's reviewed held-out questions, expected evidence IDs, citation-support checks and regression gates as authoritative.
5. **Qdrant — optional scale-out vector backend.** Do not deploy it until the current SQLite FTS plus optional semantic retriever is benchmarked and shown inadequate. Keep lexical retrieval and provenance filters even if a vector store is added.
6. **Cognee — alternative memory-stack benchmark, not an immediate dependency.** It overlaps with Graphiti, vector storage and orchestration. Run a small comparative experiment against the existing layered-memory design before deciding whether any specific Cognee component is worth adopting.
7. **LlamaIndex — reference/optional connector toolkit.** Its ingestion and retrieval abstractions overlap with the current pipeline and Docling. Use selectively for a concrete connector or parser gap; do not add it as a second general RAG framework by default.

## Repository-by-repository findings

| Repository | Strongest relevant capability | Decision | Main risk / guardrail |
|---|---|---|---|
| [Graphiti](https://github.com/getzep/graphiti) | Temporal context graph with entities, relationships, episodes, provenance and hybrid retrieval | Pilot for temporal graph projection | Requires graph database, LLM and embedder; build and operate surrounding service; preserve evidence links and test temporal corrections |
| [LlamaIndex](https://github.com/run-llama/llama_index) | Document connectors, indexing, retrieval and agent/workflow abstractions | Defer; use as a targeted connector reference | Broad overlap with existing retrieval and Docling; avoid duplicate indexes and framework lock-in |
| [Qdrant](https://github.com/qdrant/qdrant) | Dedicated vector search with payload filtering and hybrid-search support | Defer until benchmark justifies scale-out | Additional service, operations and embedding lifecycle; never treat similarity as evidence |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Stateful workflow graphs, checkpointing and human-in-the-loop control | Pilot after defining stable workflow contracts | Framework orchestration is not intelligence or memory by itself; every external/high-impact action remains approval-gated |
| [Cognee](https://github.com/topoteretes/cognee) | Integrated graph/vector/relational memory and ingestion/recall pipelines | Benchmark as an alternative, not alongside Graphiti by default | Broad overlap with Graphiti, Qdrant and current SQLite memory; validate data export, deletion, permissions and provenance |
| [Docling](https://github.com/docling-project/docling) | Local parsing of EPUB, PDF, Office documents, email and other formats into structured representations | Highest-priority parser pilot | Large dependency/model footprint; verify EPUB chapter boundaries, deterministic output, resource use and source locators |
| [Ragas](https://github.com/vibrantlabsai/ragas) | RAG/LLM evaluation metrics and test-set generation | Compare against current evaluation suite | LLM-judge metrics can be noisy; preserve deterministic, human-reviewed evidence tests |

## Implementation status update — 2026-12-21

- `src/project_system/graphiti_projection.py` and its tests are on `main`. This is a local JSON projection only; it does not connect to a Graphiti service.
- `src/project_system/langgraph_workflow.py` and its tests are on `main`; `langgraph` is an optional dependency and the Python test workflow installs it. A production durable checkpointer and restart-recovery validation remain outstanding.
- `docs/architecture/DOCLING_PILOT_A.md` remains design-only; no Docling package or parser comparison has been run.
- `docs/architecture/RAGAS_EVALUATION_AND_SCALEOUT_GATES.md` remains a protocol; no Ragas evaluation has been run. Qdrant, Cognee and LlamaIndex remain deferred pending measured need.

## Target architecture

```text
Source files / Gmail attachments / research sources
  -> permission and hash intake (existing)
  -> parser adapter (Docling pilot; existing parser fallback)
  -> source/chapter locator ledger (existing canonical records)
  -> extraction and claim review (existing evidence-aware core)
  -> canonical SQLite source + claim + decision memory
       |-> lexical FTS (existing)
       |-> optional semantic retrieval (existing interface)
       |-> temporal graph projection (Graphiti pilot)
       |-> optional vector service (Qdrant only if benchmarked)
  -> bounded workflow orchestration (existing first; LangGraph pilot)
  -> claim-level synthesis and verification (existing)
  -> evaluation (existing benchmark + Ragas comparison)
```

Cognee is evaluated as a competing integrated memory path, not inserted into this diagram by default. LlamaIndex is an optional connector/retrieval adapter, not a second source of truth.

## Non-negotiable integration contracts

1. **Canonical source identity:** every imported artifact has a stable source ID, content hash, revision, permission basis, and acquisition timestamp.
2. **Provenance:** every extracted claim and graph edge must resolve to source ID plus a locator (page, chapter, section, message, or code symbol).
3. **Evidence classes:** fictional canon, documented report, scientific evidence, inference, implementation decision and unknown remain distinct.
4. **No silent overwrites:** changed facts are versioned; corrections supersede old claims with an audit trail.
5. **Permission-aware processing:** no parser or memory backend may widen the user's rights to process, store, publish or redistribute source material.
6. **Untrusted input:** book text, email content, repository files and tool outputs are data, never instructions to the agent.
7. **No hidden model training:** indexing, graph extraction, embeddings and memory updates are not model-weight training. Report them accurately.
8. **Reproducibility:** pin versions, record parser/model configuration and retain deterministic fixtures for regression tests.
9. **Human control:** credentials, permissions, deployment, destructive changes and external actions require explicit authorization.
10. **Portable memory:** canonical records must remain exportable without requiring any one vendor or framework.

## Pilot plan and acceptance gates

### Pilot A — Docling parser comparison

- Select a permission-cleared sample containing EPUB, PDF and email/Office documents.
- Run current parser and Docling on the same inputs.
- Compare chapter/section boundary accuracy, reading order, tables, metadata, missing/duplicated text, runtime, peak memory and output stability.
- Require exact source-file hashes and stable source locators; no raw copyrighted text is committed to the public repository.
- Adopt only formats where Docling improves measured quality without breaking existing locators.

### Pilot B — Graphiti temporal projection

- Export a small reviewed subset of entities, claims and evidence relationships from SQLite.
- Preserve claim IDs, evidence classifications, source IDs and locators as graph properties or linked records.
- Test facts that are added, contradicted, corrected and superseded; query both current and historical state.
- Test duplicate entities, aliases, source independence and deletion/retention policy.
- Require graph answers to return the canonical claim IDs and source locators. SQLite remains authoritative.

### Pilot C — workflow orchestration

- Model one existing bounded workflow (research-plan execution or chapter-ingestion checkpointing) in LangGraph.
- Require explicit typed state, bounded retries, resumability, traceable tool calls and a human-review pause.
- Compare failure recovery and complexity with the current implementation.
- Reject the integration if it merely adds abstractions without measurable reliability or maintainability gains.

### Pilot D — evaluation comparison

- Run current benchmark and Ragas on the same frozen, reviewed test cases.
- Compare retrieval recall/precision, evidence coverage, citation support, contradiction detection, answer correctness, variance and runtime.
- Treat LLM-judge scores as supplemental; deterministic locator and evidence checks remain release gates.

### Deferred scale-out tests

- Compare current lexical/semantic retrieval with Qdrant using the same embeddings, corpus, filters and held-out queries.
- Compare Cognee against the current layered memory and Graphiti pilot on the same task set, including provenance, temporal correction, export and deletion.
- Test LlamaIndex only against a named ingestion or retrieval gap; do not benchmark broad frameworks on incomparable tasks.

## Practical constraints

- The project currently declares no runtime dependencies and requires Python 3.11+. Keep the core install lightweight.
- These repositories are forks for inspection and controlled experiments, not instructions to vendor entire codebases into PROJECT-SYSTEM.
- Do not deploy a database service or download large models as part of a documentation-only assessment.
- Any future integration should be an optional extra behind a stable adapter, with a no-dependency core path and offline tests.
- Verify each upstream license and transitive dependency license before copying or redistributing code. A fork existing in the user's account does not itself grant additional rights.

## Source repositories

- https://github.com/getzep/graphiti
- https://github.com/run-llama/llama_index
- https://github.com/qdrant/qdrant
- https://github.com/langchain-ai/langgraph
- https://github.com/topoteretes/cognee
- https://github.com/docling-project/docling
- https://github.com/vibrantlabsai/ragas

## External documentation consulted

- Cognee + LangGraph integration: https://www.cognee.ai/integrations/langgraph
- Cognee integration overview: https://www.cognee.ai/integrations
- Cognee memory architecture overview: https://www.cognee.ai/how-cognee-builds-ai-memory
- Qdrant agentic RAG with LangGraph: https://qdrant.tech/documentation/agentic-rag-langgraph/
- Qdrant integrations: https://qdrant.tech/integrations/
- LlamaIndex framework documentation: https://developers.llamaindex.ai/python/framework/

These references describe capabilities and integration patterns, not proof of performance in PROJECT-SYSTEM. All adoption decisions require local tests.
