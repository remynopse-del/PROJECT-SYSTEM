# Local semantic retrieval

PROJECT-SYSTEM keeps SQLite FTS as its dependency-free, offline baseline. This optional backend adds dense vector retrieval without making a machine-learning runtime mandatory for normal installation.

## Initial model candidate

The first model candidate is `BAAI/bge-small-en-v1.5`: its model card lists an MIT licence, English support, 384-dimensional embeddings and a 512-token sequence length. The published MTEB table reports 51.68 for its Retrieval (15) aggregate. These are upstream benchmark results, not PROJECT-SYSTEM results.

The model card recommends a query instruction for short-query-to-passage retrieval. The adapter applies that instruction to queries and not to claim text. Its documentation also warns that similarity scores should be interpreted by relative ranking, not as universal confidence thresholds.

Sources:
- https://huggingface.co/BAAI/bge-small-en-v1.5
- https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2

## Install and use

Install the optional dependency:

    pip install -e '.[semantic]'

Download the model once on a trusted machine, then point the adapter at the local model directory. The adapter itself does not fetch models or require a remote embedding API:

    from project_system.semantic import LocalSemanticClaimRetriever
    from project_system.hybrid_search import hybrid_search_claims

    semantic = LocalSemanticClaimRetriever.from_sentence_transformers(
        store, '/models/bge-small-en-v1.5', device='cpu'
    )
    results = hybrid_search_claims(
        store, 'How do rune abilities recover?', semantic_retriever=semantic
    )

Claim vectors are stored in the same SQLite database, keyed by model ID and claim ID. A SHA-256 content hash triggers re-embedding when a claim changes. Query embeddings are computed per search. The vectors are normalised and ranked by dot product.

## Important limitations

- This is an optional English-language research backend, not a universal or multilingual solution.
- The model's upstream MTEB score is not a PROJECT-SYSTEM benchmark result. Build and evaluate a project-specific held-out retrieval set before selecting weights.
- Sentence-Transformers/PyTorch is not yet an Android-native deployment. Mobile/offline deployment needs a separately tested runtime (for example an ONNX-based adapter) and device-specific latency/memory measurements.
- Pre-download and store model files privately; use the local model directory for offline operation.
- Dense similarity is a retrieval signal, not evidence of truth. Claims still require source provenance and review.
- The implementation caches embeddings but does not yet include a background batch-ingestion scheduler, approximate nearest-neighbour index or reranker.