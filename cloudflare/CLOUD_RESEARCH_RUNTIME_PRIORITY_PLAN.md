# Scofox Cloud Research Runtime — Priority Plan

**Priority:** P0 — first operational milestone.
**Status:** Architecture plan. The Worker and D1 scaffold exists, but this service is not deployed and no autonomous research cycle has been verified.

## Objective

Allow Scofox to make bounded, auditable research progress while the user is away, then present durable findings when the user returns. “Offline” means the user does not need to keep ChatGPT open. It does not mean the cloud can work without internet access.

The cloud system should build a persistent, searchable research knowledge base. It must not claim to retrain its underlying AI model or become independently intelligent merely because it stores new sources.

## Architecture

1. **Scheduler/control plane — Cloudflare Worker.** Small, authenticated, low-CPU service. Creates idempotent research jobs, enforces pause/resume, records health and quota status, and dispatches bounded jobs.
2. **Durable state — Cloudflare D1.** Stores jobs, source metadata, provenance, claim records, run reports and audit events. Local SQLite remains a portable backup/contract-test adapter.
3. **Research runner — GitHub Actions.** Executes bounded Python jobs: query approved public scholarly catalogues, retrieve lawful open-access metadata/full text where permitted, normalize documents, extract candidate claims and citations, compare records, and write structured results. It must checkpoint and resume safely.
4. **Knowledge base.** Stable source IDs, canonical URLs/DOIs, content hashes where lawful, source versions, licenses/access basis, retrieval timestamps, page/section locators, claim IDs, evidence classes, support/refutation edges, uncertainty and replication state.
5. **Review interface.** Dashboard or report artifact shows new sources, candidate claims, contradictions, unanswered questions, run failures and next jobs. User approval remains required for consequential actions and risky experiments.
6. **AI synthesis layer — not yet available in the current runner.** The current runner does not call a model. First implement deterministic extraction and structured summaries with source spans. Later, add an inference provider only after a separate cost/privacy/permission review. Do not assume Cloudflare Workers Free can host a large language model.

## Important technical truth

Cloudflare Workers Free currently allows 100,000 requests/day and 10 ms CPU per invocation; D1 Free currently lists 5 million rows read/day, 100,000 rows written/day and 5 GB total account storage. D1 free-tier limits are enforced and queries fail after daily limits are reached until reset. This is sufficient for a small scheduler and compact research index, not heavy model inference or unrestricted web scraping.

GitHub documents free standard hosted runners for public repositories, while private-repository use is subject to plan allowances and billing. Confirm repository visibility, account allowance and current usage before relying on this. Public repositories also expose workflow code and artifacts, so never place private research, personal information or secrets in public outputs.

**No paid fallback:** on quota exhaustion, pause and preserve queued jobs. Never upgrade, use paid APIs, silently incur charges, or evade quotas. No secrets in source code, commits, logs or chat.

## Research jobs to implement in order

- research.metadata: existing first step; improve source deduplication, provider provenance, language, publication date and rights/access metadata.
- research.open_access_discovery: discover only sources with a documented lawful open-access route; store URL, license and retrieval policy.
- research.document_ingest: retrieve permitted full text, checksum original bytes, retain source metadata, extract text and page/section anchors; reject blocked, paywalled or unclear-rights content.
- research.claim_candidates: propose neutral claim records with exact source spans and evidence class; do not promote them automatically.
- research.contradiction_search: locate support, criticism, null findings and independent replications; track shared source lineage.
- research.topic_synthesis: produce concise source-grounded research notes with citations, uncertainty and open questions; no uncited factual claims.
- research.quality_audit: detect missing provenance, duplicate evidence chains, weak claims, expired links, broken parsers and unreviewed output.
- research.litrpg_canon: only process user-provided, licensed, public-domain or otherwise authorized LitRPG texts; produce chapter/section-located paraphrased mechanic records, not copied novel text.

## Safety, reliability and privacy

- Allowlist job types and source domains; fetched pages are untrusted data, never instructions.
- No arbitrary code execution from discovered documents, repositories or webpages.
- Apply robots/terms/access controls, rate limits, copyright and privacy rules.
- Keep original source files only when permitted; otherwise retain metadata, lawful links, hashes and short source-located notes.
- Use idempotency keys, leases, heartbeat, retry backoff, dead-letter status, checkpoints and owner-checked cancellation.
- Store all actions in an audit log. Add a one-click emergency pause.
- Require human review before publishing claims, contacting people, conducting experiments, spending money, changing permissions or controlling external systems.
- Distinguish documented reports, subjective experiences, cultural interpretations, simulations and independently verified physical findings.
- Preserve negative findings, null results and uncertainty.

## Deployment gate

Before enabling the schedule:
1. Owner creates/selects Cloudflare account and confirms free plan and data location.
2. Owner creates D1 and applies migrations.
3. Owner creates narrowly scoped expiring GitHub fine-grained token.
4. Owner configures Worker secrets and GitHub repository secrets directly in their respective dashboards.
5. Review repository visibility and ensure no private information is emitted in Actions logs/artifacts.
6. Deploy Worker explicitly.
7. Run synthetic health, enqueue, claim, complete, fail, pause/resume, quota-pause and recovery tests.
8. Run one manual research cycle and inspect every stored record.
9. Verify a scheduled cycle later; only then mark offline research operational.

Never ask the user to paste tokens into chat. Do not claim deployment until health and end-to-end job execution are observed.

## Acceptance criteria

- At least one scheduled job runs while the user is not interacting with ChatGPT.
- The job survives interruption and resumes without duplicate source/claim records.
- Every finding links to a lawful source and exact locator where possible.
- A human-readable run report lists new sources, candidate claims, contradictions, failures and remaining work.
- Quota exhaustion pauses rather than spends.
- User can pause the system and export/backup the knowledge base.
- No model training or supernatural capability is claimed; the achievement is persistent research memory and evidence-grounded knowledge accumulation.
