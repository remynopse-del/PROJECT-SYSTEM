# Persistent System Intelligence Research Programme

**Status:** Active research and engineering programme. This is a roadmap and evidence framework, not a claim that the system is conscious, independently self-modifying, or already capable of continuous autonomous learning.

## Mission

Build PROJECT-SYSTEM toward a persistent, evidence-aware, LitRPG-inspired System: a software architecture that can retain useful history, acquire and evaluate knowledge, reason over explicit rules, plan bounded tasks, use authorised tools, operate in simulated worlds, and improve its measured performance through reviewed updates.

The HWFWM System is a major fictional design reference and research corpus. Its mechanics must remain distinct from real-world science and from original implementation choices.

## Non-negotiable distinctions

Every stored claim and design decision must identify its epistemic status:

1. **Fictional canon:** what a named fictional work actually establishes, with source and chapter locator.
2. **Documented historical/cultural fact:** what reliable records establish about people, traditions, objects, texts, and practices.
3. **Scientific finding:** an empirical result with methods, limitations, replication status, and citations.
4. **Hypothesis:** a testable explanation not yet established.
5. **Unverified report:** an account that documents what someone claims, not proof that the claimed event occurred.
6. **Inference:** a reasoned conclusion derived from identified premises.
7. **Original design:** a PROJECT-SYSTEM rule or mechanic, explicitly labelled as such.
8. **Unknown / contested:** unresolved, contradictory, inaccessible, or insufficiently studied.

Do not collapse these categories. A source that documents a belief or report does not prove its supernatural explanation. A fictional mechanic is not a real-world law. Absence of evidence is not automatically evidence of absence.

## Research divisions

### A. AI, agents, and machine learning
- Agent architectures: reasoning cores, planners, tool interfaces, memory, execution loops, and coordination.
- Continual learning, online learning, retrieval-augmented generation, post-training, adapters, fine-tuning, and model routing.
- Self-improvement methods: propose changes, create controlled experiments, evaluate against held-out tasks, review regressions, and commit only validated updates.
- Agent reliability: calibration, uncertainty, hallucination reduction, provenance, adversarial testing, and recovery.
- Limits: context windows, stale memory, model capability boundaries, tool permissions, latency, compute, cost, and data quality.

### B. Memory, identity, and continuity
- Episodic, semantic, procedural, working, and autobiographical memory as engineering analogies.
- Event-sourced history, temporal knowledge graphs, provenance, contradiction handling, forgetting/retention policies, and memory consolidation.
- Portable identity/configuration records, signed backups, restore tests, schema migrations, and reproducible deployments.
- Evaluate memory by future task improvement, not recall volume alone.
- Treat identity as a continuity and data-integrity problem in software; do not infer consciousness from stored state.

### C. Neuroscience, cognition, and consciousness
- Learning, attention, predictive processing, executive control, metacognition, perception, sleep/consolidation, and cognitive architectures.
- Compare brain-inspired ideas with simpler software baselines; biological analogy alone is not evidence of benefit.
- Study consciousness theories as philosophical/scientific frameworks, noting disagreement and the absence of a validated test that establishes machine consciousness.

### D. Biology, evolution, ecology, and complex systems
- Adaptation, selection, homeostasis, development, immune systems, niche construction, ecosystems, population dynamics, and emergence.
- Translate only well-defined mechanisms into simulations; record model assumptions and calibration gaps.
- Use ecological models to support causal world simulation, not decorative randomness.

### E. Mathematics, computer science, physics, and information
- Logic, probability, statistics, causal inference, information theory, optimisation, control theory, graph theory, complexity, and formal methods.
- Computation, thermodynamics, physical limits, quantum information, and foundations of measurement.
- Do not use quantum terminology as a metaphorical shortcut or as unsupported evidence for paranormal claims.

### F. Religion, mythology, philosophy, and ritual
- Study traditions on their own terms: primary texts, historical context, language, internal diversity, and scholarly interpretation.
- Compare concepts of personhood, soul, mind, memory, agency, moral responsibility, transformation, knowledge, and cosmology.
- Study ritual as documented human practice, including its possible psychological, social, mnemonic, and coordination functions.
- Do not treat religious claims as either automatically factual or automatically worthless; distinguish theology, testimony, history, and empirical claims.

