# Ragas evaluation pilot and scale-out decision gates

## Status

**Evaluation protocol only; no Ragas package or evaluation run has been added.** PROJECT-SYSTEM's deterministic benchmark remains the release baseline. Ragas is a candidate for supplemental model-judged diagnostics, not a replacement for source-ID and locator checks.

Ragas documentation: https://docs.ragas.io/en/stable/

## Why evaluate Ragas

Ragas provides evaluation datasets, metrics and experiment workflows for RAG applications. The project should test whether it adds diagnostic value beyond the existing local benchmark.

Current deterministic baseline:
- expected and retrieved evidence IDs;
- precision, recall, reciprocal rank and evidence coverage;
- citation support flag;
- latency and token totals.

Ragas can potentially add:
- context precision and context recall;
- faithfulness of answer statements to retrieved context;
- answer relevancy;
- noise sensitivity / robustness to irrelevant context.

Metric names and implementations can change across Ragas versions. Pin a tested version and record the exact metric configuration and judge model.

## Frozen evaluation set

Create a small, manually reviewed set before installing Ragas. It must be permission-cleared and contain no raw copyrighted book chapters in the public repository.

Each private test case should include:
- stable question ID and parent question;
- question text;
- expected source IDs and exact locators;
- expected evidence requirements (atomic checklist);
- known contradictions and counter-evidence;
- expected abstention/no-answer cases;
- reference answer written as a concise paraphrase;
- split: development or held-out;
- reviewer and review date.

Keep question text and any context excerpts in the permitted private test environment. Public benchmark fixtures should use synthetic or openly licensed content. Never use generated reference answers as proof of source truth.

Recommended initial size: 30–50 questions across several research shapes, then expand after a pilot. Ensure at least one quarter are difficult cases: contradictions, incomplete sources, misleading context, ambiguous attributions, and no-answer questions. This is a starting design, not a statistically powered benchmark.

## Paired experiment

Run the current PROJECT-SYSTEM pipeline and Ragas on identical frozen retrieval outputs and answer drafts. Do not change retriever, prompt, model or context between arms during the first comparison.

For each case record:
- question ID, dataset split, source IDs and locator IDs;
- retrieved context IDs and ranking;
- answer draft and claim-to-source mapping;
- deterministic baseline scores;
- Ragas package version, metric versions and judge configuration;
- raw judge outputs in private experiment storage, aggregate scores in reports;
- latency, token use, retries and estimated cost;
- human adjudication for a stratified sample and all disagreement cases.

Run judge-based metrics at least twice on a sample to estimate variance. If metric scores disagree with human review or deterministic provenance checks, investigate; never average away a failed locator or unsupported citation.

## Metric interpretation

| Metric family | What it can help diagnose | What it cannot establish |
|---|---|---|
| Context precision | Whether relevant retrieved passages rank above irrelevant ones | Whether a passage is true or authoritative |
| Context recall | Whether retrieved context covers reference evidence | Whether the reference evidence set is complete |
| Faithfulness | Whether generated answer statements are supported by supplied context | Whether the context itself is correct |
| Answer relevancy | Whether the answer addresses the question | Whether the answer is factually correct |
| Noise sensitivity | Whether irrelevant context distorts the answer | Robustness to every prompt-injection or adversarial case |

The judge model is another fallible component. Store judge identity/version and prompts; treat its outputs as diagnostic labels with uncertainty, not ground truth.

## Release gates

Ragas can be adopted only if:
1. It produces actionable error diagnoses not already provided by deterministic tests.
2. It does not conceal missing source IDs, invalid locators, contradictions or citation errors.
3. Results are repeatable enough for the intended use and variance is reported.
4. Runtime, token use and provider cost are acceptable.
5. The evaluation set is frozen before tuning and has a held-out split.
6. No raw copyrighted text or private user material is committed to the repository.

Do not use a single composite Ragas score as a release gate. Keep hard deterministic gates for locator resolution, citation allowlists, source hashes and evidence classifications.

## Proposed implementation sequence

1. Author and review synthetic/openly licensed test fixtures.
2. Extend the private experiment runner to export a stable Ragas dataset format without embedding source text in the public repo.
3. Add Ragas as a separate optional extra only after a version/API compatibility check.
4. Run the paired experiment with a fixed judge model and record cost/variance.
5. Manually adjudicate failures and decide whether to keep, narrow or reject the dependency.
6. Add only the useful metrics to the evaluation report; preserve deterministic baseline output.

## Qdrant scale-out gate

Qdrant remains deferred. The existing SQLite FTS and caller-supplied semantic retriever are the baseline. Before adding a Qdrant service, compare all retrieval methods on the same embeddings, corpus, payload filters and held-out questions.

Measure:
- Recall@k, MRR and precision at several k values;
- metadata/provenance filter correctness;
- hybrid lexical + vector performance;
- index build time, memory, disk footprint and query latency;
- update/delete behavior and stale-vector handling;
- backup/restore and offline operation;
- operational burden on a single-user Android-first workflow.

Adopt Qdrant only if corpus size or measured latency/recall justifies a separate service. Keep SQLite source records and lexical search authoritative. Vector similarity is never evidence of truth.

## Cognee comparison gate

Cognee is an alternative integrated memory stack, not an automatic companion to Graphiti. Compare it with the current layered memory plus Graphiti projection using the same small reviewed tasks:
- source provenance and exact locators;
- temporal additions, contradictions, corrections and supersession;
- entity aliases and duplicate resolution;
- retrieval quality and explainability;
- export/import portability;
- deletion and retention controls;
- dependency, model and database footprint;
- recovery after interruption.

Do not run both stacks in production by default. Choose one narrow capability only if it beats the existing architecture on measured outcomes and preserves portable canonical records.

## LlamaIndex connector gate

Do not add LlamaIndex as a second general retrieval framework. Use it only when a named connector or parser gap remains after Docling and existing intake adapters are evaluated.

For each candidate connector, require:
- explicit source identity, revision, hash and permission basis;
- stable locators at page/chapter/message/record level;
- incremental sync and deletion propagation;
- rate-limit and retry behavior;
- no instruction execution from retrieved content;
- deterministic fixtures and a comparison against a direct API adapter.

A connector is useful only if it improves acquisition coverage without weakening provenance or creating duplicate source-of-truth stores.
