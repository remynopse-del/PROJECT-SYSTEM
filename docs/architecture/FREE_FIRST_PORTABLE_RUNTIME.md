# Free-First, Portable PROJECT-SYSTEM Runtime

**Status:** Proposed implementation direction  
**Operating target:** $0/month; no paid fallback enabled  
**Scope:** Portable hosted dashboard, scheduled research, durable records, and controlled provider migration.

## 1. Decision

Replace the paid-first single-host assumption with a free-first, provider-portable design. Initial target:
- Cloudflare Workers Free for lightweight authenticated API and control endpoints.
- Cloudflare D1 Free for durable job state and compact structured research metadata.
- GitHub Pages for the static browser dashboard.
- GitHub Actions for scheduled/batch work and CI, subject to repository visibility and current account quotas.
- Existing Python package as the research and benchmark engine, initially run in GitHub-hosted Linux jobs.
- Existing Crossref, OpenAlex, and arXiv metadata adapters for scholarly discovery.

This is not unlimited compute and does not guarantee a continuously running Python process. It provides recurring bounded execution, durable records, and a reachable interface without a paid server.

## 2. Free-tier facts and constraints

### Cloudflare Workers Free
Current published plan: 100,000 requests/day across Workers, 10 ms CPU per request, limited subrequests, and up to 100 Worker scripts. Workers are suitable for a thin API/control plane, not heavy Python research or model inference.

### Cloudflare D1 Free
Current published Workers Free allowances include 5 million rows read/day, 100,000 rows written/day, and 5 GB total storage. Daily limits reset at 00:00 UTC. Use indexes, bounded pagination, compact records, and quota monitoring. Degrade safely when a daily quota is exhausted.

### GitHub Actions
GitHub documents 2,000 included minutes/month for GitHub Free private repositories. Standard GitHub-hosted runners are free for public repositories. Public runner use remains subject to fair-use and abuse policies. Scheduled workflows can be delayed and are not real-time infrastructure. Jobs must be bounded, idempotent, and safe to retry.

### GitHub Pages
Use for static dashboard assets only. Never put credentials, private user data, or private research content in the public site or repository.

### Important limitation
Free plans can change, pause, throttle, or remove allowances. Provider migration is for resilience and legitimate portability, not bypassing account limits or terms. Never create multiple accounts to evade quotas. If all approved free capacity is exhausted, pause work and preserve queued jobs until reset or an explicitly approved provider is available.

## 3. Proposed topology

1. Static dashboard on GitHub Pages.
2. Cloudflare Worker API for authentication, read operations, job enqueueing, approvals, and provider-neutral control endpoints.
3. D1 as the first remote durable metadata/job store.
4. GitHub Actions scheduled workflow runs the Python research package on bounded cadence.
5. Runner claims a job from the API, executes approved task types, submits compact structured results and source metadata, then exits.
6. Existing SQLite database remains the local portable archive and experiment workspace. Export D1 data in a versioned, checksummed format and import it into local SQLite.
7. Optional providers implement the same storage and job interfaces. Provider-specific logic must not leak into core evidence, claim, or experiment models.

Do not use Git as a mutable database. Store code and reviewed documentation in Git; store operational records in D1 and portable backups.

## 4. Portable provider interfaces

Define small interfaces before integrating multiple providers:
- JobQueue: enqueue, claim with lease, heartbeat, complete, fail, cancel, list.
- ResearchRecordStore: save source metadata, claims, evidence relationships, experiment references, and summaries.
- ArtifactStore: save/retrieve approved exports and checksummed backups.
- Scheduler: create due jobs and report next run.
- UsageMeter: record requests, execution time, result count, and quota state.
- SecretProvider: retrieve credentials from provider environment/secret store only.

Each provider adapter must pass the same contract tests. The core Python domain model remains provider-neutral.

## 5. Provider migration and expansion

1. Read provider health, published limits, and remaining quota where available.
2. Pause new job claims before migration.
3. Export D1 and local state into a versioned JSONL/SQLite backup with checksums.
4. Validate counts, schema version, and sample records.
5. Provision a destination only if it is already available under an approved free plan and its terms permit this use.
6. Import data and run adapter contract tests.
7. Switch active provider configuration.
8. Verify health, job idempotency, and data parity.
9. Retain a recoverable previous export.
10. If no suitable free destination exists, pause rather than incur a charge or evade limits.

Never automatically register accounts, bypass geographic/identity restrictions, circumvent provider quotas, or transfer secrets to an untrusted provider.

## 6. Research and learning loop

