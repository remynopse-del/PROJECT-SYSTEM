# PROJECT-SYSTEM

An evidence-aware research and knowledge engine exploring LitRPG Systems, artificial intelligence, science, hardware, history, mythology, and unexplained phenomena.

## Project status

**Stage:** Research foundation plus deterministic simulation kernel  
**Default branch:** `main`  
**Current focus:** Expand the research engine and build the fictional world simulation without mixing game mechanics with real-world evidence.

## Core principles

- Keep fiction, documented reports, hypotheses, and verified evidence distinct.
- Store provenance for every source-backed claim.
- Preserve uncertainty, contradictions, and review history.
- A documented claim means a source documents a report or statement, not that its explanation is proven.
- Separate knowledge updates from model training.
- Keep autonomous actions bounded, observable, reversible, and subject to human approval.

## Research divisions

1. LitRPG and fictional Systems.
2. Artificial intelligence and scientific research.
3. Computing hardware and infrastructure.
4. Supernatural, extraterrestrial, and unexplained claims.
5. History, ancient civilizations, mythology, magic, and esoteric traditions.

## Initial prototype

The Python prototype provides:
- Evidence-aware claims, source provenance, SQLite storage, and full-text claim search.
- Metadata-only scholarly catalogue adapters for Crossref, OpenAlex, and arXiv.
- Human-review prompts for missing support, contradictory evidence, and fiction/reality boundaries.
- A provider-neutral model interface plus an OpenAI-compatible adapter for hosted or local endpoints; credentials are read from environment variables.
- Five canonical research divisions with domain-specific evidence checks.
- Bounded domain specialists, independent review, and citation allowlisting.
- Retrieval recall and citation precision metrics, plus a human-reviewed benchmark-corpus specification.
- A separate deterministic simulation kernel with seeded actions, versioned rules, event hash chains, replay, verified JSON save/load, and CLI commands.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
project-system init
project-system add-claim --text "Example claim" --classification hypothesis
project-system search-catalog --provider openalex --query "continual learning agents" --limit 10
pytest
```

Windows activation: `.venv\\Scripts\\activate`.

## Roadmap

1. Foundation and evidence store — implemented.
2. Scholarly metadata ingestion and searchable claims — implemented.
3. Bounded model-provider and research-agent interfaces — implemented; concrete live provider adapters remain.
4. Retrieval evaluation — initial metrics implemented; reviewed benchmark corpus remains.
5. Deterministic simulation kernel — implemented; gameplay systems remain.
6. Add progression, skills, inventory, quests, combat, NPCs, ecology, and world events.
7. Connect a selected AI provider with explicit credentials, cost controls, and human review.
8. Add web/mobile interfaces, backups, monitoring, and permission controls.

## Boundaries

The simulation is offline and fictional. It cannot control devices, contact people, spend money, or grant itself permissions. Do not commit secrets, private research data, or copyrighted source text.

See the `docs/` directory for architecture, evidence, ingestion, review, agent workflow, evaluation, and simulation policies.


## Local simulation CLI

```bash
project-system sim-init --world-id demo --seed 123 --save demo-world.json
project-system sim-add-entity --save demo-world.json --entity-id hero --attributes '{"strength": 10, "vitality": 20}'
project-system sim-act --save demo-world.json --entity-id hero --action adjust_attribute --attribute strength --delta 2
project-system sim-status --save demo-world.json
```
