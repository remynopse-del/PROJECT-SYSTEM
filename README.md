# PROJECT-SYSTEM

**System identity:** Scofox. See the [Scofox Mission and Continuity Charter](docs/SCOFOX_MISSION_AND_CONTINUITY.md) for the permanent end goal, offline operation, evidence standards, and safe self-improvement principles.

An evidence-aware research and knowledge engine exploring LitRPG Systems, artificial intelligence, science, hardware, history, mythology, and unexplained phenomena.

## Project status

**Stage:** Research foundation plus deterministic RPG simulation kernel  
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
2. AI, machine learning, continual learning and agent architectures.
3. Cognitive science, neuroscience and consciousness research.
4. Computing hardware, infrastructure and systems engineering.
5. Mathematics, information theory, physics and computation.
6. Biology, evolution, ecology and complex adaptive systems.
7. Philosophy of mind, identity, agency and ethics.
8. Religion, theology and comparative spiritual traditions.
9. Mythology, folklore and cultural history.
10. History, archaeology and ancient technologies.
11. Alchemy, historical magic and the history of experimental practice.
12. Ritual, altered states and cognitive anthropology.
13. Paranormal, supernatural and unexplained claims.
14. Python, computer science, software engineering, testing, security and developer tooling.

The [Intelligence Discovery Research Programme](docs/research/INTELLIGENCE_DISCOVERY_RESEARCH_PROGRAMME.md) defines the research method and evidence classes. The [Continual Learning Experimental Lab](docs/architecture/CONTINUAL_LEARNING_EXPERIMENTAL_LAB.md), [Consciousness and Identity Research Matrix](docs/research/CONSCIOUSNESS_AND_IDENTITY_RESEARCH_MATRIX.md), [Extraordinary Claims Protocol](docs/research/EXTRAORDINARY_CLAIMS_AND_HISTORICAL_PRACTICES_PROTOCOL.md), and [Safe Self-Improvement Policy](docs/architecture/SAFE_SELF_IMPROVEMENT_AND_CAPABILITY_EXPANSION.md) define how findings are evaluated and translated into upgrades.

## Initial prototype

The Python prototype provides:
- Evidence-aware claims, source provenance, SQLite storage, and full-text claim search.
- Metadata-only scholarly catalogue adapters for Crossref, OpenAlex, and arXiv.
- Human-review prompts for missing support, contradictory evidence, and fiction/reality boundaries.
- A provider-neutral model interface plus an OpenAI-compatible adapter for hosted or local endpoints; credentials are read from environment variables.
- Five canonical research divisions with domain-specific evidence checks.
- Bounded domain specialists, independent review, citation allowlisting, and retrieval evaluation.
- A separate deterministic simulation kernel with seeded actions, versioned rules, event hash chains, replay, and verified JSON save/load.
- Initial RPG mechanics: progression, skill unlocks, inventory quantities, quest status transitions, and deterministic combat.
- A context-aware encounter director that considers location, time, player actions, nearby activity, ecology, factions, threats, and encounter cooldowns; quiet outcomes are valid.
- A deterministic habitat ecology prototype that models resource pressure, population changes, mortality, and migration signals for encounter generation.
- Goal-based NPC behaviour using schedules, needs, local context, faction orders, known facts, and bounded personal memories.
- Permission-gated LitRPG canon extraction that stores paraphrased mechanics with book/chapter provenance and coverage records, not raw chapter text.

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

## Local simulation CLI

```bash
project-system sim-init --world-id demo --seed 123 --save demo-world.json
project-system sim-add-entity --save demo-world.json --entity-id hero --attributes '{"strength": 10, "health": 30}'
project-system sim-add-entity --save demo-world.json --entity-id goblin --attributes '{"health": 15}'
project-system sim-act --save demo-world.json --entity-id hero --action grant_xp --amount 150
project-system sim-act --save demo-world.json --entity-id hero --action unlock_skill --skill-id power-strike --required-level 2 --cost-xp 50
project-system sim-act --save demo-world.json --entity-id hero --action combat_attack --target-id goblin --power 6 --defense 8
project-system sim-status --save demo-world.json
```

## Mobile research interface

Run `project-system-web` after `project-system init`, then open `http://127.0.0.1:8765` on the same device. The installable, phone-friendly interface provides read-only browsing and full-text claim search. It binds to localhost by default; do not expose it publicly without authentication and TLS. See `docs/MOBILE_INTERFACE.md`.

## Roadmap

1. Evidence foundation and source catalogue — implemented.
2. Scholarly metadata ingestion and searchable claims — implemented.
3. Bounded model-provider and research-agent interfaces — implemented; provider credentials and endpoint are deployment configuration.
4. Five research division definitions — implemented; specialist-specific datasets and deep source coverage remain.
5. Retrieval evaluation — initial metrics and benchmark specification implemented; reviewed benchmark corpus remains.
6. Deterministic simulation kernel and initial RPG mechanics — implemented; full quest objectives, skill effects, equipment, NPCs, ecology, and world events remain.
7. Authorised LitRPG source ingestion and canon extraction.
8. Mobile-friendly interface, monitoring, backups, and deployment controls.

## Boundaries

The simulation is offline and fictional. It cannot control devices, contact people, spend money, or grant itself permissions. Do not commit secrets, private research data, or copyrighted source text.

See the `docs/` directory for architecture, evidence, ingestion, review, agent workflow, evaluation, model providers, simulation policies, and the [Python engineering mastery roadmap](docs/architecture/PYTHON_ENGINEERING_MASTERY_ROADMAP.md). The progressive [Python learning curriculum](docs/research/PYTHON_LEARNING_CURRICULUM.md), [toolchain research](docs/research/PYTHON_TOOLCHAIN_AND_UPSTREAM_REPOSITORIES.md), and [quality gates](docs/architecture/PYTHON_CODE_QUALITY_GATES.md) are maintained alongside it.
