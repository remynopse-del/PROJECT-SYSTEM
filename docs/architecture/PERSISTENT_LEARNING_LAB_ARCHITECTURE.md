# Persistent Learning Laboratory Architecture

**Status:** research and implementation design; not an implemented autonomous learner.

## Purpose

Give PROJECT-SYSTEM a reproducible way to test whether experience improves future performance. The target is not merely larger memory or a higher benchmark score. A learning change must improve a later decision or task, transfer to a related task where appropriate, avoid harmful regressions, and remain auditable.

This laboratory is an experimental subsystem. It does not modify the hosted assistant's model weights, grant independent background execution, or authorize unrestricted self-modification.

## Research basis

The design is motivated by several complementary findings:

- **MemoryArena (ICML 2026):** memory and action should be evaluated together across interdependent multi-session tasks. Strong recall on isolated memory tests does not guarantee successful use of memory in later tasks.
  - https://proceedings.mlr.press/v306/he26am.html
- **AgentMemoryBench (Lifelong Agent @ ICLR 2026):** system/experiential memory and user/personal memory are distinct capabilities that can co-evolve and should be assessed jointly but separately.
  - https://openreview.net/attachment?id=MSXbrNExax&name=pdf
- **DejaVuBench (December 2026 preprint):** long-horizon memory and experience transfer can be unstable across seeds; a retained lesson can create persistent performance differences. Treat as a preprint and independently verify its claims before relying on them.
  - https://borowiecki.dev/pdf/2612.10884
- **ResearchGym (2026):** end-to-end research agents show a large capability/reliability gap, with failures in long-horizon planning, resource management, and task completion.
  - https://arxiv.org/abs/2602.15112
- **A Self-Improving Coding Agent (2025):** bounded coding-agent self-editing can improve selected benchmarks, but this does not establish general recursive self-improvement or safe autonomous deployment.
  - https://arxiv.org/abs/2504.15228
- **Hippocampal learning research:** biological memory involves complementary learning timescales, flexible maps and consolidation; these are inspirations for computational experiments, not direct software blueprints.
  - https://www.annualreviews.org/content/journals/10.1146/annurev-neuro-102423-100258
  - https://www.nature.com/articles/s41593-023-01382-9

## Design principles

1. **Experience is not automatically knowledge.** Store observations, actions, outcomes, feedback and context separately.
2. **Memory is useful only if it changes future performance.** Measure downstream task success, not just recall.
3. **Separate memory classes.** Distinguish factual/user memory, episodic experience, procedural lessons, world-state memory and source-backed research claims.
4. **Preserve provenance.** Every extracted lesson links to its originating episode, evidence and confidence.
5. **Retain uncertainty.** Unknown, disputed, inferred, fictional and verified information must never silently collapse into one category.
6. **Test generalisation.** Use held-out tasks, new contexts and changed constraints; prevent benchmark memorisation.
7. **Measure forgetting and interference.** New learning must not silently destroy older capabilities or important constraints.
8. **Reproducibility first.** Record versions, seeds, prompts/templates, model/provider identifiers, tool versions, datasets and evaluator versions.
9. **Human approval for consequential changes.** Candidate memories and code changes are proposed, reviewed, tested and promoted; no unrestricted production self-modification.
10. **Privacy and rights.** Respect source permissions, copyright, data minimisation, retention and deletion obligations.

## Core learning cycle

1. **Observe:** capture task, context, constraints, available evidence and environment state.
2. **Plan:** record intended actions and success criteria before acting.
3. **Act:** execute only permitted tool actions; preserve action and tool-result logs.
4. **Evaluate:** compare outcome with explicit criteria; distinguish task failure from evaluator failure.
5. **Reflect:** propose a concise reusable lesson, including conditions where it may not apply.
6. **Validate:** test the lesson on held-out examples and counterexamples.
7. **Consolidate:** promote validated lessons into procedural memory; retain raw episode records according to policy.
8. **Retrieve:** retrieve candidate lessons with source links and applicability conditions for future tasks.
9. **Compare:** measure against a no-memory baseline, current production memory and alternative memory strategies.
10. **Promote or reject:** keep, revise, quarantine or reject the candidate with a recorded reason.

## Proposed data model

The existing SQLite knowledge store remains canonical initially. New tables or equivalent records should be introduced only after schema review and migration tests.

### Episode
- stable episode ID
- task/domain and task version
- timestamp and environment/context summary
- constraints and permission basis
- initial state and success criteria
- model/provider/tool versions (when applicable)
- random seed and reproducibility metadata

### Action record
- episode ID and ordered action number
- action/tool name and validated arguments
- result, status and error category
- state changes and evidence references
- whether action was simulated, read-only or externally consequential

