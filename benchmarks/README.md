# Research and retrieval benchmark corpus

This directory will hold reviewed benchmark cases. Do not invent expected source IDs or use model-generated answers as ground truth.

## Case format

Each reviewed case should contain:

- `case_id`: stable identifier.
- `question`: natural-language research question.
- `domain`: one of the five canonical domain IDs.
- `expected_source_ids`: source IDs already registered in the project's evidence store.
- `hard_negative_source_ids`: registered sources that look relevant but do not support the answer.
- `required_checks`: expected evidence, contradiction, uncertainty, or fiction/reality checks.
- `review_notes`: why the expected sources are relevant and what a good answer must not claim.
- `reviewer` and `reviewed_at`: human benchmark approval metadata.

## Benchmark design

Include cases for:
1. Direct factual lookup with clear primary sources.
2. Questions with conflicting credible sources.
3. Repeated reports that share one original evidence chain.
4. A report whose existence is documented but explanation remains uncertain.
5. Fictional mechanics that must not be treated as real.
6. Questions with no adequate evidence, where abstention is correct.
7. Multi-domain questions requiring cross-domain synthesis.

Start with a small, human-reviewed set. Measure retrieval recall@k, citation precision, contradiction recall, unsupported-claim rate, abstention quality, latency, and cost separately. Do not combine them into a single opaque score.

## Template

Copy `case-template.json`, add only real registered source IDs, and obtain human review before treating a case as benchmark ground truth.
