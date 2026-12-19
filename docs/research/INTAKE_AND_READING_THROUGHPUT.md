# Faster book intake and research throughput

## Objective

Increase the rate at which books become searchable, chapter-located research without skipping source reading, losing context, or promoting uncertain observations into canon. The pipeline is designed for an offline-first research library and a later mobile client.

## Findings from current intake

- The earlier intake record documents nine Book One-to-Nine EPUB editions indexed and validated. A fresh Gmail re-check currently surfaces Books 1, 5, 7, 8 and 9 across two messages. Books 2, 3, 4 and 6 remain in the historical inventory but their attachments were not surfaced by the latest search; do not assume those files are currently available. Recheck alternate filenames/formats or request re-upload before processing those volumes.
- The archives opened successfully as ZIP/EPUB containers. This confirms container integrity, not that every chapter was correctly parsed or reviewed.
- A first naive heading scan over-counted chapters because it matched incidental chapter references and repeated table-of-contents material. Therefore, chapter counts must be derived from the EPUB package spine and navigation, then reconciled with visible chapter headings; regex counts alone are not authoritative.
- Books 2–4, 6 and 10–12 were not surfaced by the latest targeted Gmail searches. This is a search result, not proof that no copy exists elsewhere in the account.

## Recommended intake pipeline

### 1. Gmail inventory pass

1. Search broadly for EPUB, PDF and common ebook formats, then search targeted series/title/volume names.
2. Fetch full attachment metadata once per matching thread; record message ID, attachment part ID, filename, MIME type, byte size, received date and Gmail source link.
3. Retrieve the original attachment bytes once. Do not repeatedly re-download the same attachment for each analysis pass.
4. Calculate SHA-256 and file size; use hashes to detect exact duplicates. Use metadata and similarity checks to flag, not automatically discard, near-duplicates.
5. Preserve edition identity: title, author, publisher/imprint, publication date, ISBN when present, language, format, and source filename.
6. Store permission basis and permitted uses separately from file availability. A file being present in Gmail does not itself grant rights to redistribute or publish its contents.

### 2. EPUB structural indexing

- Read `META-INF/container.xml`, the OPF package document, manifest and spine in reading order.
- Prefer EPUB navigation (`nav`) and NCX entries for chapter names and destinations. Reconcile these against actual XHTML heading text.
- Build a chapter manifest containing stable source ID, book/edition ID, chapter ordinal, displayed chapter label, title, EPUB href, spine position, text length, extraction status and content hash.
- Detect front matter, table of contents, interludes, epilogues, appendices and bonus material as separate document types. Do not count them as numbered chapters unless the edition explicitly does so.
- Preserve paragraph order and heading hierarchy. Do not flatten the whole EPUB into one unstructured text string.
- Keep extracted full text in a private local cache where permitted; the public repository receives only paraphrased notes, source locators and metadata.

### 3. Multi-pass reading

Run separate analytical passes over the same chapter text, with a shared chapter ID and source locator:

1. **Fast structure pass:** chapter title, characters, places, organisations, items, abilities, quests, ranks, explicit numbers, and named System messages.
2. **Canon pass:** read the complete chapter and record only directly depicted or explicitly stated mechanics and world facts.
3. **Mechanics pass:** capture trigger, target, range, cost, resource, duration, cooldown, rank restriction, stacking, resistance, failure mode, counter, and uncertainty where stated.
4. **World pass:** capture ecology, infrastructure, economy, institutions, law, social dependencies, factions, and causal consequences.
5. **Verifier pass:** reopen the relevant source passages and check every note, attribution, number and qualifier. Remove unsupported generalisations.

Automation can pre-index terms and suggest candidate passages, but it must not substitute for reading the complete chapter. A chapter remains incomplete until its full source has been reviewed.

### 4. Parallel branch workflow

Use non-overlapping chapter ranges as separate Git branches. A synthesis branch owns only cross-range terminology, continuity, contradiction and gap reports. Each range branch produces the same schema and never edits another range's files.

Suggested lanes for Book One after Chapter 38:

- `research/book1-ch38-45`
- `research/book1-ch46-70`
- `research/book1-ch71-95`
- `research/book1-ch96-113`
- `research/book1-cross-chapter-synthesis`

