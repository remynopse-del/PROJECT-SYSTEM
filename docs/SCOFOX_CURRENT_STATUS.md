# Scofox current status

**Verified:** 2026-12-21 against GitHub, Cloudflare dashboard, Workers Builds, and a successful GitHub Actions research run.  
**Repository:** `remynopse-del/PROJECT-SYSTEM`  
**Default branch:** `main`  
**Latest reviewed deployment commit:** `0af80e7660b71c8f18df73cfba90751e53113e6c`

This is the operational status record. It distinguishes code in the repository from services actually deployed and observed running.

## Executive status

**Scofox now has a live Cloudflare control plane and a verified end-to-end metadata research cycle.** The production Worker is deployed at [scofox-control-plane.remynopse.workers.dev](https://scofox-control-plane.remynopse.workers.dev). Its public health endpoint returned HTTP 200 with D1 reachable. The D1 database exists, its initial migration is applied, runtime/API secrets are configured, and the GitHub Actions runner completed a manual research cycle that stored 15 bibliographic records.

The daily schedule is configured but its first scheduled run has not yet been observed. The cloud runner remains metadata-only: it does not download full text, make model calls, synthesize research, or retrain a model.

## Verified deployment

| Component | Verified state |
|---|---|
| Cloudflare Worker | `scofox-control-plane` deployed; URL: https://scofox-control-plane.remynopse.workers.dev |
| Latest Worker version | `febd6ea4-82b5-42e8-87c9-55d1e8739cb2` |
| Worker health | `GET /health` returned HTTP 200: `{"status":"ok","service":"scofox-control-plane","storage":"reachable"}` |
| D1 database | `scofox-system-db`, ID `54b9cd55-d839-4318-aa81-c3e75d91148a` |
| D1 schema | `0001_initial.sql` applied successfully; latest deploy reports no pending migrations |
| Worker bindings | `DB`, `AI`, `CHAT_MODEL`; repository configuration no longer needs a GitHub dispatch token |
| Worker secret | Encrypted production secret `SYSTEM_API_TOKEN` configured |
| GitHub repository secrets | `SCOFOX_CONTROL_URL` and `SCOFOX_API_TOKEN` configured; values remain masked |
| Deployment | Cloudflare Workers Builds connected to only `remynopse-del/PROJECT-SYSTEM`, branch `main`, root `cloudflare` |
| Build token | `PROJECT-SYSTEM-WORKERS-BUILDS`, narrowed to Account Settings Read, D1 Edit, Workers Scripts Edit, User Details Read, and Memberships Read; no Zone policy |
| Preview exposure | `preview_urls = false`; Workers Builds preview builds disabled |
| Monthly spend | No paid upgrade or paid service was initiated |

## End-to-end research test

GitHub Actions run [#50798230853](https://github.com/remynopse-del/PROJECT-SYSTEM/actions/runs/50798230853) completed successfully on 2026-12-21.

- Trigger: manual `workflow_dispatch` on `main`.
- Job: `research`, success.
- Research topic: `agent reliability evaluation and tool use`.
- Providers: Crossref 5, OpenAlex 5, arXiv 5.
- Candidate records: 15.
- Stored in D1: 15 inserted, 0 duplicates.
- Provider failures: none.
- Evidence class: bibliographic metadata only.
- Full text downloaded: no.
- Model calls: 0.
- Artifact: `scofox-research-report-50798230853` (30-day retention).

The runner authenticated to the Worker, created/claimed/completed a durable queue job, and ingested source metadata. This verifies the shared API secret and authenticated D1 write path.

## Scheduled operation

- Cloudflare Cron Trigger: daily at **08:00 UTC**; enqueues an idempotent `research.metadata` job in D1.
- GitHub Actions schedule: daily at **08:05 UTC**; claims and processes the queued job.
- The Worker no longer requires a GitHub personal access token or repository-dispatch credential. The GitHub runner uses its own schedule, so no `GITHUB_DISPATCH_TOKEN` is required.
- The manual end-to-end run succeeded. The first naturally scheduled run is still pending verification.

## Status by capability

| Capability | Status | What this means |
|---|---|---|
| Mission and safety charter | Implemented/documented | Evidence, consent, human oversight and capability limits remain mandatory. |
| Local evidence/source/claim prototype | Implemented | SQLite-backed source/claim workflow and search exist; a production-grade normalized research ledger and full contradiction graph still need work. |
| Scholarly catalogue ingestion | Implemented, metadata only | Crossref, OpenAlex and arXiv metadata are queried by the scheduled runner. This is not full-text research or scientific synthesis. |
| Research planner and bounded agents | Prototype | Plans and agent workflows require review and evaluation. |
| RPG/world simulation | Prototype | Deterministic game mechanics, encounters, ecology and NPC behaviours are simulations. |
| LitRPG canon extraction | Permission-gated prototype | Paraphrased mechanics and chapter provenance; source permissions and coverage must be checked. |
| Cloudflare Worker/D1 control plane | Deployed and health-checked | Live Worker, D1 binding, schema migration, secrets and authenticated API path verified. |
| GitHub Actions research runner | Manual end-to-end run successful | One manual run stored 15 records. The first scheduled run remains to be observed. |
| Persistent offline research | Scheduled, pending first automatic run | Cloudflare queues work daily; GitHub Actions is scheduled five minutes later to process it. |
| Full-text synthesis and claim extraction | Not implemented in scheduled runner | Current cloud runner stores bibliographic metadata only and makes zero model calls. |
| Science-Gym benchmark | User-owned upstream fork located; not integrated | No adapter, benchmark execution, or run record is present in PROJECT-SYSTEM main. |
| Earth digital twin | Research direction only | No integrated sensor/satellite pipeline or predictive digital twin is deployed. |
| Mobile System dashboard | Local prototype only | The local web interface exists; secure public/cloud dashboard is not deployed. |

## Repository verification

- The latest reviewed deployment commit is `0279f202fd22997930097f92e05e0633b7182150`; related commits schedule the GitHub runner at 08:05 UTC and remove the GitHub dispatch-token dependency.
- Cloudflare Workers Builds deploys from `main`, root directory `cloudflare`; type-check and production deploy succeeded.
- The deploy command applies D1 migrations remotely before deploying the Worker.
- The narrowed build token was tested with a fresh production build; D1 migration and Worker deployment both succeeded without permission errors.
- The current cloud research runner queries public scholarly catalogue APIs, stores bibliographic metadata, downloads no article full text, and makes no model calls.
- The GitHub Actions artifact preserves the run report for 30 days; source metadata and queue state persist in D1.
- Feature/research branches are not automatically adopted. Compare, review, and test candidate work before merging.

## Security and credential status

- The active Cloudflare build token is scoped to the single account and has five permissions: Account Settings Read, D1 Edit, Workers Scripts Edit, User Details Read, Memberships Read. No Zone policy remains.
- The exposed credential previously pasted in chat, ending `121c`, did **not** appear in the current Cloudflare account's token list. Its origin/revocation elsewhere could not be verified; treat it as compromised and revoke it wherever it was issued.
- Never paste secrets into chat, commit them, or expose them in logs. The shared system API secret is stored only as a Cloudflare encrypted Worker secret and GitHub encrypted repository secret.
- Never embed `SYSTEM_API_TOKEN` in Android JavaScript, local storage, a PWA bundle, or a URL. Before direct browser/mobile access, add Cloudflare Access or another user-specific authentication/session layer, scoped roles, CSRF protection, audit events, and rate limiting.

## Remaining engineering priorities

### P0 — Verify the first automatic daily run
- Confirm Cloudflare enqueues the daily job at 08:00 UTC and GitHub Actions claims it at 08:05 UTC.
- Verify queue completion, stored records, report artifact, and retry behaviour.
- Keep the current free-tier limits visible; pause on quota exhaustion and never silently spend.

### P1 — Research memory and evidence ledger
- Stable source identity, canonical URL/DOI, provider IDs, content hash where lawful, version, publication/access dates, rights/access basis and retrieval timestamp.
- Claims with operational definition, scope, source locator, evidence class, support/refutation links, confidence rationale, uncertainty, replication status and falsification criteria.
- Explicit links for duplicates, shared evidence chains, contradictions, corrections and superseded claims.
- Preserve negative results and source independence; repeated reporting of one source is not independent confirmation.

### P1 — Scientific discovery benchmark
- Review the user's Science-Gym fork at `https://github.com/remynopse-del/Science-gym` for dependency isolation and license compatibility.
- Start with one simple environment and a transparent random/baseline policy, then compare a bounded agent.
- Store experiment designs, actions, observations, datasets, discovered equations, scoring, code/config versions and random seeds.
- Require reproducibility and held-out evaluation; simulated success does not prove a physical discovery.

### P2 — Full-text research and synthesis
- Add open/licensed full-text retrieval only where rights and provider terms permit.
- Record license, access method, content hash, parser version and precise page/section locators.
- Extract candidate claims with source spans; require evidence review and contradiction search before promotion.
- Respect rate limits, robots/access controls, copyright, privacy and retention rules.

### P1 — Global magic and extraordinary-claims research
- Study reports across cultures and regions while preserving local terminology, primary sources, provenance, cultural context, ordinary explanations, contradictory evidence and data gaps.
- Keep experience reports, historical documentation, cultural interpretation, measurable outcomes and extraordinary causal claims distinct.

### P2 — Real-world learning prototypes
- Build an Earth-observation/digital-twin prototype from public, documented datasets with uncertainty and validation.
- Develop non-hazardous, low-cost, supervised experiments only after a paper protocol, safety review and baseline.

## Release gates

A milestone is complete only when code is merged and tested; deployment is separately verified when claimed; end-to-end behavior is demonstrated; provenance and audit data are retained; failures, quota exhaustion and rollback are tested; and no paid usage or expanded permissions occur without explicit approval.

## Current conclusion

Scofox now has a deployed, health-checked control plane and a successful manual metadata research cycle that persisted 15 records in D1. The next operational proof is the first naturally scheduled run. This is persistent metadata collection—not full-text research, model retraining, autonomous scientific discovery, consciousness, or evidence of supernatural capability.
