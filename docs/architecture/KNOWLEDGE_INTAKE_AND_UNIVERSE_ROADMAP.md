# Knowledge Intake Throughput and Universe-System Roadmap

Status: living engineering/research roadmap. Implemented components are identified below; proposed work is not presented as completed or benchmarked.

## North-star objective

PROJECT-SYSTEM is intended to become a coherent, persistent, rule-governed universe simulation: it should represent entities, environments, resources, institutions, causal events, progression, and agents whose actions change the world. Research intake is infrastructure for that objective, not the final product.

## Current implementation status (verified repository state)\n\n- Hybrid lexical/optional semantic claim retrieval and auditable multi-part research planning have been merged (PR #48). Semantic inference remains optional and requires a configured encoder; Android-native inference is not claimed.\n- Portable SQLite backup, SHA-256 verification and guarded restore have been merged (PR #48). Backups are not encrypted and must be stored privately.\n- Sequential Book 1 chapter research notes through Chapter 113 have been merged (PR #50). Chapters 1–28 still require source audit and reconciliation; this is not a claim that Book 1 is fully reconciled.\n- The JSONL retrieval benchmark remains a proposed/reviewing change until its dedicated tests pass in CI.\n\nThe system must never confuse:
- source observation (what a source explicitly states),
- source interpretation (a reasoned reading),
- scientific or historical evidence,
- inference (a conclusion supported but not directly stated),
- verified LAW rules (only exact, reviewed, approved source rules),
- original game/system design.

No intake speed optimisation may weaken provenance, permission checks, contradiction handling, or review gates.

## 1. Intake pipeline: separate fast path from deep path

### Fast path: make every source discoverable
1. Acquire from authorised sources (including user-authorised Gmail attachments); record source identity, sender/provider, date, edition, permission basis and acquisition event.
2. Hash original bytes (SHA-256); retain exact-duplicate links and edition relationships.
3. Extract container metadata and document structure without persisting copyrighted raw text in the public repository.
4. Build a structural index: book/document -> part -> chapter/section -> scene/paragraph locator.
5. Record extraction warnings, parser version, source hash and confidence.
6. Make the source searchable by metadata and locator immediately, even before deep review.

### Deep path: turn sources into reviewed knowledge
1. Detect chapter/section boundaries and choose chunk strategy based on document structure.
2. Pre-scan candidate entities, mechanics, rules, events, quantities and named locations.
3. Read the complete relevant chapter/section with adjacent context; pre-scan is triage, not review.
4. Extract atomic claims, each with a source locator and evidence class.
5. Run independent specialist passes where useful (mechanics/progression; ecology/environment; institutions/economy; characters/social consequences; chronology/causality).
6. Reconcile duplicates, support, contradiction, scope and exceptions.
7. Human/reviewer gate for canon promotion and any executable rule.
8. Store reusable summaries, entity links, claim relationships and review history.

## 2. Adaptive document segmentation

Do not use one fixed token window for every source. Select a strategy by source structure:
- EPUB/HTML: OPF spine and semantic headings first; preserve chapter and scene boundaries.
- PDF: page/heading layout, tables and figures; retain page locators and inspect rendered pages when extraction is uncertain.
- Email: message/thread boundaries, attachment identity and quoted-reply deduplication.
- Code/specifications: symbol, section and dependency boundaries.
- Research papers: abstract, methods, results, limitations and references as distinct units.

A chunk should preserve complete definitions, conditions, exceptions, examples and references. If a rule explanation crosses a boundary, include a linked context window rather than silently splitting it.

Candidate quality checks (inspired by adaptive-chunking research): reference completeness, within-chunk cohesion, document-context coherence, block integrity and size compliance. These are evaluation signals, not assumed truths; benchmark them on our own LitRPG and LAW corpora.

## 3. Retrieval and memory layers

