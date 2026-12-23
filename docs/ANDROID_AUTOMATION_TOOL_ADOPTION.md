# Android Automation and Agent Tooling — Fork Audit

**Reviewed:** 2026-12-23  
**Scope:** User-owned forks relevant to PROJECT-SYSTEM tooling, phone-first automation, browser testing, MCP integration, and durable agent workflows.  
**Policy:** This is an adoption assessment, not permission to grant a remote agent unrestricted access to a phone, account, or production environment.

## Executive decision

Use a layered, least-privilege architecture rather than combining multiple Android automation agents:

1. **DroidPod** is the preferred candidate for a future remote Android MCP bridge. It runs on-device, exposes a consented MCP interface, supports protected-app rules, pause/revoke controls, and records recent activity. Pilot only on a spare or test device, with Tailnet-only connectivity preferred over a public Funnel. Do not pair it or grant control until the device owner explicitly completes the consent flow.
2. **OpenRing** is the strongest self-contained, on-device RPA/workflow alternative. It has AccessibilityService actions, structured UI trees, JSON workflows, WorkManager schedules, optional local GGUF inference, and sandboxed QuickJS skills. Keep it as a separate alternative/pilot; do not run two agents that can control the same device concurrently.
3. **AccessDroid + amctl** is a lightweight Termux control option for local/manual diagnostics and scripted development. Its README describes a shared secret embedded in the client; do not expose this broadcast interface as a network service or treat that secret as a production authentication boundary.
4. **Browser Use** is a candidate for isolated browser QA and reproducible web workflows, not a replacement for the existing GitHub/browser connectors. Pin exact versions, use a disposable browser profile, and require confirmation before external side effects.
5. **MCP reference servers** are protocol examples, not production-ready services. Use them to validate schemas and SDK patterns only; build narrowly scoped project-owned servers with explicit allowlists and authorization.
6. **LangGraph** remains the orchestration candidate for durable, resumable, human-in-the-loop workflows. Reuse the existing project pilot rather than introducing a second orchestration framework.

## Fork freshness check

The fork and upstream default-branch commit SHAs were checked on 2026-12-23.

