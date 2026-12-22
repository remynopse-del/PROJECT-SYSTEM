# Human-reviewed knowledge export

The local SQLite ledger remains the authoring and review source of truth. Mobile retrieval must consume only the explicit export produced by this command; it must not read the local database directly.

## Review flow

1. Register a source and create a claim using the existing CLI.
2. Link the source to the claim with its relationship and a locator:

   `project-system link-source --claim-id CLAIM_ID --source-id SOURCE_ID --relationship supports --locator "page 12"`

   Use `contradicts` or `context` when those relationships are more accurate.
3. Inspect the linked evidence:

   `project-system review-claim --claim-id CLAIM_ID`

4. After a human has examined the record and its provenance, mark it eligible for mobile retrieval:

   `project-system set-claim-review --claim-id CLAIM_ID --status approved --reviewer "reviewer-id"`

   Use `rejected` to exclude a record or `pending` to return it to the review queue.

6. Export the approved records:

   `project-system export-reviewed > reviewed-knowledge.json`

6. To sync directly from a trusted machine, set `SCOFOX_CONTROL_URL` and `SCOFOX_API_TOKEN` as environment variables, then run:

   `project-system sync-reviewed`

   Alternatively, pass `--endpoint https://your-control-plane-host`. The token is read only from the environment; it is never accepted as a command-line argument or included in the JSON payload. The endpoint must use HTTPS.

## Meaning of approval

The review status is separate from the evidence classification.

- `approved` means a human has checked the record for retrieval eligibility.
- It does not mean `verified`, scientifically true, independently corroborated, or proven by the linked source.
- `classification` remains one of the existing evidence classes, including `unknown`, `hypothesis`, `documented`, `disputed`, and `fictional`.
- The export preserves all `supports`, `contradicts`, and `context` relationships. It does not collapse disagreement into a single score.
- Origin IDs are retained to help identify reports that share an underlying evidence chain. A missing origin ID is not proof of independence.
- A locator identifies where a source should be inspected; it is not itself proof that the source passage supports the claim. The source-level inspection record captures a human assessment and rationale for every linked source. It remains an auditable human assertion, not independent machine verification.

The export and sync are limited to 50 approved claims per snapshot. The export contains source metadata and provenance only. It does not copy article or book text. Adding a new source relationship automatically returns an approved claim to `pending`, requiring a fresh human review. Old databases are migrated in place, and every pre-existing claim starts as `pending`.

## Current boundary

This export is a local Python artifact. It is not yet synchronized to Cloudflare D1 and does not change the Android chat. The future server-to-server sync must authenticate on the server, validate the complete batch, be idempotent, and reject unreviewed records. Never place the shared API token in the exported file or the Android app.
