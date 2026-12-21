# PROJECT-SYSTEM

**System identity:** Scofox. See the [Scofox Mission and Continuity Charter](docs/SCOFOX_MISSION_AND_CONTINUITY.md) for the long-term real-world System ambition, operating boundaries, evidence standards, and continuity principles.

An evidence-aware research and engineering platform exploring AI, science, hardware, history, mythology, extraordinary claims, and fictional System design. The real-world mission is an ambition to investigate and build capabilities—not a claim that supernatural mechanics have been demonstrated.

## Verified project status

**Last repository review:** 2026-12-21  
**Default branch:** `main`  
**Current stage:** substantial local research/simulation prototype plus a deployed Cloudflare control plane and a manually verified metadata-research cycle; first automatic daily run pending.  
**Current focus:** correct operational status, evidence/claim traceability, a reproducible scientific-discovery benchmark, and safe cloud deployment preparation.

The authoritative, dated status—including what is implemented, what is only scaffolded, what is not running, and the next gates—is [Scofox Current Status](docs/SCOFOX_CURRENT_STATUS.md).

### Important distinction

- **Implemented locally:** evidence-aware source/claim storage and search, metadata catalogue adapters, bounded agent interfaces, evaluation scaffolding, deterministic RPG/world simulation, NPC/ecology prototypes, and authorised canon extraction.
- **Deployed and verified:** Cloudflare Worker, D1 database and initial migration, encrypted runtime secret, GitHub repository secrets, and authenticated API path.
- **End-to-end test:** GitHub Actions manual run succeeded; Crossref, OpenAlex and arXiv returned 15 metadata records and all 15 were stored in D1. The first naturally scheduled daily run is still pending verification.
- **Not yet implemented:** full-text research synthesis, automatic claim extraction/review, and autonomous claim evaluation.
- **Research status:** the real-world System programme is an initial research map, not an exhaustive internet review or completed systematic review.

Do not describe a merged workflow as a live service, a bibliographic record as scientific evidence, a simulation as a physical discovery, or persistent memory as model-weight training.

## Core principles

- Keep fiction, documented reports, hypotheses, and verified evidence distinct.
- Store provenance for every source-backed claim.
- Preserve uncertainty, contradictions, null results, and review history.
- A documented claim means a source documents a report or statement, not that its explanation is proven.
- Separate knowledge updates from model training.
- Keep autonomous actions bounded, observable, reversible, and subject to human approval.
- Preserve a $0/month target where legitimate free capacity permits; never silently pay or evade quotas.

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
11. Magic across cultures and history: folk magic, ceremonial magic, grimoires, spell traditions, witchcraft history, occult movements, divination, talismans, and contemporary practice.
12. Alchemy, ritual, altered states, esoteric philosophy, and the history of experimental practice.
13. Paranormal, supernatural, religious, spiritual, and unexplained claims—studied in their own contexts and evaluated with appropriate evidence standards.
14. Python, computer science, software engineering, testing, security and developer tooling.

The [General Magic Research Programme](research/GENERAL_MAGIC_RESEARCH_PROGRAMME.md) expands the historical, cultural, practical, spiritual, occult, and empirical study of magic across traditions. The [Real-World System Research Programme](research/REAL_WORLD_SYSTEM_RESEARCH_PROGRAMME.md) maps the wider research tracks. The [Intelligence Discovery Research Programme](docs/research/INTELLIGENCE_DISCOVERY_RESEARCH_PROGRAMME.md), [Extraordinary Claims Protocol](docs/research/EXTRAORDINARY_CLAIMS_AND_HISTORICAL_PRACTICES_PROTOCOL.md), and [Safe Self-Improvement Policy](docs/architecture/SAFE_SELF_IMPROVEMENT_AND_CAPABILITY_EXPANSION.md) define supporting methods and safeguards.

## Initial prototype

The Python prototype provides:
- Evidence-aware claims, source provenance, SQLite storage, and full-text claim search.
- Metadata-only scholarly catalogue adapters for Crossref, OpenAlex, and arXiv.
- Human-review prompts for missing support, contradictory evidence, and fiction/reality boundaries.
- A provider-neutral model interface plus an OpenAI-compatible adapter; credentials are read from environment variables.
- Bounded domain specialists, independent review, citation allowlisting, and retrieval evaluation.
- A separate deterministic simulation kernel with seeded actions, versioned rules, event hash chains, replay, and verified JSON save/load.
- Initial RPG progression, skills, inventory, quest transitions, and deterministic combat.
- Context-aware encounter generation, habitat ecology, and goal-based NPC behaviour.
- Permission-gated LitRPG canon extraction with paraphrased mechanics and book/chapter provenance rather than raw chapter text.

These are prototype capabilities; they do not imply a deployed, continuously operating cloud System.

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

## Next milestones

1. Publish one truthful status source and keep it synchronized with deployment evidence.
2. Define and implement a normalized source registry and claim/evidence ledger with provenance, deduplication, contradiction links, confidence rationale, and falsification criteria.
3. Integrate Science-Gym behind an optional, isolated benchmark adapter; establish baseline agent performance before attempting real-world experiments.
4. Expand scholarly ingestion carefully: metadata first, then licensed/open full text with provenance and rights checks; extract candidate claims for review, not automatic truth.
5. Complete D1/local adapter contract tests, lease recovery, audit trail, rate limiting, and dashboard-specific authentication.
6. Verify the first automatically scheduled cloud research run at 08:00 UTC (Cloudflare enqueue) and 08:05 UTC (GitHub Actions runner); then extend metadata-only ingestion with licensed/open full-text handling and source-grounded claim review.
7. Build the mobile System status interface after secure authentication and reliable status APIs exist.
8. Prototype an Earth-observation digital twin using public datasets and uncertainty-aware models.
9. Build a broad magic research programme spanning world traditions, historical sources, practical claims, ritual studies, alchemy, folklore, occultism, and testable extraordinary effects; include positive findings, negative findings, replication and alternative explanations.
10. Expand simulation and supervised physical-world research only when evaluation and safety gates justify it.

## Boundaries

The simulation is fictional and local unless explicitly deployed. It cannot control devices, contact people, spend money, or grant itself permissions. Do not commit secrets, private research data, or copyrighted source text. Cloud deployment, account creation, paid upgrades, credential changes, and physical-world actions require explicit approval.

See the `docs/` directory for architecture, evidence, ingestion, review, agent workflow, evaluation, model providers, simulation policies, and the [Python engineering mastery roadmap](docs/architecture/PYTHON_ENGINEERING_MASTERY_ROADMAP.md).
