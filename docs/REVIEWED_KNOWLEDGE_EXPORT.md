# Human-reviewed knowledge export

The local SQLite ledger remains the authoring and review source of truth. Mobile retrieval consumes only the explicit export produced by this command; it must not read the local database directly.

## Review flow

1. Register a source and create a claim using the existing CLI.
2. Link the source to the claim with its relationship and a locator:

   `project-system link-source --claim-id CLAIM_ID --source-id SOURCE_ID --relationship supports --locator "page 12"`

   Use `contradicts` or `context` when those relationships are more accurate.
3. Inspect the claim and its linked provenance:

   `project-system review-claim --claim-id CLAIM_ID`

4. Open every linked source and inspect its cited locator. Record a human assessment for each link:

   `project-system review-source-link --claim-id CLAIM_ID --source-id SOURCE_ID --relationship supports --assessment supports --rationale "The inspected passage directly supports the scoped wording." --reviewer "reviewer-id"`

   `--assessment` may be `supports`, `contradicts`, `context`, or `insufficient`. The assessment must match the linked relationship or be marked `insufficient`; a contradictory or contextual link can never count as support. Preserve contradictions; do not relabel or hide them to make a claim pass review.
5. Only after every linked source has an inspection record, mark the claim eligible for mobile retrieval:

   `project-system set-claim-review --claim-id CLAIM_ID --status approved --reviewer "reviewer-id"`

   Approval is rejected if any linked source is uninspected or if no inspected source supports the claim. Use `rejected` to exclude a record or `pending` to return it to the review queue.
6. Export the approved records:

   `project-system export-reviewed > reviewed-knowledge.json`

7. To sync directly from a trusted machine, set `SCOFOX_CONTROL_URL` and `SCOFOX_API_TOKEN` as environment variables, then run:

   `project-system sync-reviewed`

   Alternatively, pass `--endpoint https://your-control-plane-host`. The token is read only from the environment; it is never accepted as a command-line argument or included in the JSON payload. The endpoint must use HTTPS.

## Meaning of approval

The review status is separate from the evidence classification.

- `approved` means a human has checked the record for retrieval eligibility.
- It does not mean `verified`, scientifically true, independently corroborated, or proven by the linked source.
- `classification` remains one of the existing evidence classes, including `unknown`, `hypothesis`, `documented`, `disputed`, and `fictional`.
- The export preserves all `supports`, `contradicts`, and `context` relationships. It does not collapse disagreement into a single score.
- Origin IDs help identify reports that share an underlying evidence chain. A missing origin ID is not proof of independence.
- A locator identifies where a source should be inspected; it is not itself proof that the source passage supports the claim.
- Schema version 2 exports the human assessment, rationale, reviewer and timestamp for every linked source. This is an auditable human attestation, not independent machine verification or a guarantee that the reviewer interpreted the source correctly.

The export and sync are limited to 50 approved claims per snapshot. The export contains source metadata and provenance only; it does not copy article or book text. Adding a source relationship or changing its inspection record automatically returns the claim to `pending`, requiring a fresh claim-level review. Old databases are migrated in place, and every pre-existing claim starts as `pending`.

## Current boundary

The Python CLI can export a complete reviewed snapshot and sync it from a trusted environment using the server-side token. The Cloudflare endpoint and mobile evidence cards are proposed in separate draft pull requests. No production sync, migration or deployment has been performed. Never place the shared API token in the exported file or Android app.