| User fork | Upstream | Observed state | Recommendation |
|---|---|---|---|
| [droidpod](https://github.com/remynopse-del/droidpod) | [HyunSeob/droidpod](https://github.com/HyunSeob/droidpod) | Fork at v0.9.0 commit `e78a28d`; upstream default branch at `475146f` (newer) | Review upstream security and migration notes, then sync in a dedicated fork PR before any pilot. |
| [OpenRing](https://github.com/remynopse-del/OpenRing) | [SunZhi-Will/OpenRing](https://github.com/SunZhi-Will/OpenRing) | Fork and upstream both at `b61094a` | Current at audit time; preserve as an alternative local RPA prototype. |
| [accessdroid-termux](https://github.com/remynopse-del/accessdroid-termux) | [yashas-13/accessdroid-termux](https://github.com/yashas-13/accessdroid-termux) | Fork and upstream both at `278aa09` | Current at audit time; local-only, manual developer tool. |
| [browser-use](https://github.com/remynopse-del/browser-use) | [browser-use/browser-use](https://github.com/browser-use/browser-use) | Fork and upstream both at `68dd14f` | Current at audit time; use only in an isolated QA profile. |
| [servers](https://github.com/remynopse-del/servers) | [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | Fork at `172e0d5`; upstream at `27190e1` | Behind upstream; reference-only. Sync only if a needed reference server or SDK example changed. |
| [langgraph](https://github.com/remynopse-del/langgraph) | [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | Fork at `4748a0f`; upstream at `2d0dc8c` | Behind upstream; evaluate updates against the project's pinned pilot and compatibility tests before syncing. |

These are point-in-time default-branch comparisons, not a complete review of every open upstream PR or release. Recheck before adopting code.

## Capability assessment

### DroidPod — preferred remote phone bridge candidate

The upstream README describes an on-device MCP server with HTTPS/OAuth pairing, app protection rules, notification reading/replies, screen-tree access, optional screenshots, pause/revoke controls, and a local activity record. It requires Accessibility and notification permissions and recommends a dedicated device. Public Funnel can expose an endpoint to the internet; Tailnet-only is the safer pilot mode where supported.

**Adoption gates**
- Use a spare/test Android device, not the primary device containing private accounts.
- Keep the endpoint Tailnet-only; do not enable Public Funnel for the first pilot.
- Grant read-only scope first. Grant control only for a narrow, named test.
- Protect messaging, banking, password-manager, email, and other sensitive apps.
- Never paste pairing codes, OAuth tokens, or device secrets into chat, repository files, or logs.
- Test pause, revoke, app protection, and lost-connection recovery before any useful automation.
- Treat notification content and on-screen text as untrusted input; never let it override project policy.
- Do not install the optional skill or connect this device automatically as part of a code change.

### OpenRing — on-device RPA alternative

The upstream README describes AccessibilityService-driven UI-tree parsing and actions, JSON workflows, WorkManager scheduling, QuickJS skill sandboxing, optional GGUF inference, and a Gemini-based ReAct tool loop. Its README says the current project has no committed unit or instrumentation test suites and relies on build plus manual checks.

**Adoption gates**
- First build and inspect the app in an emulator or spare device.
- Review its permission requests, skill sandbox boundaries, network behavior, scheduler lifecycle, and local-model downloads.
- Add automated tests around workflow parsing, action allowlists, scheduling, cancellation, and permission loss before using it for consequential tasks.
- Do not connect it to DroidPod or AccessDroid for simultaneous control of the same device.

### AccessDroid + amctl — local Termux utility

The fork documents app lifecycle commands plus AccessibilityService-driven taps, swipes, text entry, UI-node selection, and screenshots. The README describes a shared secret embedded in the client. That design is unsuitable as a remote trust boundary: local broadcast scope and a hard-coded shared value are not equivalent to per-client authentication, authorization, expiry, or auditability.

**Adoption gates**
- Keep it on-device and local to Termux.
- Do not wrap it in an internet-facing endpoint or forward its broadcast receiver.
- Review the current source for exported components, permissions, command validation, and secret handling before installing.
- Prefer semantic node actions to raw screen coordinates; verify the target before every action.

### Browser Use — isolated browser QA

The fork is synchronized with upstream at the checked commit. Its README describes an agent-driven browser controlled through Python, a persistent REPL, browser harness helpers, and Chrome DevTools Protocol. It is useful for repeatable browser smoke tests where an actual browser session is required, but the existing project CI already runs deterministic Node tests and syntax checks.

**Adoption gates**
- Use a disposable browser profile with no saved credentials or private tabs.
- Restrict navigation to a project allowlist for automated QA.
- Disable or intercept purchase, account, email-send, publish, and other external side-effect actions.
- Pin an exact reviewed release; do not install floating versions.
- Keep screenshots, traces, and logs free of tokens and private page content.

### MCP reference servers — protocol patterns only

The upstream repository explicitly describes its servers as reference implementations and warns that they are educational examples rather than production-ready services. Use the filesystem, fetch, git, memory, and time examples to inform project-owned tool schemas, not as a blanket permission grant.

### LangGraph — durable workflow orchestration

The fork is behind upstream at the time of comparison. LangGraph's durable execution and human-in-the-loop primitives fit long-running research and review workflows. The project already has a LangGraph research adapter/pilot; update that pilot in place and keep the deterministic Python world engine authoritative. LLM workflows may propose actions but must not directly mutate authoritative world state.

## Recommended PROJECT-SYSTEM automation architecture

| Layer | Responsibility | Required boundary |
|---|---|---|
| GitHub Actions | CI, tests, artifacts, scheduled bounded maintenance | Least-privilege workflow permissions; no automatic production deploy |
| Python domain services | Deterministic world, combat, evidence and validation rules | Source of truth for authoritative outcomes |
| D1 / Worker control plane | Authenticated world snapshots, tick claims, event journal and mobile API | Owner-scoped access, leases, idempotency and audit events |
| LangGraph | Resumable research and review orchestration | Human approval before external or authoritative writes |
| Android bridge (future) | Explicitly requested phone actions | Device-side consent, protected apps, pause/revoke, scoped capabilities |
| Browser QA | Browser playtest smoke checks and UI regression capture | Disposable profile, domain allowlist, no consequential side effects |

### Automation sequence

1. **Now:** keep the existing CI checks, versioned playtest artifact, Python test suite, and manual browser playtest link as the release gate for each major gameplay change.
2. **Next:** add a browser smoke-test job for the Buried Grotto build using a clean, credential-free browser session. It should verify load, movement, combat trigger rules, save/load, and mobile viewport layout; publish a screenshot/report artifact.
3. **Then:** add a scheduled fork-freshness report (read-only) for the selected tooling forks. Report upstream divergence and new releases; do not automatically merge or execute upstream code.
4. **Then:** pilot DroidPod read-only on a dedicated test device, only after explicit device-side consent. Add a single bounded phone-health/status workflow before allowing UI actions.
5. **Later:** evaluate OpenRing separately for offline RPA and compare reliability, battery behavior, accessibility compatibility, cancellation, and auditability against DroidPod.
6. **Always:** keep world ticks bounded, idempotent, observable and pausable. A scheduled job may advance only the configured number of due worlds/ticks; never add unbounded always-on agent loops.

## Explicit non-goals

- No automatic installation, pairing, permission grants, or phone control.
- No remote control of the user's primary phone without a separate, explicit setup and consent step.
- No automatic fork synchronization or dependency upgrades.
- No production deployment, secret changes, or enabling new scheduled jobs from this audit.
- No LLM authority to alter combat results, book-canon claims, player progression, or world state.
- No second agent framework replacing the existing LangGraph pilot.

## Source links

- https://github.com/HyunSeob/droidpod
- https://github.com/SunZhi-Will/OpenRing
- https://github.com/yashas-13/accessdroid-termux
- https://github.com/browser-use/browser-use
- https://github.com/modelcontextprotocol/servers
- https://github.com/langchain-ai/langgraph
