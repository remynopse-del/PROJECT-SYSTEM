# Graphiti temporal-memory pilot

## Status

**Phase 1: portable projection contract implemented.** No Graphiti server, graph database, LLM provider, embedding model or external network connection is used by this pilot. PROJECT-SYSTEM's SQLite database remains authoritative.

## What the adapter exports

- Stable claim IDs, claim text, evidence classification, confidence, rationale and recorded timestamp.
- Stable source IDs and source metadata.
- Claim/source relationships (supports, contradicts, context).
- Explicit source locators stored on each claim/source relationship.
- A temporal placeholder that distinguishes the time PROJECT-SYSTEM recorded a claim from the time the claim became true.

## Important temporal rule

A claim's `created_at` is only its recorded timestamp. It is **not** treated as `valid_from`. Validity start/end remain null and the status is `validity_not_established` until a reviewed source explicitly establishes them. Contradiction or later recording does not silently overwrite earlier evidence.

## Locator gate

Only claim/source links with a non-empty explicit locator are exported as graph episodes. Missing locators are reported in `rejected_links`; the adapter never guesses a chapter, page or section. Claims without any source links are reported separately.

## Usage

```python
from project_system.graphiti_projection import write_temporal_projection

report = write_temporal_projection(
    ".project-system/knowledge.db",
    "private-exports/graphiti-projection.json",
)
print(report["summary"])
```

The JSON is a reviewable, portable interchange file. It is not yet an import into Graphiti. A later adapter must preserve these identifiers and fields, then prove temporal correction, historical queries, duplicate handling, deletion and export before it can be considered for adoption.

## Acceptance gates still pending

1. Export a small reviewed set of claims whose source locators have been checked by a human.
2. Import into an isolated Graphiti test instance with pinned versions.
3. Test added, contradicted, corrected and superseded claims without erasing history.
4. Verify every graph result resolves to canonical SQLite claim IDs and source locators.
5. Verify deletion/retention, duplicate aliases and source independence.
6. Compare current and historical queries against hand-authored expected answers.

No model-weight training occurs. No third-party service is contacted by the projection module.