Use a hybrid, layered design rather than forcing all knowledge into one representation:
- Structural index: exact source/edition/chapter/page/section lookup.
- Lexical search: names, exact phrases, identifiers, numbers and rare terms.
- Semantic retrieval: conceptually related passages and claims.
- Entity registry: stable IDs, aliases, relationships and source-backed descriptions.
- Claim graph: supports, contradicts, qualifies, depends-on, occurs-before/after and derived-from.
- Experience index: successful retrieval/reasoning traces reusable for similar future questions, always revalidated against current source versions.

Retrieval should escalate adaptively: answer from a small evidence set when sufficient; retrieve neighbouring sections, cross-source evidence or specialist review when gaps remain. Never let a cached answer outrank current primary evidence.

## 4. Parallel research branches and merge gates

Branches are independent workstreams, not autonomous agents. Keep work small, reviewable and source-located.

Suggested branches:
- `research/ingestion-core`: source adapters, metadata extraction, hashing, permissions and parser tests.
- `research/segmentation-benchmarks`: adaptive chunking strategies and quality metrics.
- `research/retrieval-memory`: hybrid retrieval, entity resolution, graph links and trace reuse.
- `research/book-canon`: sequential chapter reviews and canon reconciliation.
- `research/science-history`: external scientific/historical evidence with dated citations.
- `research/law-verification`: exact LAW source revision, locator, review and approval.
- `simulation/world-model`: causal world state, resources, ecology, factions, NPC goals and event provenance.
- `simulation/evaluation`: deterministic replay, invariants, scenario tests and performance benchmarks.

Merge policy:
1. Each PR states scope, evidence class, source revisions, files changed, tests run and known gaps.
2. A fast validation gate checks formatting, schema, metadata integrity, source locators, duplicate IDs and unit tests.
3. Independent review checks evidence classification, contradiction handling and permission scope.
4. Integration tests validate cross-module contracts and deterministic replay.
5. Merge only when required gates pass; otherwise keep the branch open and record blockers.

## 5. GitHub Actions workflow design

Use a small orchestration workflow with reusable deterministic workflows:
- Intake validation: run parser/unit tests and metadata schema checks.
- Matrix validation: test supported Python versions and representative source fixtures.
- Research-note validation: verify required evidence labels, locators, source IDs and review status.
- Simulation validation: run deterministic seeds, replay/hash checks and world invariants.
- Integration: run after independent gates complete.
- Scheduled maintenance: detect stale source inventories, broken links, unreviewed claims and dependency updates.

Use path filters to avoid running expensive simulation jobs for prose-only changes, but do not path-skip a check configured as a required PR status. Keep permissions minimal; workflows should not receive secrets unless a specific job needs them. Pin third-party actions to immutable commit SHAs where practical. Cache parser/model artefacts only with explicit version keys and integrity checks.

## 6. Throughput and quality benchmark

Record baseline before optimisation. Report both speed and quality:
- sources acquired/hour;
- chapters structurally indexed/hour;
- chapters fully reviewed/hour;
- extraction success rate and malformed-source rate;
- chapter/paragraph locator precision;
- claim precision and reviewer correction rate;
- duplicate and near-duplicate detection precision/recall;
- contradiction recall;
- retrieval answer accuracy and evidence coverage;
- citation/source-locator correctness;
- token, compute and storage cost per reviewed chapter;
- time from source arrival to searchable index and to approved knowledge.

Run an ablation matrix: baseline vs structural parsing vs adaptive segmentation vs pre-scan vs parallel specialist passes vs hybrid retrieval vs trace reuse. Change one factor at a time where possible. A faster pipeline is only an improvement if quality and provenance remain stable or improve.

## 7. Universe model: what intake is building toward

Knowledge must ultimately support a persistent causal model, not just a library of descriptions. Core model layers:
1. Ontology: entities, types, identity, properties and relationships.
2. Rules: reviewed constraints, preconditions, effects, costs, exceptions and scope.
3. State: world time, location, resources, populations, health, inventory, progression and institution state.
4. Agents: goals, needs, beliefs, knowledge limits, plans and bounded memory.
5. Environment: geography, climate, habitats, magical/physical fields and infrastructure.
6. Causality: actions -> conditions -> effects -> events -> persistent consequences.
7. Observation: what each agent/player/system can actually perceive.
8. Governance: permission, safety, audit, rollback, approval and versioning.
9. Presentation: mobile-first interfaces and restrained, context-sensitive communication.

