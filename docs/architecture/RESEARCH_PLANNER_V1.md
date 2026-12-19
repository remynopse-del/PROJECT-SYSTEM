# Research planner v1

**Status:** Prototype. Plans are proposals until a human or trusted review process accepts them.

## Purpose

Turn a compound research question into explicit evidence needs, retrieve for each need, combine candidate claims, and report uncovered needs. This is a deterministic orchestration layer; it does not generate subquestions or assert that a plan is correct.

## Flow

1. A human or model proposes subquestions.
2. `build_research_plan` validates, normalises and deduplicates them.
3. Each need is searched independently through `hybrid_search_claims`.
4. The results are fused across needs with reciprocal-rank fusion.
5. The output records which needs each claim addresses and which needs returned no candidates.

## Important boundaries

- The original parent question is retained in the plan and result.
- Every plan remains `proposed`; execution does not imply approval.
- A missing retrieval result means **not found by current retrievers**, not proof that evidence does not exist.
- A covered need means at least one candidate was returned, not that the candidate is sufficient or correct.
- Semantic retrieval is optional and supplied by a caller. No embedding model is bundled or claimed.
- Query decomposition is only useful when the question has multiple distinct evidence needs. Simple questions should use direct retrieval.
- Candidate retrieval, evidence verification and final answer synthesis remain separate stages.

## Evaluation to add

Use a reviewed, held-out set of parent questions with:
- required evidence needs;
- expected claim/source IDs per need;
- relevant but insufficient candidates;
- known contradictions;
- no-answer cases.

Report per-need Recall@k, parent-level need coverage, MRR, precision, contradiction discovery, citation support, latency and model/token cost. Do not tune against the held-out set.

## Research basis

TREC 2025 RAG submissions use query decomposition and rank fusion to address long, multi-part questions; the NIST proceedings also document evidence coverage and sentence-support evaluation. ACL 2025 research evaluates decomposition plus reranking for multi-hop retrieval. These findings motivate a local benchmark, not an assumption that this implementation improves quality.

- TREC 2025 RAG proceedings: https://pages.nist.gov/trec-browser/trec34/rag/proceedings/
- Ammann, Golde and Akbik (ACL 2025): https://aclanthology.org/2025.acl-srw.32/
