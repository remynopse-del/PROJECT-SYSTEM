# Cloud-Hosted PROJECT-SYSTEM Deployment Plan

**Status:** Proposed architecture; not deployed  
**Scope:** First persistent, remotely accessible System service  
**Decision rule:** No paid resource, API key, model call, or deployment is activated without the owner's explicit approval.

## 1. Objective

Run a separate PROJECT-SYSTEM service continuously in the cloud so scheduled research, memory maintenance, experiment tracking, and notifications can continue while the owner is away from ChatGPT or has their phone switched off.

This is an always-available online service, not an offline internet substitute. It cannot retrieve new online information while its hosting environment has no network access. A future local client may cache selected knowledge and offer limited offline access.

The service is software with persistent state and scheduled processes. This architecture does not assert consciousness, independent will, supernatural capability, or self-replication.

## 2. Recommended first deployment shape

Start with one small, provider-neutral application split into these logical processes:

1. **Web/API service** — authenticated browser dashboard, status, approvals, research queue, budget view, and read-only knowledge browsing.
2. **Background worker** — executes bounded research and maintenance jobs from a persistent queue.
3. **Scheduler** — creates due jobs; scheduled tasks must be idempotent and safe to retry.
4. **Persistent database** — PostgreSQL for production state. Keep the existing SQLite knowledge store and experiment ledger usable during the first migration; do not discard or silently rewrite existing data.
5. **Object storage** — later, for approved uploads, backups, and larger research artefacts. Do not store book text or private data without a clear permission basis.
6. **External model adapter** — provider-neutral interface. Model/API calls are disabled until credentials, model choice, quotas, and a budget are explicitly approved.

For the first milestone, avoid separate vector databases, Redis, Kubernetes, multiple autonomous agents, and GPU hosting. Add them only when measured workload requires them. A Postgres-backed job table is sufficient initially.

## 3. Hosting comparison and provisional recommendation

### Preferred first prototype: Railway

Railway is the easiest first candidate for this repository because it supports GitHub-connected deployments, persistent long-running services, scheduled jobs, persistent volumes, environment variables, and workspace usage limits. Its published Hobby plan is $5/month minimum usage, with usage above included credits charged separately. Its compute hard limit can stop workloads when the configured threshold is reached.

Important caveats:
- Railway's hard limit applies to workspace compute usage and can take workloads offline; it is not a guarantee that every possible billable item is capped. Persistent storage and other separately billed resources must also be monitored.
- A hard limit affects all workloads in the workspace, not just this project.
- Scheduled jobs use UTC and should be short-lived tasks that exit cleanly.
- Select a deployment region only after checking the currently available regions in the account and measuring latency from South Africa. Do not assume a South African region exists.

### Alternatives

- **DigitalOcean Droplet:** published basic plans start at $4/month; simple predictable VM model, but more server administration and no Johannesburg datacenter in its published regional availability list.
- **Fly.io:** per-second machine billing, persistent volumes, and small machine options; useful for more control, but storage, egress, and usage need careful accounting. Its published Africa egress rate is higher than Europe/North America.
- **Hetzner Cloud:** attractive monthly-capped server pricing and good price/performance, but requires more Linux/server administration and region/latency evaluation.
- **Render:** straightforward persistent services and workers, but its listed paid compute starts above the smallest Railway/DigitalOcean options.

These are current public pricing snapshots, not quotes. Recheck the provider's official pricing and regional availability before creating resources.

## 4. Budget and spend controls

Use a fixed monthly budget, not uncapped pay-as-you-go.

Before deployment, the owner must approve:
- hosting provider and region;
- monthly hosting hard limit and alert threshold;
- separate model/API spending limit;
- backup/storage allowance;
- whether any paid third-party data sources are allowed.

Enforce controls in more than one layer:
- hosting-provider hard usage limit and email alert;
- application-level monthly and daily model-call quotas;
- per-job maximum runtime, maximum pages/results, and maximum tokens;
- queue concurrency limits and retry ceilings;
- stop switches for research, model calls, and the entire service;
- dashboard display of estimated and actual usage where available.

The model provider's bill is separate from the hosting bill. The application must fail closed when its configured quota is missing or exhausted. Never place API keys in Git, logs, experiment metadata, or the browser. Store secrets only in the host's secret/environment-variable facility.

A budget cap is not approved by this document. The actual values remain unset until the owner confirms them.

## 5. Research job lifecycle

Each job should carry:
- stable job ID and idempotency key;
- job type and bounded objective;
- source allowlist / permitted retrieval method;
- created, scheduled, started, and finished timestamps;
- status: queued, running, succeeded, failed, cancelled, or needs-review;
- maximum runtime, result count, and model-token budget;
- source references, evidence classifications, and a concise outcome;
- error details with secrets and personal data redacted.

Research pipeline:
1. Scheduler creates a bounded job from an approved research plan.
2. Worker claims the job using a lease so duplicate workers do not execute it twice.
3. Worker gathers public/authorised material within source and rate limits.
4. Results are stored as source metadata, citations, claims, uncertainty, and concise paraphrases.
5. Contradictions and uncertain claims are marked for review rather than silently reconciled.
6. The job is closed with a reproducible summary and usage record.
7. The dashboard shows completed work and any approval request.

No automatic adoption of new executable rules, policies, code, or research conclusions. Human review remains required.