Every simulation event should identify its initiating action or process, preconditions, rules invoked, state changes, provenance and deterministic replay data where applicable. Unknown rules fail closed; they do not become executable because a book or model suggested them.

## 8. Learning loop and boundaries

The system may improve its indexes, extraction prompts, retrieval plans and tested code through reviewed changes. It must not autonomously rewrite its own governing rules, alter credentials, expand permissions, or silently promote unverified claims. Keep a versioned evaluation set and compare every change against regression cases.

Book text and other protected source material must remain within the permission scope granted by the rights holder. Public repository outputs should be metadata, locators and original paraphrases, not raw copyrighted chapters, unless explicit written rights permit otherwise.

## 9. Immediate implementation sequence

1. Runtime-test and harden the existing EPUB indexer with synthetic fixtures and all currently available EPUBs.
2. Produce a canonical source manifest with hashes, edition relationships, chapter locators and parser warnings.
3. Add a schema for atomic claims and evidence relationships.
4. Add a small, hand-reviewed benchmark set with expected chapter locators and claim labels.
5. Add reusable GitHub Actions validation workflows and a parallel matrix for parser fixtures.
6. Benchmark baseline and each optimisation before selecting a default.
7. Continue sequential Book One review while parallel branches work on ingestion, retrieval and simulation.
8. Integrate reviewed knowledge into the universe ontology and causal simulation only through explicit gates.

## Research basis

This design is informed by current work on adaptive chunk selection and intrinsic chunk-quality metrics, topic-graph retrieval for long-document QA, structure-aware on-demand memory, and GitHub reusable/matrix workflows. These publications and platform docs are design inputs; their reported results are not assumed to transfer directly to our corpus.

- Adaptive Chunking (LREC 2026): https://aclanthology.org/2026.lrec-1.903/
- Topic-Graph-based RAG (Neurocomputing, 2026): https://doi.org/10.1016/j.neucom.2025.132447
- DocTrace (2026): https://arxiv.org/abs/2606.10921
- GitHub reusable workflows: https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations
- GitHub workflow syntax and matrix strategy: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax


## Additional research refinement — ingestion chunks vs retrieval context

Recent long-document RAG work supports separating the document's stored segmentation from the context activated for a particular question:

- **Adaptive Chunking (LREC 2026):** selects chunking strategies per document and evaluates reference completeness, within-chunk cohesion, document-context coherence, block integrity and size compliance. PROJECT-SYSTEM should benchmark segmentation quality directly instead of assuming one fixed chunk size is best. https://aclanthology.org/2026.lrec-1.903/
- **Topic-Graph RAG (Neurocomputing, 2026):** labels small text units with topics, links related units in a sparse graph, and expands retrieval to relevant neighbours. This can preserve cross-chapter dependencies without returning every adjacent passage. https://doi.org/10.1016/j.neucom.2025.132447
- **SmartChunk Retrieval (2025 preprint):** adapts the abstraction level of retrieved chunks to the query and compresses the selected context. Treat this as a candidate design to benchmark, not a proven universal improvement. https://arxiv.org/abs/2602.22225
- **LongRefiner (ACL 2025):** uses document hierarchy and query-aware refinement to reduce noise and inference cost. Its reported results are research-specific and should not be assumed to transfer directly to EPUB corpora. https://aclanthology.org/2025.acl-long.176/

### Resulting architecture decision

Keep two layers:

1. **Canonical ingestion units:** preserve chapters, sections, paragraphs, tables, code symbols and email/attachment boundaries with stable source locators. These units must remain reproducible and source-faithful.
2. **Query-time evidence bundles:** dynamically gather a question-relevant set of claims and nearby dependencies from the topic graph, then expand or compress the context to fit the task.

Do not destructively re-chunk the canonical source whenever a new query arrives. Store the original structure and allow multiple derived retrieval views. Evaluate each retrieval strategy on answer accuracy, evidence coverage, citation precision, duplicate rate, latency and cost.