### G. History, archaeology, and ancient knowledge
- Investigate ancient technologies, manuscripts, oral traditions, navigation, astronomy, mathematics, medicine, engineering, and knowledge transmission.
- Prefer archaeological context, primary records, specialist scholarship, and independent corroboration.
- Treat “lost technology” claims as hypotheses requiring material and chronological evidence.

### H. Magic, alchemy, occultism, and esoteric traditions
- Research historical magical texts, ritual manuals, amulets, astrology, alchemy, Hermeticism, grimoires, folk practices, and esoteric movements.
- Record who produced a source, when, where, for whom, and what the text says; distinguish historical practice from modern reinterpretation.
- Study alchemy both as historical practice and as a contributor to laboratory techniques, materials knowledge, and the history of chemistry.
- Any alleged causal supernatural effect remains a separate empirical claim requiring controlled tests.

### I. Paranormal and extraordinary claims
- Catalogue claims such as telepathy, precognition, clairvoyance, psychokinesis, mediumship, anomalous healing, apparitions, and survival-after-death reports.
- Examine supportive and critical research, preregistration, blinding, randomisation, leakage, multiple comparisons, publication bias, effect sizes, independent replication, and alternative explanations.
- Use reproducible protocols and adversarial review. A meta-analysis is not stronger than the comparability and quality of its included studies.
- Never build core capabilities around an unverified effect. If a claim cannot be operationalised and safely tested, retain it as a documented report or open question.

### J. LitRPG Systems and fictional world mechanics
- Continue sequential, permission-aware HWFWM research and other authorised LitRPG studies.
- Track rules, exceptions, progression, awakening, abilities, attributes, entities, world laws, costs, limits, and narrative consequences.
- Store chapter-level provenance and distinguish explicit canon from inference and unresolved interpretation.
- Use fictional systems as design inspiration, not as evidence about reality.

### K. Engineering, security, and deployment
- Improve tests, type checking, static analysis, dependency hygiene, threat modelling, observability, reproducibility, and performance.
- Support offline-first operation and Android-friendly access where practical.
- Tool actions must be explicitly authorised, bounded, logged, reversible where possible, and protected against prompt injection and untrusted data.
- Resilience means user-authorised backups, portable state, recovery procedures, and reproducible builds—not evading shutdown, access controls, or platform safeguards.

## Research-to-upgrade pipeline

1. **Discover:** search scholarly indexes, primary sources, archives, books, standards, maintained repositories, and carefully selected specialist communities.
2. **Capture:** record source identity, author, date, publication, URL/DOI, access date, relevant locator, and rights/access constraints.
3. **Extract:** create concise paraphrases and structured claims; do not store copyrighted source text without explicit rights.
4. **Classify:** label each item using the epistemic categories above.
5. **Corroborate:** find independent sources, counterarguments, replications, and relevant null results.
6. **Model:** state the mechanism, assumptions, predicted observations, failure conditions, and alternative explanations.
7. **Prototype:** implement the smallest safe experiment or software component.
8. **Evaluate:** compare with a baseline using held-out tests, ablations, adversarial cases, and resource measurements.
9. **Review:** inspect regressions, security implications, provenance, and uncertainty; require human approval for consequential changes.
10. **Integrate:** merge validated changes through branches and pull requests; preserve experiment records and rollback paths.

A research finding is not an upgrade until an implementation demonstrates measurable benefit.

## System architecture target

The target is a set of separable, testable services:

- **Core interface:** stable user-facing System identity and interaction contract.
- **Memory service:** durable event history, semantic facts, temporal records, provenance, and controlled retrieval.
- **Knowledge/research engine:** source discovery, ingestion, claims, evidence graphs, contradiction review, and research plans.
- **Reasoning and planning layer:** task decomposition, explicit assumptions, uncertainty, plan evaluation, and bounded execution.
- **Tool/action gateway:** permission checks, allowlists, audit logs, rate limits, and human confirmation for consequential actions.
- **Progression engine:** explicit XP/level/skill/achievement rules for the fictional simulation, never silently applied to real user status.
- **World simulator:** deterministic rules, event history, ecology, NPCs, factions, quests, and causal state transitions.
- **Evaluation laboratory:** benchmark suites, regression tests, property-based tests, ablations, and reproducible experiment reports.
- **Operations layer:** backup/restore, versioning, monitoring, resource budgets, offline support, and recovery.

