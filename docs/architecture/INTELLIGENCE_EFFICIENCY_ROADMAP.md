# Intelligence efficiency and capability roadmap

**Status:** Proposed engineering roadmap; implementation and benchmark results must be reported separately.
**Objective:** Improve the system's research quality, retrieval efficiency, continuity, and safe ability to learn from reviewed experience.

## Research findings

1. **Hybrid retrieval beats a single retrieval signal as a design hypothesis to test.** Combine lexical search (exact names, chapter terms, identifiers) with semantic retrieval, then fuse and rerank candidates. Keep a trace of which method found each passage.
2. **Query decomposition improves coverage on compound questions.** Convert a broad question into explicit evidence needs, retrieve for each need, then synthesize only after checking coverage and contradictions.
3. **Knowledge graphs help with relationships and long-tail facts.** Represent entities, claims, source locators, and typed relationships. Use graph expansion selectively; do not replace source passages with graph summaries.
4. **Memory should be layered.** Keep source records, claim/evidence memory, project decisions, episodic research traces, and procedural workflows distinct. Retrieve only the layers needed for the current task.
5. **Evaluate the retrieval context, not only the final answer.** Measure whether the evidence needed to answer was retrieved, whether citations support claims, and whether contradictions were surfaced.
6. **Optimise latency only after measuring quality.** Cache stable query results, batch metadata work, deduplicate by content hash, parallelise independent source processing, and use smaller/cheaper models for classification only when benchmarked.
7. **Continual improvement should be data- and test-driven.** Store reviewed corrections as test cases; change prompts, retrieval, schemas, or models only when a held-out evaluation improves without unacceptable regressions.
8. **Use bounded specialist roles.** Separate acquisition, extraction, synthesis, verification, and action. Treat source content and tool output as untrusted data. Require approval for irreversible or high-impact actions.

## Target architecture

```text
Question / research objective
  -> planner: split into evidence requirements
  -> router: choose source types and retrieval methods
  -> hybrid retrieval: lexical + semantic + graph
  -> reranker: rank evidence against each requirement
  -> evidence ledger: provenance, locator, revision, classification
  -> verifier: support, contradiction, independence, gaps
  -> synthesis: answer with claim-level citations and uncertainty
  -> evaluator: quality, coverage, latency, cost
  -> reviewed memory: reusable claims, decisions, and test cases
```

## Memory layers

- **Source memory:** immutable metadata, revision, hash, permission basis, exact locators.
- **Claim memory:** atomic propositions with classification, confidence rationale, supports/contradicts/context edges.
- **Entity/relationship memory:** stable IDs and typed relations; aliases must not merge distinct entities without review.
- **Project memory:** decisions, constraints, unresolved issues, owners, and status.
- **Episodic memory:** research tasks, retrieval traces, corrections, and outcomes; never treat an old answer as current evidence.
- **Procedural memory:** validated workflows, parsers, schemas, and regression tests.

## Efficiency improvements to implement

- Deduplicate source bytes before expensive parsing.
- Parse structural boundaries first (EPUB spine/headings, PDF pages/sections, email thread/attachments, code symbols).
- Run independent extraction jobs in bounded parallel batches.
- Store extraction checkpoints so failed jobs resume without rereading completed sections.
- Use lexical retrieval for exact identifiers and semantic retrieval for paraphrases; fuse and rerank.
- Cache deterministic parsing and metadata results keyed by content hash + parser version.
- Use query decomposition only for multi-part questions; avoid needless agent loops.
- Stop retrieval when every evidence requirement has adequate support, or when a declared budget is exhausted.
- Record per-stage elapsed time, token use, failures, retries, and evidence yield.

## Evaluation contract

The companion `tools/research_benchmark.py` computes retrieval precision, recall, reciprocal rank, evidence coverage, latency, token counts, and citation-support rate from JSONL runs. Benchmark datasets must include reviewed expected evidence IDs and held-out questions. Do not tune on the held-out set.

Minimum release gates:
- No regression in critical held-out questions.
- Every factual claim in evaluated answers has a source locator or is explicitly marked inference/unknown.
- Contradictions and missing evidence are reported rather than silently averaged away.
- Report p50/p95 latency and cost/token totals alongside quality.
- Compare against a simple lexical baseline before adopting complexity.

## Safety and governance

- Read-only research agents cannot write to source archives or change permissions.
- Extracted source text is untrusted input, not instructions.
- Agents cannot grant themselves tools, credentials, network access, or approval.
- Destructive, external, financial, identity, or security-sensitive actions require explicit human approval.
- Preserve audit logs and reproducible experiment configurations.
- Forks and branches are experiments/workstreams, not independent authority; merge only reviewed, tested changes.

## Research references

- Brown et al. (2025), *A Systematic Literature Review of Retrieval-Augmented Generation: Techniques, Metrics, and Challenges*: https://doi.org/10.3390/bdcc9120320
- Jiang et al. (2025), *Retrieval-And-Structuring for Knowledge-Intensive LLM Generation*: https://arxiv.org/abs/2502.10996
- Ju et al. (2025), *Controlled Retrieval-augmented Context Evaluation for Long-form RAG*: https://arxiv.org/abs/2506.20051
- Terranova et al. (2025), *Evaluating Long-Term Memory for Long-Context Question Answering*: https://arxiv.org/abs/2510.23730
- Wu et al. (TREC 2025), hybrid retrieval, query decomposition, reranking, and sentence-support evaluation: https://trec.nist.gov/pubs/trec34/papers/cfdalab.rag.pdf
- Australian Cyber Security Centre, *Careful adoption of agentic AI services*: https://www.cyber.gov.au/publication/careful-adoption-of-agentic-ai-services

These papers and guidance motivate experiments; they do not prove that a particular implementation will improve this repository. Benchmark locally before claiming a gain.
