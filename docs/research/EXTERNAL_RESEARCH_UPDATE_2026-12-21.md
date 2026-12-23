# External research update — 21 December 2026

**Scope:** new upstream checks for Android inference, Godot NPC tooling, scientific-discovery evaluation and scheduled workflow reliability. This is a research/adoption update, not a claim that these dependencies have been integrated or run on the user's phone.

## Findings that change the earlier recommendations

### Android local inference

**Llamatik remains the first candidate, but pin the current upstream API and test its Android native build before choosing it.**

- Upstream: https://github.com/llamatik/Llamatik
- Release notes: https://github.com/llamatik/Llamatik/releases
- The upstream README documents Llamatik 2.x as a Kotlin Multiplatform SDK with separate inference core, higher-level SDK and agent platform artifacts.
- The 2.0 migration changes the inference artifact from `com.llamatik:library` to `com.llamatik:core`; the README says the bridge APIs remain compatible.
- The latest release visible during this review is v2.1.0 (20 October 2026). Its notes include Android arm64-v8a CPU variants and runtime selection of the best variant.
- The user already has a fork. Compare that fork's commit to upstream v2.1.0 and test its actual Android build before copying any integration code.
- Do not begin with the full agent platform. Start with the inference bridge only, one tiny local model, explicit memory limits and no tools.

**RunAnywhere is a credible alternative, not a second required dependency.**

- SDK: https://github.com/RunanywhereAI/runanywhere-sdks
- Android app: https://github.com/RunanywhereAI/runanywhere-android
- The SDK README currently lists Kotlin Android as stable, Android API 24+, and a unified C++ core with runtime capability discovery. The published SDK line shown during this review is 0.20.37.
- Its capability registry is useful: check what is actually available on the device instead of assuming that an enum or API exists means a backend is installed.
- RunAnywhere's own Android app provides a physical-device reference for offline GGUF inference and on-device benchmarks.
- Before adoption, inspect the exact license terms and transitive/native binary size, then compare one identical model and prompt set against Llamatik.

**Phone performance evidence is highly device-dependent.**

A Reddit user report describes llama.cpp running a 1B Q4 model on an Android 15 handset with 7.5 GB RAM at around 6 tokens/s; another user reported a different 1B Q4 result that slowed as context accumulated. These are anecdotal self-reports, not controlled benchmarks:
https://www.reddit.com/r/LocalLLaMA/comments/1rm9f1m/running_a_local_llm_on_android_with_termux_no/

Required device test matrix:
1. Cold model load and peak resident memory.
2. First-token latency and sustained tokens/s at short, medium and long contexts.
3. Thirty-minute thermal/throughput soak.
4. Background/foreground transition and Android process reclaim.
5. Battery draw, model storage, APK/AAB size and crash recovery.
6. Offline test with Wi-Fi and mobile data disabled.

Do not pick a model by parameter count alone. Quantization, context length, KV cache, native backend, memory pressure and thermal throttling can change the result substantially.

### Godot NPC decision systems

**Best next step for this Android/Godot 4.7.2 project: prototype with GDScript-first Beehave, not a C++ addon.**

- Beehave: https://github.com/bitbrain/beehave
- Release notes: https://github.com/bitbrain/beehave/releases
- v2.9.3 is documented as compatible with Godot 4.7 and includes lifecycle fixes for addon load/unload and singleton conflicts. This is the lowest-friction candidate for a small mobile project.
- Keep the current deterministic goal selector as the authoritative action chooser. Beehave should be tested as a way to structure sequences/conditions, not replace the world rules or deterministic simulation.

**LimboAI is technically viable but heavier.**

- https://github.com/limbonaut/limboai
- v1.8.1 release notes show builds targeting Godot 4.7.2, including an Android library asset. The Android library archive shown in the release is approximately 207 MB.
- LimboAI offers behaviour trees, hierarchical state machines, a visual editor and GDScript task authoring, but its native extension/build distribution is a significant mobile packaging consideration.
- Do not add it unless Beehave or the native GDScript implementation cannot meet a demonstrated need. Confirm the final exported app size, ABI coverage and licensing before any use.

**Aithena has matured into a substantial living-world reference.**

- https://github.com/heysuffix/aithena
- Current README identifies v2.0.2, modular C++17 NPC/world/social systems, optional Lua/C bindings, typed events, serialization, LOD, schedules, memory, needs, relationships, factions, economy and quests.
- Its README reports 218 core tests plus 8 C ABI tests.
- This is a valuable architecture and test-design reference for persistent NPCs, evidence paths, gossip/correction, local knowledge and world simulation. It is not a drop-in Android/GDScript dependency. Use it to inform requirements and test cases, not to add a C++ build burden to the game.

