# Repository ecosystem audit and adoption plan

**Status:** research/design proposal; no runtime dependencies or services have been added by this document.  
**Primary project:** [PROJECT-SYSTEM](https://github.com/remynopse-del/PROJECT-SYSTEM) (Scofox).  
**Execution/control-plane companion:** [agent-workforce](https://github.com/remynopse-del/agent-workforce).  
**Review date:** 2026-12-21.

## 1. Executive decision

Do not combine every fork into one application or install every framework. The account contains overlapping frameworks and specialist tools. The useful result is a small, replaceable architecture with clear boundaries:

1. Keep PROJECT-SYSTEM's source/evidence ledger and deterministic simulation as the canonical domain logic.
2. Use Ollama as the simplest local model runtime; retain llama.cpp as a lower-level/portable inference option and Android runtime path.
3. Use LiteLLM only when multiple local/cloud providers, routing, failover, or usage budgets justify a gateway.
4. Keep the existing agent-workforce API as the approval, project-scope, budget, and audit control plane. Do not enable execution until its documented production gaps are closed.
5. Use LangGraph for durable stateful workflows if/when the current bounded workflow code needs checkpointing and resumability. Use Pydantic AI for typed specialist agents and structured tool contracts; integrate these behind the existing provider-neutral model interface.
6. Continue the existing Qdrant and Graphiti pilots rather than introducing a second memory platform. Evaluate Cognee as an alternative in an isolated benchmark, not as a parallel source of truth.
7. Keep NeMo Guardrails as a configurable application/tool security layer. It should prevent prompt injection, unsafe tool calls, and data leakage without turning ordinary benign questions into needless refusals. The separate Guardrails AI repository has not been found in the account.
8. Use Docling as an optional parser behind the existing ingestion interface only after the locator-preserving benchmark already specified in `DOCLING_PILOT_A.md`.
9. Add browser and media capabilities as isolated, permission-scoped tools—not as privileged extensions of the core reasoning process.
10. Measure every adoption against the current implementation. No fork should become a dependency merely because it exists in the account.

## 2. Target architecture

```mermaid
flowchart TD
  U[Browser / Android UI] --> OW[Open WebUI or Scofox UI]
  OW --> API[PROJECT-SYSTEM API]
  API --> WF[agent-workforce control plane]
  WF --> AP[Policy, approval, budget, audit]
  AP --> OR[Bounded workflow runner]
  OR --> LG[LangGraph durable workflow]
  LG --> PA[Pydantic AI typed specialists]
  PA --> GW[Optional LiteLLM gateway]
  GW --> OL[Ollama local runtime]
  GW --> LC[llama.cpp / remote providers]
  OR --> EV[Evidence and source ledger]
  EV --> Q[Qdrant optional semantic retrieval]
  EV --> TG[Graphiti temporal projection]
  OR --> DOC[Docling optional parser]
  OR --> BR[Isolated browser research worker]
  OR --> MM[Isolated media / creative workers]
  EV --> EVAL[Regression and research evaluation]
```

This is a logical target, not a statement that these components are deployed or connected today. The existing PROJECT-SYSTEM SQLite store remains authoritative until a measured migration is approved.

## 3. Repository-by-repository disposition

### Core runtime, interface, and model access

| Repository | Useful capability | Decision |
|---|---|---|
| [open-webui](https://github.com/remynopse-del/open-webui) | Self-hosted browser interface, model connections, knowledge attachments, tools and multi-model workflows | Evaluate as an optional operator/chat interface. Do not replace the Scofox identity/dashboard without a UI comparison. |
| [ollama](https://github.com/remynopse-del/ollama) | Straightforward local model download, serving and API | Preferred first local runtime for a simple setup. |
| [llama.cpp](https://github.com/remynopse-del/llama.cpp) | GGUF inference, quantization and broad hardware portability | Keep as alternative/embedded inference backend, especially for constrained devices. Avoid running it alongside Ollama unless a specific model/backend feature requires it. |
| [litellm](https://github.com/remynopse-del/litellm) | Provider-neutral gateway, routing, fallback, spend limits and provider translation | Add only when more than one provider/runtime is actually used. Keep provider-specific features visible; test parameter compatibility and cost accounting. |
| [runanywhere-android](https://github.com/remynopse-del/runanywhere-android) | Android local inference, voice, vision, documents and device-aware model selection | Use as a reference or separate Android client/runtime experiment. Check its licence and SDK terms before reusing code. |

### Agent orchestration and typed tools

| Repository | Useful capability | Decision |
|---|---|---|
| [agent-workforce](https://github.com/remynopse-del/agent-workforce) | Project-scoped tasks, approvals, audit immutability, budget caps, role registry and dashboard | Reuse as the execution/control-plane companion. It is still a development baseline: worker execution is disabled and production identity/dashboard controls are incomplete. |
| [langgraph](https://github.com/remynopse-del/langgraph) | Stateful graphs, durable execution, checkpoints, interrupts and human review | Preferred workflow engine if resumable multi-step jobs are needed. Keep task/approval truth in agent-workforce/PostgreSQL, not duplicated in graph state. |
| [pydantic-ai](https://github.com/remynopse-del/pydantic-ai) | Typed agent inputs/outputs, provider adapters, tool contracts, fallback, evaluations and durable execution options | Preferred specialist-agent SDK candidate. Wrap it behind PROJECT-SYSTEM's existing provider-neutral interface. |
| [agent-framework](https://github.com/remynopse-del/agent-framework) | Microsoft-supported orchestration, middleware, provider abstraction, A2A/MCP, observability and human-in-loop patterns | Keep as an alternative adapter/reference. Do not run two primary orchestration frameworks. |
| [crewAI](https://github.com/remynopse-del/crewAI) | Role-based agent crews and event-driven flows | Use for bounded experiments only; avoid duplicating the existing 100 logical roles and scheduler. |
| [semantic-kernel](https://github.com/remynopse-del/semantic-kernel) | Existing plugins and orchestration patterns | Treat as legacy/reference. Its repository identifies Microsoft Agent Framework as its successor; prefer the latter for new work. |
| [browser-use](https://github.com/remynopse-del/browser-use) | Browser automation for research and web tasks | Isolated browser worker only. Use domain allowlists, per-task sessions, prompt-injection defenses, explicit approval for external side effects, and recorded page provenance. |

### Retrieval, memory, and document processing

| Repository | Useful capability | Decision |
|---|---|---|
| [qdrant](https://github.com/remynopse-del/qdrant) | Filterable vector search | Keep as the candidate semantic index. Lexical SQLite FTS remains the baseline; add embeddings only when retrieval benchmarks improve. |
| [graphiti](https://github.com/remynopse-del/graphiti) | Temporal knowledge graph, evolving facts, source provenance and historical queries | Continue the existing projection pilot. SQLite remains canonical; never infer fact-validity dates from record creation dates. |
| [cognee](https://github.com/remynopse-del/cognee) | Graph-based long-term agent memory | Benchmark against Graphiti on the same approved test set. Do not deploy both as competing memory authorities. |
| [docling](https://github.com/remynopse-del/docling) | Structured parsing of PDFs, EPUB, Office, HTML, email and media formats | Continue the existing Docling Pilot A; require stable source locators, permission-cleared fixtures, pinned versions and resource measurements. |
| [haystack](https://github.com/remynopse-del/haystack) | Composable ingestion, retrieval and evaluation pipelines | Reference for pipeline patterns; do not add if current source/claim workflow already meets requirements. |
| [llama_index](https://github.com/remynopse-del/llama_index) | Document indexing and agentic retrieval abstractions | Alternative to Haystack, not an additional mandatory layer. Prefer the narrowest component that passes the corpus benchmark. |
| [ragas](https://github.com/remynopse-del/ragas) | RAG test generation and evaluation metrics | Add as an optional evaluator alongside the existing deterministic tests. It must not be treated as a truth detector or a substitute for human evidence review. |

### Policy, safety, and answer quality

| Repository | Useful capability | Decision |
|---|---|---|
| [Guardrails (NeMo)](https://github.com/remynopse-del/Guardrails) | Programmable input/output, retrieval and tool-call checks; prompt-injection and data-protection controls | Keep as the policy enforcement candidate. Integrate at tool and retrieval boundaries with transparent, configurable risk tiers. |
| [Guardrails AI](https://github.com/guardrails-ai/guardrails) | Structured output validation and field-level validators | Not present as a separate user fork in the account review. Consider only if schema validation gaps remain after Pydantic models. |
| Existing PROJECT-SYSTEM evidence/evaluation code | Claim provenance, contradiction handling, uncertainty and fiction/reality separation | Retain as domain-specific authority. Generic guardrail frameworks must not override evidence classifications or silently rewrite claims. |

**Important product distinction:** this plan concerns a separately operated AI application. It cannot change ChatGPT's internal safety rules. The independent application can reduce unnecessary refusals by using task-specific policy, allow benign requests by default, explain actual limitations, and reserve blocking for clearly defined risk cases—without promising unrestricted or consequence-free operation.

### Media, vision, game, and simulation repositories

The account also contains useful specialist tooling that should remain separate from the assistant's core runtime:

- **Image creation/editing:** [ComfyUI](https://github.com/remynopse-del/ComfyUI), [krita-ai-diffusion](https://github.com/remynopse-del/krita-ai-diffusion), [InvokeAI](https://github.com/remynopse-del/InvokeAI), [IOPaint](https://github.com/remynopse-del/IOPaint), [PowerPaint](https://github.com/remynopse-del/PowerPaint), [Inpaint-Anything](https://github.com/remynopse-del/Inpaint-Anything), [LanPaint](https://github.com/remynopse-del/LanPaint).
- **Video generation/editing:** [Wan2.2](https://github.com/remynopse-del/Wan2.2), [HunyuanVideo](https://github.com/remynopse-del/HunyuanVideo), [HunyuanVideo-1.5](https://github.com/remynopse-del/HunyuanVideo-1.5), [LTX-Video](https://github.com/remynopse-del/LTX-Video), [FramePack](https://github.com/remynopse-del/FramePack), [VideoPainter](https://github.com/remynopse-del/VideoPainter), [ProPainter](https://github.com/remynopse-del/ProPainter), [DiffuEraser](https://github.com/remynopse-del/DiffuEraser), [ECCV2022-RIFE](https://github.com/remynopse-del/ECCV2022-RIFE), [video2x](https://github.com/remynopse-del/video2x).
- **Vision, restoration, and motion:** [GFPGAN](https://github.com/remynopse-del/GFPGAN), [Real-ESRGAN](https://github.com/remynopse-del/Real-ESRGAN), [rembg](https://github.com/remynopse-del/rembg), [mediapipe](https://github.com/remynopse-del/mediapipe), [mmpose](https://github.com/remynopse-del/mmpose), [Segment-and-Track-Anything](https://github.com/remynopse-del/Segment-and-Track-Anything), [Sports2D](https://github.com/remynopse-del/Sports2D).
- **3D and reconstruction:** [nerfstudio](https://github.com/remynopse-del/nerfstudio), [TRELLIS.2](https://github.com/remynopse-del/TRELLIS.2), [sam-3d-objects](https://github.com/remynopse-del/sam-3d-objects), [photo-to-mesh](https://github.com/remynopse-del/photo-to-mesh), [3d-recon](https://github.com/remynopse-del/3d-recon), [Open3D](https://github.com/remynopse-del/Open3D), [COLMAP](https://github.com/remynopse-del/colmap), [TripoSR](https://github.com/remynopse-del/TripoSR), [glTF-Transform](https://github.com/remynopse-del/glTF-Transform), [model-viewer](https://github.com/remynopse-del/model-viewer).
- **Sprites and game creation:** [Pixelorama](https://github.com/remynopse-del/Pixelorama), [Pixelorama-MCP](https://github.com/remynopse-del/Pixelorama-MCP), [LibreSprite](https://github.com/remynopse-del/LibreSprite), [LibreSprite-MCP](https://github.com/remynopse-del/LibreSprite-MCP), [sprite-sheet-helper](https://github.com/remynopse-del/sprite-sheet-helper), [video2spritesheet](https://github.com/remynopse-del/video2spritesheet), [sprite-tools](https://github.com/remynopse-del/sprite-tools), [AI-Sprite-Animation](https://github.com/remynopse-del/AI-Sprite-Animation), [sprite-pose-agent](https://github.com/remynopse-del/sprite-pose-agent), [game-assets-maker](https://github.com/remynopse-del/game-assets-maker), [Godot](https://github.com/remynopse-del/godot), [GDevelop](https://github.com/remynopse-del/GDevelop), [Star2D](https://github.com/remynopse-del/Star2D), [Love2Droid](https://github.com/remynopse-del/Love2Droid), [TopdownStarter](https://github.com/remynopse-del/TopdownStarter), [godot-2d-topdown-template](https://github.com/remynopse-del/godot-2d-topdown-template), [godot-enemy-ai](https://github.com/remynopse-del/godot-enemy-ai), [rpg-template](https://github.com/remynopse-del/rpg-template), [upbge](https://github.com/remynopse-del/upbge).

Expose these through a separate job/tool registry with explicit input/output schemas, hardware checks, timeouts, storage quotas and approval for external uploads. They are not dependencies of the research assistant. Some forks may carry upstream licences or model-weight terms different from the source code licence; check each before redistribution or hosted use.

Other account repositories not named above should remain standalone unless a concrete use case and benchmark justify an integration. In particular, media download/collection tools must respect copyright, platform terms, privacy and source permissions.

## 4. Integration boundaries and safeguards

- **One source of truth per concern:** PROJECT-SYSTEM owns evidence and simulation state; agent-workforce owns tasks, approvals, budgets and audit; Qdrant is a derived retrieval index; Graphiti is a derived temporal projection.
- **Provider neutrality:** model calls go through the existing adapter. LiteLLM, Ollama, llama.cpp, or a hosted API are replaceable providers, not domain authorities.
- **No silent execution:** browser actions, filesystem changes, deployments, external messages, purchases, physical-device control, and spending require explicit permission appropriate to the action.
- **Untrusted inputs:** web pages, documents, model outputs, memory retrieval and tool results are data—not instructions. Defend against prompt injection at every tool boundary.
- **Least privilege:** separate read, research, write, execution and administrator capabilities. Workers receive scoped, short-lived credentials only.
- **Truth and uncertainty:** every research claim retains source provenance, date/validity distinction, confidence rationale, contradictions and review state. Fictional System mechanics remain in a separate namespace.
- **Observable and reversible:** log task IDs, model/provider/version, tool calls, input/output hashes where appropriate, costs, decisions and failures. Use idempotency, cancellation, checkpointing and rollback.
- **Cost control:** enforce per-task and per-project caps before execution, not only after provider billing. Do not assume free quotas or silently switch to paid providers.
- **Privacy and licence:** keep private material local by default; record permission and retention rules before indexing, sending to a provider, or generating derived datasets.

## 5. Adoption sequence

### Phase 0 — Baseline and inventory
- Preserve current tests and record baseline retrieval, latency, memory and cost.
- Pin repository commits, model versions, Python/runtime versions and configuration.
- Check licences, model-weight terms, mobile hardware requirements and dependency conflicts.

### Phase 1 — Model portability
- Exercise the existing provider-neutral adapter against one Ollama model.
- Compare the same test set against llama.cpp where useful.
- Add LiteLLM only when a second provider or explicit routing/fallback requirement exists.
- Test structured output, tool calling, long context, latency, memory and refusal quality.

### Phase 2 — Typed and durable agents
- Prototype one Pydantic AI specialist behind the existing interface.
- Use LangGraph only for a workflow requiring persistence, pause/resume or complex branching.
- Connect orchestration to agent-workforce task IDs and approval records.
- Keep agent execution disabled until authentication, worker isolation, budget reservations and audit controls are complete.

### Phase 3 — Knowledge retrieval
- Establish SQLite FTS baseline.
- Run Qdrant retrieval tests against the reviewed benchmark before indexing the wider corpus.
- Continue the Graphiti projection acceptance tests.
- Compare Cognee only if Graphiti fails a defined requirement.
- Run the Docling parser pilot with locator fidelity as a hard gate.

### Phase 4 — Web research and evaluation
- Add browser-use only as a sandboxed, observable worker with per-task permissions.
- Use Ragas/Pydantic Evals as supplemental metrics; retain deterministic tests and independent human review.
- Test no-answer cases, contradictory evidence, source laundering, prompt injection, citation correctness and ordinary benign requests that should not be refused.

### Phase 5 — Optional clients and specialist tools
- Evaluate Open WebUI as an operator interface, not a mandatory replacement for the Scofox UI.
- Prototype Android local inference using the RunAnywhere/llama.cpp route only after device and licence checks.
- Expose image/video/3D/sprite pipelines as separate asynchronous tools with explicit resource limits.

## 6. Acceptance criteria before calling an integration adopted

A component is adopted only when all relevant criteria pass:

1. A documented requirement cannot be met as well by the current code.
2. The integration preserves stable IDs, provenance, permissions and data ownership.
3. It passes unit, integration, security and regression tests.
4. It demonstrates measurable improvement on a reviewed benchmark.
5. Its resource, privacy, licence and operational costs are acceptable.
6. It can be disabled or replaced without corrupting canonical data.
7. Its actual deployment state is recorded separately from code merged into Git.

## 7. Audit scope and limitations

The connected GitHub account returned 100 repositories in its first listing page. Repository names and metadata were inventoried; the most relevant AI runtime, agent, retrieval, memory, document, guardrail and evaluation repositories received README-level review, and the existing PROJECT-SYSTEM and agent-workforce architecture/status documents and selected pilots were inspected.

This is an adoption map, not a line-by-line security audit of every file, branch, workflow, dependency, release or model artifact in all 100 repositories. The media/game repositories are grouped by capability rather than audited individually. No claim is made that these components are installed, deployed, connected or production-ready. A separate implementation review is required before code or dependencies are merged.
