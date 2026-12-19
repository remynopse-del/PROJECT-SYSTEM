# PROJECT-SYSTEM

An evidence-aware research and knowledge engine exploring LitRPG Systems, artificial intelligence, science, hardware, history, mythology, and unexplained phenomena.

## Project status

**Stage:** Foundation prototype  
**Default branch:** `main`  
**Current focus:** Build a traceable research knowledge base before adding autonomous agents or a persistent simulated world.

## Core principles

- Keep fiction, documented reports, hypotheses, and verified evidence distinct.
- Store provenance for every source-backed claim.
- Preserve uncertainty, contradictions, and review history.
- Treat a documented claim as evidence that something was reported, not automatic proof that its explanation is true.
- Separate knowledge updates from model training.
- Keep autonomous actions bounded, observable, reversible, and subject to human approval.

## Research divisions

1. LitRPG and fictional Systems.
2. Artificial intelligence and scientific research.
3. Computing hardware and infrastructure.
4. Supernatural, extraterrestrial, and unexplained claims.
5. History, ancient civilizations, mythology, magic, and esoteric traditions.

Cross-cutting capabilities: source management, evidence review, knowledge graph, research planning, simulation, evaluation, and safety.

## Initial prototype

The Python prototype provides:
- A structured evidence record with an explicit classification.
- A local SQLite database for claims and source provenance.
- A command-line interface to initialise the database, add/list claims and sources, search claims, and search scholarly metadata catalogues.
- Metadata-only adapters for Crossref, OpenAlex, and arXiv.
- SQLite FTS5 claim search and duplicate-safe source registration.
- Explicit links between claims and supporting, contradicting, or contextual sources.
- Human-review prompts for missing support, contradictory evidence, and fiction/reality boundaries.
- Unit tests for core validation.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows:
# .venv\\Scripts\\activate
pip install -e ".[dev]"
project-system init
project-system add-claim --text "Example claim" --classification hypothesis
project-system list-claims
project-system add-source --title "Example paper" --url "https://example.org/paper"
project-system list-sources
project-system search-catalog --provider openalex --query "continual learning agents" --limit 10 --register
project-system search-claims --query "continual learning"
pytest
```

The database is created locally at `.project-system/knowledge.db` by default. Do not commit private research data or copyrighted source text.

## Roadmap

1. **Foundation:** evidence model, source registry, SQLite persistence, tests.
2. **Research ingestion:** permitted web and paper metadata ingestion with provenance.
3. **Retrieval:** full-text and semantic search, with source-linked answers.
4. **Review:** corroboration, contradiction detection, confidence rationale, human review.
5. **Research agents:** specialised, independently reviewed research workflows.
6. **Evaluation:** citation checks, benchmark questions, regression tests, safety tests.
7. **System simulation:** a separate, testable RPG rules and persistent-world engine.
8. **Deployment:** monitored services and interfaces, with explicit permissions and rollback.

## Important boundaries

This project does not claim supernatural explanations are established facts, does not treat fictional mechanics as real-world science, and does not pursue uncontrolled takeover or unrestricted autonomy. Real-world integrations must be permissioned and safety-tested.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/EVIDENCE_POLICY.md](docs/EVIDENCE_POLICY.md), [docs/SOURCE_INGESTION.md](docs/SOURCE_INGESTION.md), [docs/REVIEW_PROTOCOL.md](docs/REVIEW_PROTOCOL.md), and [docs/SYSTEM_SIMULATION.md](docs/SYSTEM_SIMULATION.md).