**NPC implementation acceptance gates**
- Seeded deterministic simulation and replay.
- NPC knowledge remains local; no omniscient global memory.
- Rumours and observations remain distinct from verified facts.
- Decisions expose matched conditions, goal, score and validated action.
- Schedule/relationship/faction changes are events that can be replayed.
- LLM output may draft dialogue but cannot mutate state or bypass action validation.
- Mobile frame-time and memory budgets are measured with many NPCs, not guessed.

### Scientific-discovery benchmarks

**DiscoveryWorld and Science-Gym test different capabilities; keep both separate.**

- DiscoveryWorld: https://github.com/allenai/discoveryworld
- Science-Gym: https://github.com/Pibborn/Science-gym
- DiscoveryWorld is a NeurIPS Datasets & Benchmarks 2024 Spotlight virtual environment for scientific discovery. Its task/world setup emphasizes investigation, experimentation and explaining discovered mechanisms.
- Science-Gym is a narrower equation-discovery testbed with prescribed experiment/action interfaces and simulated physical/epidemiological environments.
- Neither benchmark proves real-world scientific discovery. Results must be labelled simulation and never inserted into the empirical evidence ledger as real-world findings.
- Start with one small DiscoveryWorld task and one Science-Gym environment, CPU-only, fixed seeds, strict action budgets, random and hand-coded baselines. Add an LLM policy only after the deterministic adapter and metrics work.

### Research-agent workflow

**STORM remains a research-process reference, not a new core dependency.**

- https://github.com/stanford-oval/storm
- STORM's documented workflow separates broad question generation/research, outline construction, evidence-based drafting and polishing. It also notes that its output generally needs editing before publication.
- Borrow multi-perspective question generation, source gathering before writing and outline-first synthesis. Keep PROJECT-SYSTEM's source/claim ledger and exact locators authoritative; a polished report is not evidence.

### GitHub scheduled workflow reliability

Official documentation:
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- https://docs.github.com/en/actions/how-tos/troubleshoot-workflows
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax

Important operational details:
- Scheduled workflows run only from the default branch.
- Public-repository schedules are automatically disabled after 60 days without repository activity.
- Scheduled runs can be delayed or dropped under load; GitHub specifically warns about load at the start of an hour.
- A scheduled workflow can stop running even while still enabled if the account associated with its schedule is suspended/deleted/deprovisioned.
- A feature-branch workflow file does not test the cron trigger.

PROJECT-SYSTEM already runs its GitHub runner at 08:05 UTC rather than exactly on the hour, and its workflow supports `repository_dispatch` as well as `schedule`. The Cloudflare 08:00 enqueue plus a 08:05 runner is a reasonable design. The remaining missing evidence is an actual `schedule` event run and confirmation of the queue claim/artifact/D1 result. Do not manually dispatch and call that a scheduled success.

## Revised adoption decisions

| Area | Decision |
|---|---|
| Android inference | Test existing Llamatik fork against upstream v2.1.0 first; RunAnywhere only as comparison/fallback. |
| Godot behaviour trees | Beehave v2.9.3 is first prototype candidate for Godot 4.7.2. |
| Godot native AI | LimboAI is a fallback; native package size makes it a later decision. |
| Living-world design | Use Aithena v2.0.2 as a design/test reference, not a dependency. |
| Science | Add a bounded DiscoveryWorld adapter separately from Science-Gym. |
| Research synthesis | Borrow STORM's research workflow; do not replace source ledger. |
| Scheduled operations | Keep Cloudflare enqueue + GitHub dispatch/schedule; add observability only after checking current queue/heartbeat implementation. |

## Evidence quality

- Upstream README/release notes and official GitHub documentation are primary sources for the stated project capabilities and release compatibility.
- Reddit phone-performance numbers are anecdotal user reports and must not be used as expected performance guarantees.
- No Android build, phone benchmark, DiscoveryWorld task, Science-Gym run, Docling conversion, Ragas judge run or scheduled Cloudflare cron was executed as part of this research update.


### Direct check of the user's Llamatik fork

The fork comparison was completed after the research note was drafted:

- User fork `remynopse-del/Llamatik` main is at `3c631753a19352b1fafb8a7c6c73ec3303f4a98f`.
- Upstream `llamatik/Llamatik` main is one commit ahead at `99f7c75bdda21918af9eeeaa2f89e340f1c01373`.
- The upstream commit is signed and adds KV-cache reuse across chat turns plus context-window eviction, along with tests and chat lifecycle fixes.
- I created a draft sync PR in the user's fork: https://github.com/remynopse-del/Llamatik/pull/1
- The PR is not merged. Its 13-file patch must pass upstream tests and an Android arm64 build, then be exercised on the actual handset. Retained KV cache can improve repeated-turn processing but also keeps native context memory allocated, so memory and thermal measurements remain mandatory.
