# Cloudflare reviewed-knowledge projection

This is the server-side read projection used by the Access-protected Scofox chat. The local Python SQLite ledger remains the authoring and human-review source of truth.

## Sync protocol

The Python CLI emits one complete snapshot:

`project-system export-reviewed > reviewed-knowledge.json`

The JSON includes `snapshot_id`, `generated_at`, `schema_version`, and an `items` array. Schema version 2 additionally carries a human inspection assessment, rationale, reviewer and timestamp for every source relationship. The endpoint continues to accept version 1 for compatibility; version 2 requires the inspection metadata. A snapshot contains only claims with review status `approved`. Empty snapshots are valid and clear the mobile projection when no claims remain approved.

A trusted server-side sync job sends the file to:

`POST /v1/knowledge/projection/sync`

Authentication: `Authorization: Bearer $SYSTEM_API_TOKEN`. The token must remain in the server-side runner's secret store. It must never be sent from Android, included in the JSON export, placed in a URL, or embedded in PWA assets.

Limits in this first release:
- Maximum 50 claims per complete snapshot.
- Maximum 64 KiB request body.
- Maximum 12 source links per claim.
- Maximum 12 KiB serialized source metadata per claim.
- Claim text up to 4,000 characters; source content is not accepted or stored.

The endpoint validates every record and relationship before writing. It stores each claim with its source metadata and all `supports`, `contradicts`, and `context` links. A single D1 batch writes the new snapshot, moves the active-snapshot pointer only forward by timestamp, and prunes stale snapshots. This makes a complete snapshot replacement atomic and ensures a claim removed from the approved export is no longer retrievable.

The endpoint is idempotent for retries that reuse the same snapshot ID and payload. Reuse a snapshot ID only for the exact same export. Generate a fresh export after changing review state or source relationships.

## Mobile retrieval

The mobile chat performs bounded lexical matching against the active snapshot. It supplies the matched records to Workers AI as explicitly untrusted reference data and returns the same records separately in the API response. The UI displays evidence cards separately from generated prose.

Each card preserves:
- Claim classification and wording.
- Source title and URL (HTTP/S only), publisher and dates.
- Relationship to the claim.
- Source locator and origin-chain identifier.
- Source inspection assessment, rationale, reviewer and timestamp (schema version 2).

The conversation stores the evidence cards alongside the assistant message so reopening an old conversation shows the evidence used at that time, rather than silently substituting a newer snapshot.

A human-approved record is approved for retrieval, not certified true. A source locator is not proof that the passage supports a claim. The UI must not label the result as independently verified. If no relevant record matches, Scofox should say that no relevant reviewed ledger entry was retrieved; it must not imply that an external web search was performed.

## Deployment status

This change is proposed in a draft pull request based on the secure-chat branch. It requires the earlier mobile-chat migration (0002) and this migration (0003) to be applied in order. No production migration, Access policy change, or deployment is performed by this PR.

## Known limits

- Search is lexical and intentionally bounded; it is not semantic retrieval.
- A maximum of 50 approved claims is supported per snapshot in this first pass.
- The export contains metadata and provenance, not article or book passages.
- The chat model may still misstate or overinterpret evidence; evidence cards remain the authoritative record of what the ledger returned.