### Outcome
- episode ID
- objective metrics and evaluator version
- success/failure/partial/unknown
- user or reviewer feedback, where available
- failure attribution and confidence

### Memory candidate
- candidate ID and memory class
- proposed reusable statement or procedure
- applicability conditions and known exceptions
- supporting episode IDs and evidence locators
- contradictory examples
- confidence and review status
- creation and supersession links

### Experiment
- experiment ID, hypothesis and preregistered success criteria
- dataset/task split and leakage controls
- baseline and candidate strategy versions
- model/provider/tool configuration
- seeds, resource budget and evaluator version
- results, uncertainty estimates and regression report
- reviewer decision and promotion record

## Benchmark suites

Start with deterministic local tasks so the laboratory can run without paid APIs or network access.

### A. Multi-session memory use
A sequence of tasks reveals facts or constraints over time. Later tasks require using earlier information. Score successful application, not exact recall alone.

### B. Procedural learning
Repeat a workflow with varied inputs. Compare whether validated lessons reduce errors, tool calls or time without skipping required checks.

### C. Preference- and constraint-aware planning
Introduce constraints in early episodes and test later plans for compliance, including conflicts and changed preferences.

### D. Progressive research
Reveal sources incrementally. Test whether the agent updates conclusions, preserves citations and notices contradictions.

### E. Formal reasoning
Use sequences of related logic, data transformation and rule-application tasks. Include adversarial counterexamples.

### F. Continual learning and forgetting
Mix related and unrelated tasks, interruptions, policy changes and delayed retests. Measure retention, interference and recovery.

### G. World-model learning
Give the agent a deterministic simulated world with hidden rules. Test whether it forms and updates a causal model from interventions rather than memorising action sequences.

### H. Research integrity
Test source attribution, confidence calibration, distinction between observation and inference, and resistance to unsupported claims.

## Metrics

Report metrics per task family; do not hide trade-offs in one composite score.

- task success and partial success
- correct application of prior experience
- transfer to held-out tasks
- constraint violations and unsafe action attempts
- factual accuracy and provenance completeness
- calibration and abstention quality
- contradiction detection and update quality
- retention after delay and interference
- regression rate on prior tasks
- tokens, tool calls, wall-clock time and estimated cost
- reproducibility across seeds
- human review acceptance and reversal rate

A candidate memory strategy should not be promoted if it improves average task success by causing serious constraint, provenance or safety regressions.

## Experimental protocol

1. Freeze a versioned baseline.
2. Create train/development/held-out task partitions before tuning.
3. Run baseline and candidate with identical task inputs and budgets.
4. Use multiple seeds for stochastic components; publish per-seed results.
5. Include ablations: no memory, raw episode retrieval, summarised episodic memory, procedural memory and hybrid retrieval.
6. Measure retrieval precision and whether retrieved lessons actually influence correct decisions.
7. Test negative transfer, stale lessons, contradictory evidence and changed user constraints.
8. Record failures and evaluator disagreements.
9. Repeat on a fresh holdout before promotion.
10. Preserve raw results and code/configuration needed to reproduce the experiment.

## Safe self-improvement boundary

Allowed:
- propose new memory schemas, prompts, retrieval policies, tests and code patches;
- run sandboxed experiments on approved local datasets;
- compare candidate changes against frozen baselines;
- open reviewable branches and pull requests;
- roll back to a known-good version.

Not allowed by this architecture:
- silently change production behaviour or model weights;
- bypass authentication, access controls, platform safeguards or source permissions;
- run unbounded jobs or spend money without explicit budgets;
- execute destructive or externally consequential actions without authorization;
- represent simulated results as real-world evidence.

## Unconventional and cross-disciplinary research

Research religion, mythology, ritual, magic, alchemy, occult traditions, folklore, anomalous experiences and paranormal claims without dismissing the topic or assuming its claims are true.

For every claim, record:
- the tradition, period, place and original source where possible;
- whether the account is primary, secondary, oral-history, ethnographic or modern retelling;
- what practitioners claim and how interpretations differ;
- what can be established historically;
- what naturalistic mechanisms have been proposed;
- whether the claim yields a measurable, falsifiable prediction;
- independent replications, null results and methodological criticisms.

Do not convert symbolic, theological or supernatural claims into executable rules or asserted facts without evidence. Treat rituals and contemplative practices as human cultural/psychological phenomena when evidence supports that interpretation; do not claim they confer supernatural abilities on software.

South African research deserves a dedicated workstream: indigenous knowledge systems, San rock art and oral histories, Khoekhoe and Nguni traditions, southern African archaeology, colonial-era ethnography and the history of how outsiders classified local practices as “magic” or “religion.” Prioritise community authority, provenance, context and ethical access; avoid treating living traditions as freely extractable datasets.

