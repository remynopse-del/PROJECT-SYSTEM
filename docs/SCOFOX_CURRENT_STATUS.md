# Scofox current status

**Verified against repository state:** 2026-12-21  
**Repository:** `remynopse-del/PROJECT-SYSTEM`  
**Default branch:** `main`  
**Main commit reviewed:** `302e5e9d26915d36a8effd02ed90aefa9074df22`

This file is the operational status record. It distinguishes code in the repository from services that have actually been deployed and observed running.

## Executive status

**Scofox is a substantial software prototype with a merged cloud-runtime scaffold. It is not yet a continuously running cloud service.**

The real-world System mission and research programme are documented. Local evidence and simulation capabilities exist. The Cloudflare Worker, D1 schema, Cron configuration, durable queue, and GitHub Actions runner are in the repository, and the D1 database identifier is now configured in `cloudflare/wrangler.toml`. The Worker deployment, remote migration state, secrets, and live endpoint remain unverified. No successful scheduled Scofox research cycle has been verified.

## Status by capability

| Capability | Status | What this means |
|---|---|---|
| Mission and safety charter | Implemented/documented | Real-world System ambition is explicit; evidence, consent, human oversight and capability limits remain mandatory. |
| Local evidence/source/claim prototype | Implemented | SQLite-backed source/claim workflow and search exist; a production-grade normalized research ledger and full contradiction graph still need work. |
| Scholarly catalogue ingestion | Implemented, metadata only | Crossref, OpenAlex and arXiv metadata can be queried; this is not full-text research or scientific synthesis. |
| Research planner and bounded agents | Prototype | Proposed plans and agent workflows require review and evaluation. |
| RPG/world simulation | Prototype | Deterministic game mechanics, encounter direction, ecology and NPC behaviours are simulations, not real creatures or environments. |
| LitRPG canon extraction | Permission-gated prototype | Paraphrased mechanics and chapter provenance; coverage and source permissions must be checked per source. |
| Cloudflare Worker/D1 control plane | Merged code, deployment unverified | Worker source, migration, routes, Cron and the owner-supplied D1 database ID are present in `main`. No live endpoint or remote migration is verified. |
| Daily Cron and GitHub Actions runner | Workflow enabled in repository; not operationally verified | Workflow definition exists and is active in GitHub metadata. No successful scheduled run has been confirmed. |
| Persistent offline research | Not running | Requires D1 creation, Worker deployment, secrets, GitHub repository secrets, and an end-to-end test. |
| Full-text synthesis and claim extraction | Not implemented in scheduled runner | Current cloud runner stores bibliographic metadata only and makes zero model calls. |
| Science-Gym benchmark | User-owned upstream fork located; not integrated into PROJECT-SYSTEM | The user's public fork is `remynopse-del/Science-gym`, forked from `Pibborn/Science-gym`. A GitHub comparison found the fork's `main` identical to upstream at review time (zero fork-only commits). It is a separate repository; no adapter, dependency, benchmark execution, or run record is present in PROJECT-SYSTEM main. See the adoption assessment. |
| Earth digital twin | Research direction only | No integrated sensor/satellite pipeline or predictive digital twin is deployed. |
| Mobile System dashboard | Local prototype only | The local web interface exists; secure public/cloud dashboard is not deployed. |

## Repository verification