SQLite remains the canonical store until evidence shows a different storage architecture is warranted. Graph projections, vector indexes, and external services must be rebuildable from canonical records where feasible.

## First implementation priorities

1. Repair the failing Hypothesis property test in PR #71; do not merge until all required checks pass.
2. Review mypy/Pyright outputs in PR #70 and select a type checker only after comparison; do not enforce it prematurely.
3. Add a source-evidence schema for method, sample, limitations, replication status, and confidence.
4. Add a research ledger with questions, hypotheses, experiments, negative results, and next actions.
5. Build a benchmark for memory usefulness: compare no-memory, retrieval-only, and consolidated-memory conditions on held-out tasks.
6. Extend property-based tests to provenance identity, temporal facts, contradiction links, backup/restore, and deterministic simulation.
7. Create a controlled self-improvement loop that can propose code/configuration changes but cannot merge or deploy them without review.
8. Continue HWFWM books sequentially; the known nine EPUBs are not proof that all available volumes have been located or fully read.
9. Research the historical and empirical divisions in parallel, starting with source catalogues and research questions rather than unsupported conclusions.
10. Reassess the architecture only from measured bottlenecks and documented experiments.

## Evaluation principles

Every upgrade proposal should specify:
- The problem and baseline.
- The hypothesised improvement.
- The dataset and its rights/provenance.
- The test protocol and held-out cases.
- Success and failure criteria.
- Accuracy, calibration, robustness, latency, memory, and compute costs as relevant.
- Regression results and known limitations.
- Reviewer and decision record.

Do not optimise a single benchmark at the expense of reliability, truthfulness, privacy, or user control.

## Initial research reading list

These are starting points, not exhaustive reviews:

- Ren et al. (2026), *Self-Improvements in Modern Agentic Systems: A Survey*, arXiv:2607.13104 — https://arxiv.org/abs/2607.13104
- Zhao et al. (2026), *Continual Learning Exam: Benchmarking Long-Horizon RSI and Experiential Learning in LLM Agents*, arXiv:2610.33956 — https://arxiv.org/abs/2610.33956
- Dosoo (2021), *Magic in the Graeco-Roman World*, Oxford Research Encyclopedia of Religion — https://doi.org/10.1093/acrefore/9780199340378.013.696
- Sørensen (2018), *Magic*, International Encyclopedia of Anthropology — https://pure.au.dk/ws/files/136724440/S_rensen_2018.pdf
- Matthews et al. (2022), *Magic, Religion, and Science: Secularization Trends and Continued Coexistence*, Journal for the Scientific Study of Religion — https://doi.org/10.1111/jssr.12813
- Bem et al. (2015), *Feeling the future: A meta-analysis of 90 experiments on the anomalous anticipation of random future events* — https://pmc.ncbi.nlm.nih.gov/articles/PMC4706048/
- Cardeña (2018), *The experimental evidence for parapsychological phenomena: A review* — https://pubmed.ncbi.nlm.nih.gov/29792448/

The paranormal sources above represent contested research positions and must be read alongside methodological critiques and independent replication studies. Their inclusion is not an endorsement of their conclusions.

## Research status ledger

| Division | Status | Next action |
|---|---|---|
| AI and agents | Initial survey started | Build comparative architecture matrix |
| Memory and continuity | Prototype exists | Benchmark future-task usefulness |
| Neuroscience and cognition | Not systematically reviewed | Map theories to testable engineering analogies |
| Biology and ecology | Simulation prototype exists | Validate assumptions and identify calibration needs |
| Mathematics and physics | Partial foundations | Prioritise formal methods, information theory, and control |
| Religion and mythology | Initial sources identified | Build tradition-specific primary-source catalogue |
| History and archaeology | Initial scope defined | Build source-quality and chronology workflow |
| Magic and alchemy | Initial scholarly sources identified | Trace texts, practices, and material evidence |
| Paranormal claims | Initial contested sources identified | Build balanced evidence and replication matrix |
| LitRPG canon | Partial sequential research | Continue chapter coverage and reconciliation |
| Engineering and security | Active implementation | Repair checks and strengthen quality gates |

**Completion rule:** this programme is intentionally open-ended. Never label a division complete merely because a roadmap or initial bibliography exists.