## Implementation roadmap

### Stage 0 — Baseline and invariants
- preserve existing deterministic simulation, source provenance, backup/restore and property-based tests;
- add versioned benchmark definitions and frozen baseline outputs;
- document current limitations.

### Stage 1 — Local episode ledger
- implement episode/action/outcome records in SQLite;
- add export/import and integrity checks;
- keep model providers optional.

### Stage 2 — Candidate memory pipeline
- derive memory candidates from episode records;
- require source links, applicability conditions and review status;
- add contradiction and supersession handling.

### Stage 3 — Benchmark runner
- run deterministic multi-session task suites;
- compare no-memory, episodic and procedural memory;
- emit machine-readable results and human-readable reports.

### Stage 4 — Retrieval and consolidation experiments
- compare lexical, semantic and hybrid retrieval;
- test memory decay, recency, relevance and confidence;
- evaluate negative transfer and forgetting.

### Stage 5 — Sandboxed research and code experiments
- create reproducible experiment manifests;
- permit candidate code changes only in isolated branches;
- require tests, review and explicit promotion.

### Stage 6 — Continual world learning
- use LAW Dungeon and the PROJECT-SYSTEM world simulator as controlled environments;
- test causal discovery, rule learning, NPC/world memory and transfer between scenarios;
- keep fictional canon, game rules and real-world evidence separate.

## Initial research register

| Topic | Initial assessment | Next investigation |
|---|---|---|
| Multi-session agent memory | High relevance, direct benchmark support | Reproduce a small MemoryArena-style suite |
| Episodic/procedural memory separation | High relevance | Compare distinct stores and retrieval policies |
| Continual learning and forgetting | High relevance, risk of negative transfer | Add delayed retests and interference tests |
| Self-improving coding agents | Promising but bounded | Reproduce a sandboxed, human-reviewed patch loop |
| Neuroscience and complementary learning systems | Useful inspiration, not a literal blueprint | Map concepts to testable software hypotheses |
| Religion and ritual | Valuable historical/cognitive research | Compare sources, traditions and interpretations |
| Alchemy and historical magic | Valuable intellectual history | Separate historical practice from supernatural claims |
| Paranormal claims | Unsettled and method-sensitive | Review preregistered studies, replications and null findings |
| Southern African knowledge/history | Important regional gap | Build ethical, source-grounded bibliography |

## Acceptance criteria for the first usable laboratory

- benchmark tasks are versioned and deterministic where possible;
- baseline and candidate runs are reproducible;
- each proposed memory lesson has provenance and applicability conditions;
- held-out tasks detect memorisation and leakage;
- reports show success, regressions, constraint violations and cost separately;
- no candidate is automatically promoted into production;
- all data can be backed up and restored;
- tests cover corrupted, missing, contradictory and stale memory.

## Immediate next steps

1. Review the current SQLite schema and migration conventions before designing tables.
2. Implement a small deterministic multi-session benchmark before adding new model integrations.
3. Record baseline results with no memory and with the current retrieval approach.
4. Add episodic and procedural candidate memory as experimental strategies.
5. Add regression, forgetting and provenance checks.
6. Review all changes through branches and pull requests.


## Additional cross-disciplinary source register

### Memory, transfer and long-horizon learning
- **PATH-Bench (2026):** evaluates path-dependent transfer, interference and forgetting in lifelong agents; useful for designing controlled helpful-history and harmful-history sequences. https://arxiv.org/abs/2608.01149
- **DejaVuBench (2026 preprint):** reports instability in long-running task streams and cautions against assuming that retained experience guarantees self-improvement. https://arxiv.org/abs/2612.10884
- **MemoryArena (ICML 2026):** evaluates memory and action in interdependent multi-session tasks. https://proceedings.mlr.press/v306/he26am.html

### History of alchemy and experimental practice
- **William R. Newman, “What Have We Learned from the Recent Historiography of Alchemy?”** reviews evidence that medieval and early-modern alchemists used laboratory experiment, analysis and synthesis; a useful corrective to the caricature that alchemy was only mystical gold-making. https://doi.org/10.1086/660140
- **From Alchemy to “Chymistry” (Cambridge History of Science):** traces the overlap of alchemy, metallurgy, medicine and theories of matter before modern disciplinary boundaries hardened. https://doi.org/10.1017/CHOL9780521572446.022
- **Alchemy, chemistry and metallurgy in Renaissance Europe:** examines fire assay as a practical intersection of metallurgical analysis and chemical knowledge. https://hmsjournal.org/index.php/home/article/view/241
- **History of chemical laboratories:** provides a material history of workshops, apparatus and the emergence of laboratories. https://pmc.ncbi.nlm.nih.gov/articles/PMC8218977/