## 6. Identity, permissions, and safe improvement

- The System's persistent identity/personality is a versioned configuration and memory record, not a claim of consciousness.
- The owner is the administrator. All external actions use explicit permission scopes.
- Research workers may read approved sources and write to the research store; they may not change account settings, spend beyond quotas, publish content, or create cloud resources.
- Code changes are proposed on branches and pull requests. CI and tests must pass before human review and merge.
- Downloaded code and documents are untrusted inputs. No arbitrary downloaded code execution.
- Experiments use the existing experiment ledger and deterministic benchmark runner. A better benchmark score does not automatically authorise a deployment or policy change.
- No stealth, evasion, credential harvesting, unauthorised replication, or attempts to bypass platform/provider limits.
- Keep an auditable event log for approvals, model calls, job execution, deployments, and shutdowns.

## 7. Data and recovery

- Keep source provenance, claim classifications, and evidence distinctions.
- Use database migrations with backups before schema changes.
- Encrypt transport; restrict database access to private networking where supported.
- Use least-privilege service credentials and rotate secrets.
- Schedule encrypted backups to a separate storage location; periodically test restoration.
- Retention and deletion rules must be documented for personal data and uploaded files.
- Book research remains paraphrased with source locators; do not publish raw copyrighted book text without explicit rights covering that use.

## 8. Dashboard requirements

Mobile-first browser interface:
- System online/offline/paused state and last heartbeat;
- current job, queue, recent completed jobs, and failures;
- research domains and evidence-status filters;
- approvals waiting for the owner;
- monthly hosting and model usage, alert thresholds, and hard-stop state;
- pause/resume research, disable model calls, and emergency stop;
- backup status and last successful restore test;
- notification preferences, quiet hours, and significance threshold.

The dashboard should not imply that the System is thinking when no job is running. Silence is a valid state.

## 9. Implementation milestones

### M0 — Repository and deployment readiness
- Verify package install, tests, lint/type checks, and current entry points.
- Add container and health-check support only after confirming the package's actual startup contract.
- Add configuration validation and a local development profile.
- No secrets or deployment resources.

### M1 — Persistent service foundation
- Add a minimal API, authentication boundary, health endpoint, and database migration layer.
- Keep the current SQLite store working; create a tested migration/export path before any production database switch.
- Add a persistent job table and worker lease/heartbeat.
- Add pause and emergency-stop controls.

### M2 — Safe scheduled research
- Add bounded scheduled jobs, retries, idempotency, source allowlists, provenance, and usage records.
- Start with metadata/public-source research only; no model calls by default.

### M3 — Model adapter and budget gate
- Add provider-neutral model adapter and per-job/per-day/month quota enforcement.
- Enable only after the owner supplies and approves a credential and spend limit.
- Keep API calls off by default in test environments.

### M4 — Mobile dashboard and notifications
- Add job status, approvals, budgets, controls, and quiet notifications.
- Test on Android browser viewport.

### M5 — Recovery and operational hardening
- Backups, restore drills, monitoring, audit logs, dependency scanning, and incident runbook.

### M6 — Expand research and controlled experiments
- Connect the existing evidence store, research planner, and experiment ledger.
- Run isolated, reproducible evaluations; require human review for any adoption.

## 10. Acceptance criteria for the first live milestone

- A service can be started, stopped, and health-checked.
- A scheduled test job runs while the owner's phone/browser is closed.
- Job state survives process restart.
- Duplicate delivery does not create duplicate results.
- A failed job is visible and can be safely retried.
- Research and model calls can be independently paused.
- Missing or exhausted quotas prevent model calls.
- Secrets never appear in repository files or logs.
- A backup can be restored into a clean test environment.
- CI passes and deployment instructions are reproducible.
- No paid resources are created until the owner explicitly approves provider, region, and limits.

## 11. Current repository integration

The existing project already has a SQLite knowledge store, provenance/evidence classification, research planning primitives, a deterministic world simulation, and a persistent experiment ledger/benchmark runner. The experiment ledger and benchmark runner are not a background scheduler or sandbox; this plan adds those capabilities in separate, reviewable milestones.

The Graphiti work is currently a read-only temporal projection pilot, not a live Graphiti service. Qdrant, LangGraph, Cognee, Docling, Ragas, and LlamaIndex remain optional integration candidates; do not deploy all of them by default.

## 12. References

Official provider documentation checked for this proposal:
- Railway pricing: https://docs.railway.com/pricing
- Railway cost controls: https://docs.railway.com/pricing/cost-control
- Railway services and GitHub deployment: https://docs.railway.com/services
- Railway cron jobs: https://docs.railway.com/cron-jobs
- Railway persistent volumes: https://docs.railway.com/volumes
- DigitalOcean Droplet pricing: https://www.digitalocean.com/pricing/droplets
- DigitalOcean regional availability: https://docs.digitalocean.com/platform/regional-availability/
- Fly.io pricing: https://fly.io/pricing/
- Hetzner Cloud: https://www.hetzner.com/cloud/
- Render pricing: https://render.com/pricing
- OpenAI API pricing (only relevant if the owner later selects OpenAI as a provider): https://developers.openai.com/api/docs/pricing

Provider prices, terms, limits, and region availability can change. Verify them again at the point of deployment.
