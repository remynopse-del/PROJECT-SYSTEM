# Research and retrieval evaluation

The initial benchmark utility measures:

- **Recall@k**: fraction of expected relevant source IDs present in the retrieved set.
- **Citation precision**: fraction of cited IDs present in the retrieved set.

Metrics are deterministic and intentionally modest. They do not measure truth, source quality, reasoning validity, or independence. Build a reviewed benchmark set with query, expected source IDs, domain, evidence class, and notes before comparing retrieval engines. Include hard negatives, contradictory sources, duplicate-origin reports, fictional-vs-real boundary cases, and questions with no adequate answer.

Do not optimise only for recall: a system that retrieves everything can score well while overwhelming reviewers. Track latency, cost, citation correctness, contradiction recall, and reviewer agreement as separate measures. Establish baseline results with SQLite FTS before introducing vector or graph infrastructure.
