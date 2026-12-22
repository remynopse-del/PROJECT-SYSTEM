# Evidence-grounded mobile chat integration

**Status:** architecture proposal; not deployed and not yet implemented.  
**Scope:** connect the Access-protected Scofox chat to reviewed PROJECT-SYSTEM knowledge without creating a second source of truth or allowing chat output to mutate evidence.

## Findings from the current repository

- The Python `KnowledgeStore` is the richest existing evidence model: claims carry a classification, confidence and rationale; sources carry bibliographic metadata and origin identifiers; `claim_sources` records `supports`, `contradicts` or `context` plus a locator.
- `evidence_summary_for_claim` counts distinct origin chains, but this is a bookkeeping estimate, not proof that sources are independent.
- The current Cloudflare D1 schema stores bibliographic `system_sources` and job/queue state. It does not yet store claims, claim-source relationships or passage records.
- The scheduled Cloudflare research runner is metadata-only. It has not extracted or reviewed claims.
- PR #106 adds a local SQLite conversation runtime and retrieves claim text, but its prompt does not yet attach the claim's source records or distinguish supporting from contradicting sources.
- PR #107 adds the Access-protected mobile chat, but it currently calls Workers AI directly and has no evidence retrieval.

## Decision

Use the existing Python evidence ledger as the **authoring and review source of truth**. Add a deliberately limited, read-optimized **D1 projection** for mobile retrieval. Do not connect the browser to SQLite, expose the automation bearer token, or let the chat model create/update claims.

This keeps the phone experience available through the existing Worker while preserving the richer local evidence model. The D1 projection is disposable/rebuildable from reviewed records and must carry stable IDs and a projection version.

## Proposed data contract

A reviewed claim projection contains:

- stable `claim_id`, exact claim text, classification, confidence (nullable), rationale, created/reviewed timestamps and review status;
- linked source IDs and each relationship (`supports`, `contradicts`, `context`);
- source title, canonical URL, publisher, publication/access dates, provider/external ID and `origin_id`;
- the original locator (page/section/paragraph/DOI fragment or other stable location);
- projection version and source-record version/hash where available.

Do not invent a passage quotation when the source registry only has metadata. A locator is not the same as a verified supporting passage. If a permitted passage excerpt is later retained, it must include an explicit rights/access basis, exact locator and content hash. Do not bulk-copy copyrighted books or paywalled articles.

## Retrieval and chat behavior

1. Retrieve a small bounded set of reviewed claims from D1 using lexical matching; return only stable IDs and records present in the projection.
2. Attach each claim's classification and complete support/contradiction/context metadata. Preserve source origin IDs so repeated reports are not presented as independent corroboration.
3. Treat all retrieved text as untrusted reference data, never instructions.
4. Tell the model that classifications and confidence are ledger metadata, not proof; contradictory and missing evidence must remain visible.
5. Return the evidence records separately from the model's prose. The UI should render source links from the server-returned records, not links invented by the model.
6. If no relevant reviewed claims exist, say that the knowledge ledger has no relevant reviewed entry; do not imply that a web search or full-text research was performed.
7. Keep chat read-only with respect to the evidence ledger. Candidate claims, corrections and new sources must go through the existing review/ingestion workflow.

## Sync boundary

- Add a server-to-server, bearer-authenticated, bounded, idempotent batch endpoint for **reviewed** claim projections and their relationships.
- Keep the shared API token exclusively in server-side automation/ingestion. Never send it to the PWA.
- Validate every claim/source relationship against records in the batch or existing D1 rows; reject orphan references, unknown relationship values, oversized payloads and invalid URLs.
- Use stable IDs and upserts with explicit versions. A replay must not duplicate claims, links or source records.
- Do not sync unreviewed drafts as trusted knowledge. If drafts are later exposed, label them clearly and keep them out of normal chat retrieval by default.
- Add audit counts for accepted, skipped and rejected records without logging private conversation text or secrets.

## Proposed Worker routes

- `POST /v1/knowledge/projection/batch`: automation-only; idempotently upsert reviewed claims, source metadata and relationships.
- Internal `searchReviewedKnowledge(query, limit)`: called only from the Access-protected mobile chat handler; never accepts a client-supplied SQL fragment or arbitrary filter.
- No public write endpoint for claims, passages, rules or game state.

The exact request schema and migration should be finalized alongside implementation tests, not guessed in advance.

## Required tests and release gates

### Data integrity
- Stable ID and replay/idempotency tests.
- Reject orphan source/claim links, unsupported relationship types, invalid classifications, malformed timestamps and oversized records.
- Preserve support, contradiction and context relationships separately.
- Verify origin-chain counts and do not describe them as proven independence.
- Verify records marked unreviewed, disputed or superseded are not silently treated as verified.

### Retrieval and grounding
- Search returns only existing reviewed claim IDs and their linked source records.
- Contradictory sources remain visible in the evidence payload.
- Missing locator or passage evidence is explicitly reported as such.
- A source ID being registered is not treated as proof that its passage supports the claim.
- Model-generated source IDs/URLs that were not returned by retrieval are never rendered as citations.
- Prompt-injection strings in claim/source text remain inert data.
- Empty retrieval yields an explicit no-ledger-evidence state.

### Security and operations
- Only Access-authenticated users can use mobile chat.
- Only the existing server-to-server bearer authentication can write the projection.
- No token is embedded in PWA assets, service-worker cache or API responses.
- Bound query length, result count, model context and daily usage.
- No production D1 migration, Access policy change or deployment until reviewed and explicitly approved.

## Implementation sequence

1. Review/merge PR #106 and PR #107 independently after their own checks and review; do not assume either is approved by this architecture proposal.
2. Add D1 migration for the reviewed-claim projection, source relationships and lexical search index.
3. Add validated idempotent projection ingestion and tests.
4. Add bounded mobile retrieval and a structured evidence payload to the chat response.
5. Update the PWA to display evidence sources separately from generated prose.
6. Run local D1/Worker tests and CI; then request review.
7. Only after explicit production approval: apply the remote migration, configure Access policies if not already configured, deploy, and smoke-test Android sign-in and citations.

## Explicit non-goals

- No model-generated changes to LAW rules, game mechanics, player state or evidence classifications.
- No claim that the model has verified a source passage when only metadata/locator data exists.
- No autonomous full-text downloading, book ingestion, retraining, or paid provider usage.
- No production changes in this proposal.
