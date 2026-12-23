# Adoption execution status

**Branch:** `implementation/memory-evaluation-and-adoption`  
**Scope:** safe, reviewable implementation of the selected research recommendations.  
**Safety boundary:** no production secrets, paid services, model downloads, new runtime dependencies, deployment changes, or autonomous worker execution are introduced by this branch.

## Verified before implementation

- The repository's existing Python test and quality workflows completed successfully for commit `160bbd12abb4b05437b6bb7179533fc205cd87dc`.
- The scheduled research workflow exists and is enabled (`active`).
- The workflow is configured for a daily 08:05 UTC schedule and requires the repository secrets `SCOFOX_CONTROL_URL` and `SCOFOX_API_TOKEN`.
- GitHub Actions currently reports **zero runs triggered by the `schedule` event** for this repository. A successful push/manual run is not proof that the cron has executed.
- The repository's cloud README records a successful manual metadata-only cycle (15 metadata records, five each from Crossref, OpenAlex and arXiv), but the first naturally scheduled cycle remains unverified.
- Existing benchmark code compares baseline and candidate outputs, and `tools/learning_benchmark.py` scores multi-session learning runs. It already checks retrieved episode IDs against the IDs available to each task.
- The canonical knowledge store is SQLite with source records, claim records, support/contradiction/context links and exact locators. Keep it canonical; do not create a second production memory store.

## Implemented in this branch

### 1. Synthetic memory evaluation set

`tests/fixtures/memory_temporal_cases.jsonl` contains eight original synthetic cases covering:
- direct recall;
- multi-session reasoning;
- correction and knowledge updates;
- temporal preference changes;
- conflicting reports with different verification status;
- correct abstention;
- source/episode provenance;
- fiction-versus-reality boundaries.

The cases are not copied from LongMemEval. They are a small PROJECT-SYSTEM-specific starter set inspired by the benchmark's task categories. The `development` and `held_out` labels are provisional until a human reviewer freezes the split. The fixture contains synthetic episodes only and no personal user records or copyrighted book text.

### 2. Evaluation protocol

Run each strategy against the same task manifest and record predictions separately from the task definitions. Feed result rows to `tools/learning_benchmark.py` using:
- `task_id`, `memory_strategy`, `expected`, `predicted`;
- `available_episode_ids` from the case's `episodes`;
- `retrieved_episode_ids` from the strategy's actual retrieval trace;
- `split` from the case;
- optional latency/token counts and baseline predictions.

Do not copy the expected answer into the model prompt. Keep held-out cases inaccessible to prompt construction and tuning. Report accuracy and held-out accuracy by category, retrieval provenance, abstention, negative transfer, latency and token use separately. Do not collapse them into one score. The current scorer's exact-match answer metric is intentionally a baseline; semantic evaluation requires human adjudication and must not replace provenance checks.

## Remaining adoption work and acceptance gates

### P0 — scheduled research operations
1. Observe a real scheduled run from GitHub Actions with event `schedule`.
2. Confirm the Cloudflare queue contains the expected idempotent job, the runner claims it, and the artifact is produced.
3. Verify D1 records and retry/lease behavior without exposing tokens or private payloads.
4. If there is still no scheduled run after the next cron window, inspect workflow enablement, default-branch placement, GitHub schedule restrictions and the cron timezone. Do not manually label it a scheduled success.

### P1 — memory and evidence
1. Have a human reviewer freeze the synthetic development/held-out split.
2. Add at least 20 more original synthetic cases after the scorer and runner contract are stable.
3. Add cases for stale facts, source corrections, duplicate evidence lineage, partial evidence, and retrieval of an outdated preference.
4. Run no-memory, current-SQLite and candidate strategies on identical cases with fixed prompts, model versions, seeds and budgets.
5. Require exact source/episode provenance for all retrieved memories; a retrieval result cannot establish truth or permission.

### P1 — scientific discovery
1. Evaluate DiscoveryWorld separately from Science-Gym; do not conflate simulator success with real-world discovery.
2. Start with one small tutorial task and fixed random seeds.
3. Compare random and rule-based baselines before testing an LLM agent.
4. Record task completion, relevant experiment actions, explanatory knowledge, action budget and failures.
5. Keep simulator dependencies out of the Cloudflare Worker and core package.