- The default branch is `main`; this review is current through merge commit `302e5e9d26915d36a8effd02ed90aefa9074df22` (PR #93).
- The Scofox scheduled-research workflow file exists and GitHub reports it as active.
- On the current `main` commit, the Python tests, Python quality matrix, Python quality pilot, Python type-checker comparison, and Cloudflare Worker type-check completed successfully. These CI checks validate code only; they do not prove that the cloud research schedule ran.
- `cloudflare/wrangler.toml` contains the owner-supplied D1 database ID `e9b044a4-04e7-450a-bec5-e9ce40e0c06d`. This is configuration evidence only; it does not prove the remote database exists, migrations were applied, or the Worker was deployed.
- `cloudflare/README.md` still contains outdated setup text claiming the D1 ID is a placeholder and that no database ID exists; it needs to be aligned with the configured ID. The repository connector cannot reveal secret values or verify that required repository secrets are configured.
- The runner is explicitly metadata-only: it queries public catalogue APIs, stores bibliographic records, downloads no article full text, and makes no model calls.
- The user's Science-Gym fork is `https://github.com/remynopse-del/Science-gym`; GitHub identifies `Pibborn/Science-gym` as its parent. Its `main` branch was identical to upstream at review time (no fork-only commits). The benchmark source is available in the fork, but it is not yet wired into PROJECT-SYSTEM or executed as a reproducible benchmark.
- The source tree contains many feature and research branches. Their existence does not mean their work is merged, tested, or part of `main`. Each candidate must be compared with main, reviewed for overlap, and tested before adoption.

## Why offline operation is not active

The following owner-side steps must be completed or independently verified before a live deployment can be claimed:

1. Confirm the Cloudflare account and that the configured D1 database ID belongs to it; do not create a duplicate database.
2. Apply the tracked migrations to the configured D1 database.
3. Configure `SYSTEM_API_TOKEN` and `GITHUB_DISPATCH_TOKEN` as Worker secrets.
4. Add `SCOFOX_CONTROL_URL` and `SCOFOX_API_TOKEN` as GitHub Actions repository secrets.
5. Deploy the Worker explicitly.
6. Test health, authenticated queue operations, metadata ingestion, pause/resume, and recovery with synthetic data.
7. Trigger one manual research cycle and verify the job, stored source records, report artifact, and resulting status.
8. Confirm a scheduled run after the Cron time and verify the D1 queue and audit/report records.

Never paste secrets into chat, commit them, or expose them in logs. Do not create accounts, upgrade plans, or deploy without explicit owner approval. If a legitimate free tier is unavailable, keep the queue paused and preserve local data.

## Immediate engineering priorities

### P0 — Cloud research runtime and persistent learning while owner is away
- Treat cloud setup and end-to-end verification as the first operational milestone. See cloudflare/CLOUD_RESEARCH_RUNTIME_PRIORITY_PLAN.md.
- Keep the Worker as a lightweight scheduler/control plane, D1 as durable memory, and GitHub Actions as the bounded research runner; do not attempt to host a large language model inside the free Worker runtime.
- Extend the current metadata-only runner in stages: lawful open-access discovery, full-text ingestion where permitted, page/section extraction, candidate claim records, contradiction search, and source-grounded reports.
- Add deployment/run verification rather than inferring liveness from workflow existence.
- Finish D1/local adapter contract tests, lease heartbeat/recovery, audit records, rate limits and secure dashboard authentication.
- Make missing credentials fail clearly without losing queued work; pause on quotas and never silently spend.
- Keep model inference/retraining explicitly out of scope until a separate no-cost/privacy/permissions path is verified. Persistent knowledge-base updates are not model retraining.

### P1 — Research memory and evidence ledger
- Stable source identity, canonical URL/DOI, provider IDs, content hash where lawful, version, publication/access dates, rights/access basis and retrieval timestamp.
- Claims with operational definition, scope, source locator, evidence class, support/refutation links, confidence rationale, uncertainty, replication status and falsification criteria.
- Explicit links for duplicate sources, shared evidence chains, contradictions, corrections and superseded claims.
- Preserve negative results and source independence; do not treat repeated reporting of one original source as independent confirmation.

### P1 — Scientific discovery benchmark
- Use the user's existing Science-Gym fork at `https://github.com/remynopse-del/Science-gym` as the benchmark source, after isolated dependency and license review.
- Begin with one simple environment and a transparent random/baseline policy, then compare a bounded agent.
- Store experiment designs, actions, observations, datasets, discovered equations, scoring, code/config versions and random seeds.
- Require reproducibility and held-out evaluation; simulated success does not prove a real-world physical discovery.

### P2 — Full-text research and synthesis
- Add open/licensed full-text retrieval only where rights and provider terms permit.
- Record license, access method, content hash, parser version and precise page/section locators.
- Extract candidate claims with source spans; require evidence review and contradiction search before promotion.
- Respect rate limits, robots/access controls, copyright, privacy and retention rules. Do not bulk-download copyrighted books or papers.

### P1 — Global magic and supernatural-phenomena research
- Expand the research programme worldwide across traditions and reported phenomena: apparitions/hauntings, mediumship, psi claims, near-death/out-of-body experiences, UAP, cryptids, anomalous healing, reincarnation reports, mystical experiences and unexplained physical events.
- Treat South Africa as one region among many; include Africa, Europe, Middle East, Asia, Pacific/Oceania, the Americas, Arctic communities, Indigenous nations and diasporas.
- Preserve local terminology, primary sources, witness/source provenance, sensor data, cultural context, ordinary explanations, contradictory evidence and unresolved data gaps.
- Keep experience reports, historical documentation, cultural interpretation, measurable outcomes and extraordinary causal claims distinct.

### P2 — Real-world learning prototypes
- Build an Earth observation/digital-twin prototype from public, documented datasets with uncertainty and validation.
- Develop non-hazardous, low-cost, supervised experiments only after a paper protocol, safety review and baseline.

## Release gates

A milestone is complete only when:
- code is merged and required tests pass;
- deployment is separately verified, if the milestone claims deployment;
- an end-to-end test demonstrates the user-visible behavior;
- provenance and audit data are retained;
- failures, quota exhaustion and rollback are tested;
- no paid usage or expanded permissions occur without explicit approval.

## Current conclusion

Scofox has a documented mission, a meaningful local prototype, and cloud automation code ready for owner-led setup. It does **not** yet have verified persistent offline operation or a deployed research intelligence loop. The next measurable achievement is a safe, reproducible, end-to-end cloud research cycle that persists while the owner is away—not a claim of model retraining, autonomous intelligence or supernatural capability.

## Review update — 2026-12-21

- PR #93 is merged into `main`; the manual deployment workflow is present and requires the explicit `DEPLOY` confirmation input.
- All five latest main-branch checks after that merge completed successfully: Python tests, Python quality matrix, Python quality pilot, Python type-checker comparison, and Cloudflare Worker type-check.
- The repository currently has one open pull request (#72) and 87 branches. Branch presence is not adoption; candidate work must be compared with current `main` and tested before merging.
- The configured D1 ID is present in Wrangler configuration. No deployment workflow run or successful scheduled research run has been verified in the latest Actions history inspected.
- The connector cannot inspect GitHub secret values; the owner must verify secret names/configuration in repository settings without sharing their values.