The engineering value here is historical and methodological: careful observation, repeatable procedures, apparatus design, material transformation and record keeping. It is not evidence that historical transmutation claims were successful.

### Southern African history and knowledge
- **UCT San and Khoi Studies Unit:** a research entry point for San/Khoi studies and collaborative indigenous knowledge archives. https://humanities.uct.ac.za/african-studies/san-and-khoi-studies-unit
- **South African History Online, “Constructing heritage and heritage resources”:** distinguishes oral testimony from oral tradition and explains why community narratives can preserve histories absent from official archives. https://sahistory.org.za/article/constructing-heritage-and-heritage-resources
- **Smith and Ouzman, “Taking Stock: Identifying Khoekhoen Herder Rock Art in Southern Africa”:** illustrates how rock-art attribution depends on multiple lines of archaeological evidence and remains open to debate. https://doi.org/10.1086/422081
- **“Decolonization of Indigenous Knowledge Systems in South Africa”:** discusses the preservation and protection of knowledge held and transmitted by communities. https://doi.org/10.4018/IJKM.310005
- **Western Cape oral-history guidance:** emphasises narrator rights, intellectual property and the ethics of oral-history collection. https://www.westerncape.gov.za/health-wellness/files/wcg-blob-files?file=2023-08%2Foral_history_doc_0.pdf&type=file

Treat these as starting points, not permission to ingest restricted cultural knowledge. Seek community protocols and rights-holder consent for sensitive or sacred material.

### Magic, religion and ritual
- **“Magic, Religion, and Science: Secularization Trends and Continued Coexistence” (2022):** studies cultural-evolutionary explanations of magical beliefs and distinguishes analytical categories without assuming that supernatural mechanisms are real. https://doi.org/10.1111/jssr.12813
- **“The Archaeology of Religious Ritual” (Annual Review of Anthropology):** treats ritual as material and social practice that can be studied archaeologically, beyond doctrinal explanations alone. https://doi.org/10.1146/annurev.anthro.36.081406.094425
- **“Witchcraft, Sorcery, and Magic: Intellectual History of a Concept”:** reviews changing anthropological theories and warns against treating “magic” as a universal, timeless category. https://onlinelibrary.wiley.com/doi/abs/10.1002/9781118924396.wbiea1915

### Paranormal research protocol
This register is intentionally not yet a verdict on paranormal phenomena. For each proposed effect, the research team should seek:
- preregistered protocols and clearly defined primary outcomes;
- adequate statistical power and correction for multiple comparisons;
- independent, adversarial replication;
- transparent data, analysis code and exclusion criteria;
- plausible sensory leakage, experimenter effects and publication-bias checks;
- well-matched null results and critical reviews.

A positive meta-analysis is a reason to inspect the methods and replication record, not by itself proof of a supernatural mechanism. A failed replication is evidence against the tested effect under those conditions, not proof that every possible claim is impossible.


### Paranormal research: an initial contested evidence map

The Ganzfeld telepathy literature is a useful first case study because it contains both supportive meta-analyses and replication challenges.

- **Supportive synthesis:** A registered-report meta-analysis of more than four decades of Ganzfeld studies reports a small, statistically robust average effect and argues that publication bias does not fully explain it. Its authors recommend preregistration and registered-report methods for future work. This is evidence claimed by the authors, not proof of telepathy or a known mechanism. https://f1000research.com/articles/10-234/v4
- **Critical replication:** Milton and Wiseman's meta-analysis of 30 later Ganzfeld studies conducted under stricter methodological guidelines did not reproduce the claimed above-chance result. https://doi.org/10.1037/0033-2909.125.4.387
- **Transparent Psi Project:** A large collaborative, preregistered replication of a prominent precognition paradigm reported that the original result was likely an artefact and urged the field to use the highest standards for controversial claims. https://pmc.ncbi.nlm.nih.gov/articles/PMC9890107/
- **Continuing methodological dispute:** Researchers continue to debate whether proposed publication-bias and questionable-research-practice explanations adequately account for the reported Ganzfeld effects. The existence of this debate is a reason to inspect study-level data and analysis decisions, not to treat either camp's conclusion as settled by authority alone. https://doi.org/10.31156/jaex.27502

**Current evidence classification:** contested and not established as a reliable, deployable capability. No current result demonstrates that an AI system can acquire telepathy, precognition, psychokinesis or another paranormal ability. These sources justify careful study of experimental methods and claims, not implementation of supernatural functions.

**Required next step:** build a study-level evidence table with sample sizes, preregistration status, protocol, primary outcome, effect size, uncertainty interval, exclusions, independent laboratory, replication result and declared conflicts of interest. Compare prospective and retrospective meta-analyses separately.