These branches are workspaces, not independently running agents. Parallel analysis is genuine only when separate processes actually perform the assigned work. Before merge, compare duplicate claims, source locators, conflicting interpretations, copyright leakage and chapter coverage.

### 5. Research record schema

Every note should include:

- `source_id`, `edition_id`, `book_number`, `chapter_id`, `chapter_title`, `locator`
- `claim_type`: `book_canon`, `character_claim`, `inference`, `game_design`, `law_verified`, or `unverified`
- `claim_text`: concise paraphrase, not copied prose
- `evidence_strength`: explicit, implied, ambiguous, contradicted, or not_checked
- `attribution`: narrator, named character, System display, institution, or researcher
- `mechanic_fields`: trigger, target, cost, duration, cooldown, requirements, effects, limits, counters and unknowns
- `review_status`: `not_started`, `indexed`, `inspected`, `notes_recorded`, `cross_checked`, `verified`
- `reviewer_passes`, `last_verified_at`, `notes_version`

Never promote fiction observations or external analogies to `law_verified`. LAW rules require their own exact authoritative source revision, locator, review and approval.

## Throughput improvements to implement

| Improvement | Benefit | Guardrail |
|---|---|---|
| One-time EPUB parse and cached chapter map | Avoid repeated archive parsing | Cache keyed by file hash and parser version |
| Navigation/spine-aware chapter boundaries | More reliable chapter segmentation | Reconcile against visible headings |
| Batch metadata extraction | Fast discovery of entities and mechanics | Suggestions are not evidence until checked |
| Cross-chapter glossary and entity index | Reduce repeated rediscovery | Preserve aliases and source-specific meanings |
| Chapter-level structured templates | Faster, consistent notes | Keep unknown fields explicitly unknown |
| Independent verifier pass | Catch hallucinations and omissions | Reopen source, not just notes |
| Exact and near-duplicate detection | Avoid researching duplicate editions twice | Keep all source records and choose canonical edition transparently |
| Incremental processing | Resume after interruption | Idempotent jobs with status and hashes |
| Hybrid keyword + semantic retrieval | Find both exact System terms and conceptual matches | Return chapter locators and evidence snippets |

## Evaluation and speed metrics

Measure improvements rather than assuming a faster pipeline is better:

- Intake success rate by format and MIME type.
- EPUB package parse success and chapter-map reconciliation rate.
- Exact duplicate detection precision; near-duplicate review rate.
- Chapter coverage: chapters indexed, fully inspected, notes recorded, cross-checked and verified.
- Claim precision: proportion of sampled notes supported by their cited source.
- Locator accuracy: proportion of notes that resolve to the correct chapter/section.
- Important-mechanic recall on a manually curated test set.
- Contradiction detection precision and recall.
- Average processing time per book and per verified chapter.
- Rework rate: notes corrected or withdrawn after verification.

Do not optimize only for words processed per minute. Optimize for verified, retrievable claims per hour while maintaining chapter coverage and low correction rates.

## Research references

- Databricks, *Build an unstructured data pipeline for RAG*: corpus curation, parsing, metadata enrichment, deduplication, chunking, indexing and incremental ingestion. https://learn.microsoft.com/en-us/azure/databricks/agents/tutorials/ai-cookbook/quality-data-pipeline-rag
- Gmail API, *Batch requests*: batch compatible requests to reduce repeated network overhead. https://developers.google.com/workspace/gmail/api/guides/batch
- Jimeno Yepes et al., *Financial Report Chunking for Effective Retrieval Augmented Generation* (2024): document-structure-aware chunking. https://arxiv.org/abs/2402.05131
- *A Systematic Literature Review of Retrieval-Augmented Generation: Techniques, Metrics, and Challenges* (2025): trade-offs among fixed, semantic, domain-specific and adaptive chunking. https://www.mdpi.com/2504-2289/9/12/320

## Immediate next steps

1. Build a reliable EPUB spine/navigation indexer and test it against all nine recovered editions.
2. Reconcile actual chapter maps against existing research notes and the old `SOURCE.md` ledger.
3. Continue Book One from Chapter 39 while range lanes are populated only as their chapters are actually read.
4. Search Gmail again for missing volumes and alternative formats, then update the source inventory.
5. Add a repeatable benchmark set before tuning chunk sizes, summarisation prompts or retrieval models.