Scheduled workflow phases:
- Discovery: query permitted scholarly metadata and approved public sources.
- Triage: deduplicate, classify domain, date, source type, and evidence strength.
- Analysis: create claims with citations and distinguish established evidence, reported claims, hypotheses, fiction canon, inference, and unknowns.
- Contradiction scan: mark disagreements and provenance dependence.
- Experiment: run deterministic tests and bounded evaluations against versioned datasets.
- Review queue: propose changes and improvements; do not auto-adopt executable rules, policies, or code.
- Report: store concise findings, source links, run ID, timestamps, limits used, and next research questions.

Learning means persistent knowledge, curated memory, retrieval, evaluation, and controlled software improvement. It does not imply model weights are being trained or that the software is conscious.

## 7. Real-world usefulness and creative work

Prioritise source-backed research reports, literature maps, evidence comparisons, useful scripts and calculators, prototypes and simulations, reproducible experiments, game/world simulation improvements, browser tools, and creative concepts clearly labelled as fiction or speculative design.

For magic, supernatural, paranormal, and extraordinary topics, preserve separate tracks: documented history and cultural practice; reported experiences and testimony; scientifically tested claims and results; hypotheses and speculative models; fictional or game mechanics.

The System can create practical routines, symbolic interfaces, art, worldbuilding, and experiments, but must not represent unsupported supernatural effects as established real-world powers or promise impossible outcomes.

## 8. Security and account ownership

- Never commit API tokens, session cookies, personal records, or secrets.
- Use narrowly scoped Cloudflare API tokens and GitHub repository secrets.
- Do not expose D1 credentials or privileged endpoints to browser JavaScript.
- Authenticate dashboard users; apply rate limits and CSRF protections where relevant.
- Public GitHub Pages must contain no private records.
- Keep job types allowlisted; do not execute arbitrary prompts as shell commands.
- Treat external webpages, files, and repository code as untrusted input.
- Require human approval for code merges, deployments, provider changes, account creation, paid services, and external side effects.
- Maintain an emergency pause switch and append-only audit records.

## 9. Implementation sequence

### F0 — Make the core portable
- Define provider-neutral interfaces and schema versioning.
- Add JSONL export/import and checksums for SQLite knowledge and experiment data.
- Add contract tests and migration parity checks.

### F1 — Durable job queue
- Implement SQLite queue for local development and a D1 adapter.
- Add idempotency keys, leases, retry ceilings, dead-letter state, and cancellation.
- Add usage records and quota-aware pause states.

### F2 — Cloudflare control plane
- Add Worker API, D1 migrations, authentication, rate limiting, health endpoint, and dashboard API.
- Keep credentials server-side.

### F3 — GitHub Actions research runner
- Add scheduled/manual workflow with bounded runtime and concurrency.
- Use a repository secret for the narrowly scoped Worker API token.
- Start with one small metadata-only research job and a test fixture.
- No model API calls by default.

### F4 — Static dashboard
- Show service status, queued/completed/failed jobs, last run, sources, evidence categories, quota pause state, and approval queue.
- Keep private details behind authenticated API access; static assets contain no secrets.

### F5 — Controlled learning and expansion
- Connect research planner, knowledge store, and experiment ledger.
- Benchmark retrieval and source quality.
- Propose changes through pull requests; require tests and human review.
- Add additional providers only after contract tests and a demonstrated need.

## 10. Acceptance criteria

- All core records can be exported and restored without data loss.
- Two storage adapters pass the same contract tests.
- A scheduled workflow can execute while the owner's phone is offline.
- A job is not duplicated if the runner retries.
- Quota exhaustion pauses work without losing queued jobs.
- The dashboard never exposes credentials.
- No account is created and no paid resource is provisioned automatically.
- A provider can be replaced using documented export/import and parity checks.
- Tests prove evidence classifications and experiment history survive migration.

## 11. Official references checked 2026-12-21

- Cloudflare Workers pricing: https://www.cloudflare.com/plans/developer-platform-pricing/
- Workers limits: https://developers.cloudflare.com/workers/platform/limits/
- D1 pricing: https://developers.cloudflare.com/d1/platform/pricing/
- D1 free-tier enforcement notice: https://developers.cloudflare.com/changelog/post/2026-09-01-d1-free-tier-limit-enforcement/
- GitHub Actions billing and usage: https://docs.github.com/en/actions/concepts/billing-and-usage
- GitHub Actions billing allowances: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- GitHub Pages: https://pages.github.com/

Allowances and terms must be checked before implementation and periodically afterwards. A free-first plan is a target, not a promise that providers will maintain free tiers indefinitely.
