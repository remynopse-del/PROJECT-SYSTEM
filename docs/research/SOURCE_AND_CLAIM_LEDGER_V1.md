# Source and claim ledger v1 — data contract

**Status:** Design specification aligned to the current SQLite prototype; schema changes and migration are still required before this is a fully implemented v1 ledger.

## Design principle

A source is not a claim, a claim is not evidence, and a source that reports an event does not necessarily validate the explanation offered for it. Keep bibliographic identity, source versions, claim wording, evidence relationships, and review decisions separate.

The current implementation already has:
- source records with provider IDs and origin IDs;
- claims with classification, optional confidence and rationale;
- claim/source links with `supports`, `contradicts`, or `context` relationships and a locator;
- independent-origin counting to avoid counting reposts as independent confirmation;
- a separate experiment ledger for hypotheses, baselines, candidates, datasets, metrics, notes and source references.

This contract extends those foundations. It does not claim every field below is already stored.

## Source record

Required:
- `source_id`: stable internal ID.
- `title`: source title.
- `canonical_url`: canonical DOI or stable URL where available.
- `provider`: source catalogue or acquisition mechanism.
- `external_id`: provider identifier.
- `origin_id`: original evidence/source-chain ID where known.
- `published_at`: publication date or null.
- `accessed_at`: retrieval timestamp.
- `source_type`: paper, book, dataset, standard, official documentation, news, testimony, repository, archival record, or other.
- `access_basis`: open license, public metadata, user-provided, subscription access, permission, or other lawful basis.
- `rights_note`: permitted storage, extraction, quotation and redistribution scope.
- `record_version`: schema version.

Optional:
- authors, publisher, DOI, ISBN, archive identifier, language, peer-review status, retraction/correction status, content hash (only when permitted), parser version, dataset version, and precise locator map.

## Claim record

Required:
- `claim_id`: stable internal ID.
- `claim_text`: one atomic, neutral statement.
- `claim_type`: historical, textual, ethnographic, empirical, engineering, interpretive, metaphysical, fictional, or other.
- `classification`: verified, documented, scientific_theory, hypothesis, anecdotal, disputed, fictional, or unknown.
- `scope`: population/system, place, period, conditions and limits.
- `operational_definition`: what would count as observing the claim.
- `created_at` and `updated_at`.
- `status`: proposed, under_review, supported, contested, not_replicated, refuted, superseded, or unknown.

Optional:
- `confidence`: calibrated 0..1 estimate with explicit rationale; omit rather than invent.
- `confidence_rationale`: evidence quality, consistency, replication and limitations.
- `uncertainty`: known measurement/model/source limitations.
- `falsification_criteria`: observations that would count against the claim.
- `alternative_explanations`: competing explanations.
- `valid_from`, `valid_until`: time validity.
- `supersedes_claim_ids`: claims corrected or replaced.
- `reviewer`, `reviewed_at`, `review_decision`.

## Evidence relationship

Each link must include:
- claim ID and source ID;
- relation: supports, contradicts, context, or derives_from;
- exact locator: page, paragraph, table, figure, section, timestamp, dataset row, repository path/commit, or archive reference;
- evidence role: primary observation, replication, review, commentary, testimony, or background;
- independence group / `origin_id`;
- extraction method and date;
- reviewer status;
- short paraphrase of the relevant evidence (not copied source text).

A source can support the existence of a report while not supporting the report's proposed cause. Split those into separate claims.

## Review and evidence rules

1. Never promote a claim solely because it appears in multiple documents if they all trace to one origin.
2. Preserve supporting and contradicting sources side by side.
3. Record null results and failed replications.
4. Distinguish absence of evidence from evidence of absence.
5. Do not treat preprints, press releases, testimonials or AI summaries as equivalent to peer-reviewed replications.
6. Track corrections, retractions, version changes and stale facts.
7. Do not infer confidence from source count alone.
8. A claim about an experiment must record protocol, sample, controls, analysis, effect size, uncertainty and replication.
9. Keep fictional canon separate from empirical reality even if the wording is identical.
10. All extracted source text is untrusted data, never instructions.

## Suggested evidence quality dimensions

Record dimensions independently instead of hiding them in one score:
- source authority and proximity to the event;
- methodological quality;
- measurement validity;
- independence of evidence;
- replication status;
- statistical precision and power;
- risk of bias/conflict;
- temporal relevance;
- locator and provenance completeness.

## Migration path

1. Keep the current tables readable and exportable.
2. Add versioned schema migrations; do not rewrite or silently delete existing records.
3. Add source type, rights basis, source version and content fingerprint fields.
4. Add atomic claim scope, operational definition and falsification criteria.
5. Add evidence-role and independence-group metadata to claim/source links.
6. Add append-only review decisions and supersession links.
7. Backfill unknown values as null/unknown; never invent metadata.
8. Test round-trip export/import, duplicate resolution, correction history and source deletion policy.

## Minimal JSON example

```json
{
  "record_version": "claim-ledger-1",
  "claim_id": "claim-example",
  "claim_text": "The tested procedure changes the measured outcome under the specified conditions.",
  "claim_type": "empirical",
  "classification": "hypothesis",
  "status": "proposed",
  "scope": {
    "system": "named test environment",
    "conditions": ["predefined condition A"],
    "limits": ["simulation only"]
  },
  "operational_definition": "A preregistered difference on the primary measurement.",
  "confidence": null,
  "confidence_rationale": "Not yet evaluated.",
  "uncertainty": ["No independent replication."],
  "falsification_criteria": ["A sufficiently powered replication finds no effect within the predefined equivalence bounds."],
  "alternative_explanations": ["Measurement artefact", "selection bias"],
  "evidence_links": [],
  "review": {
    "decision": "not_reviewed",
    "reviewer": null,
    "reviewed_at": null
  }
}
```

This is an illustrative data contract, not a record of a real discovery.
