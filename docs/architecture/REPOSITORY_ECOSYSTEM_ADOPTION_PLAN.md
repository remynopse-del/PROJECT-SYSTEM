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


## 8. Additional external projects found in the wider GitHub ecosystem

These projects were not all present in the user's fork inventory. They were selected because they address gaps or provide independent comparison points. Star counts are not treated as quality evidence; maturity, tests, licensing, portability and fit matter more.

### Research memory and evidence graphs

| Project | What is useful | Assessment for PROJECT-SYSTEM |
|---|---|---|
| [RKA Core](https://github.com/rka-project/rka-core) | Local-first research operating system; longitudinal records, decisions, failed experiments, provenance, progressive promotion from observations to reviewed claims, and researcher-controlled gates. MIT-licensed. | Strongest conceptual comparison for research memory and project continuity. Borrow lifecycle and provenance patterns; do not replace the existing SQLite source/claim model or adopt its manuscript tooling without a separate need. |
| [Prior](https://github.com/Agents4Academia-AI/prior) | Literature contribution graph; paper claims and contributions linked by supports/builds-on/refines/contradicts edges; DOI/source provenance; confidence and contradiction views. Apache-2.0. | Useful prototype for a literature-frontier view and contradiction discovery. Its README explicitly distinguishes extraction confidence and model agreement from evidence strength. It is a hackathon-origin project, so reproduce its evaluation before adopting code. |
| [grit](https://github.com/bofeizhu/grit) | Embedded bi-temporal property graph in one SQLite file; BM25 + vectors + graph expansion fused with reciprocal-rank fusion; no server/network; Rust crate designed to compile for Android. MIT OR Apache-2.0. | Most interesting new offline-memory design. Study its append-only operation log, event-time vs system-time distinction, deterministic core and deletion contract. It is an early, small project; sync is designed for but not yet implemented. Do not replace the current store without a cross-platform and migration pilot. |
| [Cognee-RS](https://github.com/topoteretes/cognee-rs) | Rust implementation of Cognee's memory API with embedded SQLite, graph and vector components. Apache-2.0. | Interesting alternative to the Python Cognee fork, but not an immediate Android choice: the default build includes substantial native build requirements, an LLM key is expected unless locally configured, and the documented Android vector backend falls back to an in-memory brute-force store because the persistent LanceDB native stack does not cross-compile. Benchmark only if the Rust memory engine becomes a real requirement. |
| [STORM](https://github.com/stanford-oval/storm) | Knowledge curation and multi-perspective research report generation with citations. | Borrow the topic decomposition, outline-first and source-grounded report workflow. Keep source locators, contradiction handling and claim review in PROJECT-SYSTEM; do not substitute a fluent report for the evidence ledger. |

### Scientific discovery and memory benchmarks

| Project | Coverage | Recommended use |
|---|---|---|
| [LongMemEval](https://github.com/xiaowu0162/LongMemEval) | 500 questions across information extraction, multi-session reasoning, knowledge updates, temporal reasoning and abstention; LongMemEval-V2 adds agentic environment memory. MIT. | Adapt a small, permission-cleared subset and add PROJECT-SYSTEM-specific tests for source corrections, version changes, project constraints and fiction-vs-real boundaries. Keep a held-out set. |
| [DiscoveryWorld](https://github.com/allenai/discoveryworld) | 120 simulated scientific-discovery tasks across eight topics and three difficulty levels; evaluates task completion, relevant scientific actions and explanatory knowledge. Apache-2.0. | Best complement to Science-Gym for end-to-end hypothesis → experiment → interpretation cycles. Begin with unit/tutorial tasks and a baseline agent; keep all results labelled simulated. |
| [PaperBench](https://openai.com/index/paperbench/) | Replication of 20 ICML papers, decomposed into 8,316 rubric-scored subtasks. In its 2025 evaluation, the best tested agent averaged 21.0%; top human researchers still outperformed models on the tested subset. | Use its rubric-first, partial-credit, reproduction mindset. Full paper replication is too expensive for routine free-tier jobs; test one small, relevant task or use the rubric structure to evaluate local experiments. |
| [SCIGYM](https://h4duan.github.io/scigym-benchmark/) | Simulated systems-biology dry lab for iterative experiment design and mechanism discovery. | A useful future comparator to the user's Science-Gym fork, especially for biological causal discovery. Keep it separate from physical-world claims. |
| [PettingZoo](https://github.com/Farama-Foundation/PettingZoo) | Standard Agent-Environment-Cycle and parallel APIs for multi-agent reinforcement-learning environments. MIT. | Use only if a defined multi-agent learning experiment needs a standard environment API. The current deterministic NPC engine does not need an RL dependency. |

The benchmark roles are deliberately different:
- **LongMemEval:** can the assistant remember, update and abstain correctly?
- **DiscoveryWorld:** can it conduct a complete simulated scientific investigation?
- **Science-Gym:** can it design observations and infer equations in specified simulators?
- **PaperBench:** can it reproduce an existing research result from a paper?

No single score demonstrates general intelligence or scientific discovery in the physical world.

### Living-world and game-agent systems

| Project | Useful systems | Assessment |
|---|---|---|
| [Aithena](https://github.com/heysuffix/aithena) | C++17 NPC framework with perception, episodic memory and decay, emotions/needs, schedules, relationships, factions, reputation, economy, quests, pathfinding, spatial indexes, LOD and save/load. MIT; its README reports 226 core/C-ABI tests. | Closely matches the desired living-world simulation. Use as a design and test-case reference for modules missing from PROJECT-SYSTEM; do not import the whole C++ runtime into the Python core. A Godot C-ABI/GDExtension bridge would need its own Android build and performance tests. |
| [game-ai-kit](https://github.com/boscocp/game-ai-kit) | Godot 4 GDScript examples/addons for utility AI, GOAP, behavior trees, state machines, HTN and other decision techniques, with Python examples. Apache-2.0. | Useful, readable source for selecting one technique at a time. Verify compatibility with the project's exact Godot version before importing an addon. |
| [Beehave](https://github.com/bitbrain/beehave) | Godot behavior trees, editor/debugger and performance monitoring; MIT. Its v2.9.3 release notes explicitly mention Godot 4.7 compatibility fixes. | Best GDScript-oriented behavior-tree candidate if a behavior-tree requirement appears. Not necessary for the current deterministic goal selector. |
| [LimboAI](https://github.com/limbonaut/limboai) | Mature Godot behavior-tree and hierarchical state-machine tooling with visual editor/debugging; C++/GDExtension. | Strong option for a larger Godot game, but verify Android export binaries and exact engine compatibility before adoption. |
| [Mesa](https://github.com/mesa/mesa) | Python agent-based modelling with schedulers, spatial grids, data collection and browser visualization; Apache-2.0. | Better suited than an LLM agent framework for testing population, ecology and institutional dynamics in Python. Evaluate only if the hand-written deterministic simulator becomes hard to extend. |
| [Manyworld](https://github.com/manyai-labs/manyworld) | Deterministic society/economy simulation with double-entry ledger, replay, branching experiments and FTS5-based agent memory; MIT. | Useful architecture reference for conservation invariants, deterministic replay and causal receipts. It is a substantial separate simulator, not a dependency to combine with the current engine. |

### Android local inference

| Project | Strength | Caveat and decision |
|---|---|---|
| [Llamatik](https://github.com/llamatik/llamatik) | Kotlin Multiplatform SDK using llama.cpp; Android arm64 support; model management, RAG, agent DSL, memory, workflows, permission/confirmation/audit runtime. Source code is MIT; visual assets are proprietary. | Highest-priority Android SDK to prototype because the user already has a fork. Start with inference and a tiny read-only local tool set; do not grant platform tools by default. Confirm the fork is rebased to a tested v2.0 commit and validate on the actual handset. |
| [RunAnywhere SDK](https://github.com/RunanywhereAI/runanywhere-sdks) | Kotlin Android SDK with local inference, model selection and device-aware execution; Android API 24+, arm64 recommended. | Alternative to Llamatik, not an additional mandatory runtime. Its RunAnywhere License is Apache-2.0-based but includes additional eligibility/commercial terms; read the full license before redistribution or commercial use. |

For an Android-first design, the phone should be a client and optional offline inference node—not the only place the research database or heavy research pipeline runs. Never embed the Cloudflare server-to-server `SYSTEM_API_TOKEN` in an APK, WebView, JavaScript bundle or local storage. Use a user-specific authenticated session for remote access.

## 9. Community and practitioner findings

These are practitioner reports and opinions, not controlled experiments. They are useful for identifying failure modes and test cases, not for declaring one framework objectively best.

### Agent memory — Reddit r/LLMDevs

The discussion [“How are you handling agent memory?”](https://www.reddit.com/r/LLMDevs/comments/1v4l9p9/how_are_you_handling_agent_memory/) repeatedly raises several points:

- A plain relational/SQLite table is often enough for a small set of stable facts. Graph or vector memory becomes more valuable when multi-session, temporal and multi-hop context becomes genuinely difficult.
- A semantically similar retrieval result is not automatically current or true. Preserve source, time, scope, validity and status separately from embeddings and graph position.
- Separate fuzzy recall (preferences, prior topics, episodes) from exact typed state that gates a decision or action. A similarity search must never decide whether consent, identity, approval or a permission condition is satisfied.
- Shared memory needs an admission gate: competing agents should submit proposed facts with provenance; accepted facts need an author, timestamp, review state and correction/supersession history.
- Several contributors favour simple typed files or SQLite before adopting a graph/vector service. One contributor reports strong LongMemEval results for a custom SQLite setup, but that is a self-reported result and has not been independently reproduced.

**Design consequence:** retain SQLite as canonical; use graph/vector stores as derived retrieval structures. Add exact typed state for approvals, rules and world facts. Gate proposed shared facts before promotion.

### Game NPC behaviour — Reddit r/gamedev

The discussion [“Moving beyond basic NavMesh & FSMs”](https://www.reddit.com/r/gamedev/comments/1s4zh5w/moving_beyond_basic_navmesh_fsmshow_to_build/) recommends increasing complexity gradually: behavior trees, then utility AI, then GOAP; another contributor notes HTNs can be easier to control than GOAP. It also warns that overly “natural” or unpredictable NPCs can undermine player understanding, and recommends controlled variation in investigation and timing.

**Design consequence:** do not make NPCs chat or act continuously just to appear alive. Keep deterministic rules, causal reasons, cooldowns, seeded variation and player-readable patterns. Use LLMs for optional dialogue/description after the action is selected, never as the authority for game-state changes.

### On-device inference — Reddit r/androiddev

The discussion [“JNI + llama.cpp on Android — what I wish I knew”](https://www.reddit.com/r/androiddev/comments/1rgsqbv/jni_llamacpp_on_android_what_i_wish_i_knew_before/) reports device-dependent memory-mapping behaviour for large model files, Android background-process termination during inference, thermal throttling under sustained load, and JNI overhead when streaming tokens one at a time.

**Design consequence:** benchmark the actual handset; start with a small quantized model; batch token callbacks; test cold model load, sustained inference, foreground/background transitions and battery/thermal behaviour. These observations are anecdotal and hardware-specific, not universal performance guarantees.

### Deep-research agents — Reddit r/LocalLLaMA

The [Deep Research Agent discussion](https://www.reddit.com/r/LocalLLaMA/comments/1q1qepk/deep_research_agent_an_autonomous_research_agent/) describes planner, searcher, synthesizer and writer roles, with source scoring and citation output. The thread also raises the value of benchmarking; the author explicitly says the project had not been benchmarked against a commercial deep-research system.

**Design consequence:** the role separation is a useful workflow pattern, but domain/authority scoring is only a triage signal. Require claim-level source locators, contradiction checks and a held-out evaluation rather than trusting a source score or a polished report.

## 10. Revised adoption priorities

The repository already contains substantial work: SQLite source/claim storage, hybrid lexical/optional semantic retrieval, Graphiti projection, an optional LangGraph workflow, deterministic experiment records, a benchmark runner, deterministic world replay, NPC goal selection, ecology and context-aware encounters. Do not rebuild these with new frameworks.

| Priority | Work | Why now | Acceptance test |
|---|---|---|---|
| P0 | Verify the first naturally scheduled Cloudflare/GitHub research cycle | Infrastructure has passed a manual metadata-only test; the first automatic run is still the next operational proof. | Queue job created, runner claims it, records are stored, report artifact exists, and retry/idle behavior is correct. |
| P1 | Extend the memory benchmark with LongMemEval-style cases | Current project metrics do not yet cover the full temporal/update/abstention problem. | Frozen held-out cases for correction, temporal ordering, multi-session recall, contradiction and no-answer; report per-category scores and variance. |
| P1 | Compare the existing claim/evidence schema with RKA and Prior | They offer useful claim lifecycle, research journal, evidence cluster and contradiction patterns. | A mapping document and synthetic fixture prove provenance, review, supersession and historical queries without a second source of truth. |
| P1 | Prototype the Aithena living-world concepts selectively | The current NPC/ecology/encounter foundation lacks a complete persistent social/world lifecycle. | One bounded scenario demonstrates schedules, needs, relationships, local knowledge and event causes with deterministic replay. |
| P1 | Add DiscoveryWorld as a separate optional science benchmark | It tests end-to-end experiment cycles that Science-Gym alone does not cover. | One unit/tutorial task with random and rule-based baselines, fixed seeds, action budget and scored explanatory knowledge. |
| P2 | Test Llamatik v2 on Android | It is already forked and offers a Kotlin/llama.cpp path without requiring the Python stack on the phone. | A tiny local model completes a bounded offline task; memory, latency, battery, process lifecycle and APK size are recorded. |
| P2 | Evaluate grit as a future portable memory backend | It could provide embedded temporal graph search without a server. | Rust Android build, JNI/Kotlin bridge, persistence/restart, export/import, delete/forget and parity tests pass before any migration. |
| P2 | Run the Docling pilot and optional Ragas comparison | Both have clear designs but no adoption evidence yet. | Locator-preserving parser benchmark; paired Ragas run against frozen retrieval outputs and deterministic hard gates. |
| P3 | Evaluate PaperBench-inspired reproduction rubrics | Full replication is expensive, but rubric-based evaluation can strengthen the learning lab. | One small, reproducible task with baseline, held-out evaluation, environment lockfile and human review. |

### What not to add now

- Do not deploy Graphiti and Cognee as competing canonical memories.
- Do not add Qdrant before the existing SQLite lexical/semantic benchmark demonstrates a retrieval gap.
- Do not add Haystack and LlamaIndex as parallel RAG frameworks.
- Do not add CrewAI, Microsoft Agent Framework, Prefect and LangGraph all as primary orchestrators.
- Do not add a heavy Rust graph store or full scientific-discovery dependency to the Cloudflare Worker.
- Do not turn on agent-workforce worker execution yet. Its own README and release gates state that isolated workers, secure dashboard identity, token lifecycle, pre-run budget reservations, provider quotas, rate limits, cancellation/recovery and production observability are outstanding.
- Do not treat free-tier quotas, self-reported benchmark scores, LLM judges or simulated discoveries as guarantees.

## 11. Source and review notes

Primary project and code references:
- [PROJECT-SYSTEM](https://github.com/remynopse-del/PROJECT-SYSTEM)
- [agent-workforce](https://github.com/remynopse-del/agent-workforce)
- [Science-Gym user fork](https://github.com/remynopse-del/Science-gym)
- [Llamatik user fork](https://github.com/remynopse-del/Llamatik)
- [Graphiti user fork](https://github.com/remynopse-del/graphiti)
- [Cognee user fork](https://github.com/remynopse-del/cognee)

External benchmark and project references:
- [PaperBench paper](https://proceedings.mlr.press/v267/starace25a.html)
- [DiscoveryWorld paper](https://arxiv.org/abs/2406.06769)
- [LongMemEval paper](https://arxiv.org/abs/2410.10813)
- [LongMemEval-V2 paper](https://arxiv.org/abs/2605.12493)
- [Aithena](https://github.com/heysuffix/aithena)
- [game-ai-kit](https://github.com/boscocp/game-ai-kit)
- [grit](https://github.com/bofeizhu/grit)
- [Cognee-RS](https://github.com/topoteretes/cognee-rs)
- [RKA Core](https://github.com/rka-project/rka-core)
- [Prior](https://github.com/Agents4Academia-AI/prior)
- [Llamatik](https://github.com/llamatik/llamatik)
- [RunAnywhere SDK license](https://github.com/RunanywhereAI/runanywhere-sdks/blob/main/LICENSE)

Community sources are linked in Section 9. Community comments are anecdotal and may be inaccurate or biased; no single comment is treated as a benchmark result.

This supplement is a targeted review of selected external projects, papers and community discussions. It does not claim a line-by-line audit of every external repository or every one of the user's 100 GitHub repositories. No runtime dependencies, secrets, services or deployment settings are changed by this research document.