### P1 — living-world/NPC simulation
1. Retain deterministic goal selection as the authority for state-changing actions.
2. Prototype one bounded scenario with schedules, needs, relationships, faction agendas and local knowledge.
3. Add event-sourced persistence and replay tests before adding complexity.
4. Require each non-idle action to expose its causal reasons and validated action payload.
5. Use LLMs only to draft optional dialogue after action selection; dialogue must not mutate game state.
6. Evaluate Aithena, game-ai-kit, Beehave and LimboAI as references, not bundled dependencies. Verify exact Godot/Android compatibility before importing native modules.

### P2 — Android local inference
1. Build a separate proof of concept against the user's Llamatik fork; compare RunAnywhere only if Llamatik fails a required capability.
2. Test on the actual Android handset with a small quantized model.
3. Measure cold load, steady-state tokens/second, peak memory, APK size, thermal behaviour, battery use and foreground/background survival.
4. Start with inference only and a tiny read-only local tool allowlist.
5. Never embed `SYSTEM_API_TOKEN` or any server credential in the APK. Remote access requires user-specific authentication and short-lived scoped credentials.

### P2 — parser and RAG evaluation
- **Docling:** run the already documented isolated fixture pilot; keep the current EPUB spine/href index authoritative unless exact locator fidelity is proven.
- **Ragas:** use only as optional model-judged diagnostics against frozen retrieval outputs. Deterministic source IDs, citation locators, contradiction checks and abstention gates remain authoritative.
- **grit:** treat as an exploratory embedded temporal-memory prototype. Require Android compilation, persistence, restart, export/import, delete/forget and parity tests before any migration.
- **Qdrant/Cognee/LlamaIndex:** remain deferred until a measured gap exists; no second source of truth.

### P3 — reproduction-style evaluation
Use a small PaperBench-inspired rubric for one permission-cleared, reproducible task. Do not add the full expensive benchmark to routine CI.

## Status vocabulary

- **Verified:** directly observed in the connected service or passing test run.
- **Implemented:** committed to this branch, but not yet merged or deployed.
- **Planned:** acceptance criteria exist; no execution evidence yet.
- **Blocked:** requires user-owned hardware, an authenticated Cloudflare dashboard, human review, or a service credential that must not be requested in chat.

This branch is intentionally a first safe implementation slice. It does not claim the remaining hardware, Cloudflare or scientific-discovery experiments have been run.


### 3. Executable manifest validation and scorer improvements

- Run `python tools/validate_memory_cases.py tests/fixtures/memory_temporal_cases.jsonl` to validate the task manifest before an experiment.
- The validator rejects duplicate task/episode IDs, invalid splits, malformed episode records, unordered turns and required evidence IDs that are not present in the case.
- The existing `tools/learning_benchmark.py` now reports per-category accuracy and held-out accuracy. When result rows include both `should_abstain` and `abstained`, it also reports abstention accuracy, precision, recall, false abstentions and missed abstentions.
- The scorer still validates that retrieved episode IDs were available to the task. It does not claim semantic truth or source authority.
- Regression tests cover these metrics and validation failures. The latest CI run for commit `d26e49ee835f87ce32ecbf7782d2073cf2ddedeb` completed successfully across the Python tests, Python quality pilot, Python type-checker comparison, and Python quality matrix. This verifies the branch's automated checks; it does not replace handset testing or human review.


### 4. Live Cloudflare operational inspection (2026-12-21)

A read-only inspection of the signed-in Cloudflare dashboard confirmed:
- Worker `scofox-control-plane` is deployed to production and marked Ready, with 100% traffic on the active version.
- 23 invocations and zero observed errors were reported for the preceding 24 hours.
- D1 database `scofox-system-db` is active, with five tables, 65 queries and 77.82 kB storage reported for the preceding 24 hours.
- The daily cron trigger `0 8 * * *` is configured, but the Cron Events page showed no scheduled invocations during the preceding week. The next run was listed for 2026-12-22 08:00 UTC.
- Workers Logs and Workers Traces were both disabled at inspection time.

This is dashboard evidence, not proof that the next scheduled run will succeed. The next acceptance gate is to verify a naturally triggered cron event, queue claim, completed runner job, and corresponding D1 records. Enablement of additional observability is a separate operational change and should be reviewed before changing production settings.
