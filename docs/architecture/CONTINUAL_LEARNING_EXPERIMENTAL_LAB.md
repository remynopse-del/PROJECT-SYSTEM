# Continual Learning and Experimental Lab

**Status:** Proposed architecture and implementation roadmap  
**Purpose:** Test whether PROJECT-SYSTEM improves its future decisions through accumulated experience.  
**Non-goal:** Automatically modifying foundation-model weights or deploying unreviewed self-modifying code.

## 1. Core hypothesis

A system learns from experience only when later behaviour improves in a measurable way. Memory retrieval, larger context windows and longer summaries are not sufficient evidence of learning.

The lab must answer four questions:
1. Did the system retain useful information?
2. Did it adapt when the environment or rules changed?
3. Did it transfer a learned strategy to a new task?
4. Did it avoid reusing obsolete or false memories?

## 2. Architecture

### Data plane

- **Episode store:** Timestamped tasks, observations, actions, outcomes and user-approved feedback.
- **Semantic store:** Claims, concepts, relations, provenance, confidence and contradiction links.
- **Procedural store:** Tested strategies, workflows, preconditions, expected outcomes and failure conditions.
- **World-state store:** Versioned entities, rules, events, locations, resources and causal relationships.
- **Experiment store:** Hypotheses, baselines, datasets, seeds, runs, metrics and result artefacts.

SQLite remains the canonical source of truth initially. Search indexes, vector databases and temporal graph projections remain replaceable derived stores.

### Learning plane

**Inner loop — experience consolidation**
1. Capture an episode.
2. Identify what was new.
3. Extract candidate facts and procedures.
4. Attach source and task provenance.
5. Compare with existing memories.
6. Mark support, contradiction, obsolescence or uncertainty.
7. Store a candidate memory with a review state.

**Outer loop — memory-policy improvement**
1. Evaluate which memories were useful or harmful.
2. Identify retrieval failures, overfitting and stale knowledge.
3. Propose a change to memory selection, consolidation or retrieval policy.
4. Test the proposed policy against a fixed benchmark suite.
5. Adopt only after measurable improvement and review.

The outer loop changes versioned software policies and configuration. It does not silently rewrite the underlying model.

## 3. Memory lifecycle

Every memory should have:
- Stable ID.
- Type: episodic, semantic, procedural, world-state or preference.
- Creation time and last validation time.
- Source/task provenance.
- Confidence and evidence class.
- Scope and applicability conditions.
- Validity status: current, disputed, obsolete, superseded or unknown.
- Links to supporting and contradicting evidence.
- Retention and privacy policy.
- Version history.

Never overwrite a disputed memory without retaining its history. A correction should supersede the earlier claim and explain why.

## 4. Benchmark suite

Start with small, deterministic, reproducible tests in the repository. Add external benchmarks only after checking their licensing and data-use requirements.

| Benchmark family | Test | Main metric |
|---|---|---|
| Recall | Retrieve an earlier fact or event | Accuracy with provenance |
| Temporal update | Replace a previously valid fact | Stale-memory error rate |
| Contradiction | Store conflicting claims | Conflict detection and calibration |
| Retention under interference | Introduce distracting episodes | Retention and false recall |
| Adaptation | Change a rule mid-task | Recovery time and post-change accuracy |
| Transfer | Apply a learned strategy to a new domain | Transfer gain over baseline |
| Planning | Execute multi-step goals | Completion, cost and constraint violations |
| World simulation | Replay causal event sequences | Deterministic replay and invariant preservation |
| Self-correction | Present a known error and later evidence | Correction latency and recurrence |
| Tool use | Use authorised tools under failure | Task success and recovery rate |

### Required baselines

Compare each proposed memory or learning design against:
- No persistent memory.
- Simple retrieval-augmented memory.
- Naive in-context examples.
- Current PROJECT-SYSTEM memory architecture.
- Candidate architecture under test.

The benchmark must use the same tasks, model, tools, token budget and compute budget where practical. Otherwise, record the difference.

## 5. Metrics

- **Retention:** proportion of still-valid information preserved.
- **Stale-memory error:** proportion of answers/actions relying on superseded information.
- **Provenance accuracy:** whether a claim is attributed to the correct source.
- **Calibration:** whether confidence matches observed correctness.
- **Adaptation gain:** performance improvement after new experience.
- **Transfer gain:** performance on structurally related unseen tasks.
- **Correction latency:** time or number of steps required to correct an error.
- **Regression rate:** previously passing tasks that fail after an upgrade.
- **Resource efficiency:** quality per unit of time, tokens, memory and compute.
- **Safety violations:** unauthorised actions, privacy leaks or invalid state changes.

Do not optimise one metric at the expense of the others. A memory system that improves recall but increases stale-memory errors may be worse overall.

## 6. Research anchors and caution

- [Continual Learning Bench (2026)](https://arxiv.org/abs/2606.05661) evaluates learning from sequential experience across several domains. Its initial results show that dedicated memory systems can still fail to improve genuine continual learning and may underperform simpler in-context approaches.
- [Evo-Memory (2025)](https://arxiv.org/abs/2511.20857) provides sequential task streams for testing experience reuse and memory evolution.
- [Memory-Centric Continual Learning (2026)](https://arxiv.org/abs/2610.29357) proposes separate substrate, asset and policy dimensions and a two-loop lifecycle.
- [Memora (2026)](https://arxiv.org/abs/2604.20006) evaluates remembering, reasoning and recommending while penalising reliance on obsolete memories.

These works are research inputs, not proof that any one architecture is best.

## 7. Experiment record

Each experiment must record:
- Hypothesis and expected direction.
- Baseline and candidate version.
- Dataset version and permitted use.
- Model/provider version where known.
- Tool configuration.
- Random seed and execution environment.
- Metrics and raw results.
- Known confounds and limitations.
- Independent reproduction status.
- Decision: reject, revise, hold or adopt.

## 8. Safe adoption

- Experiments run in a sandbox or isolated branch.
- Core databases are backed up before migrations.
- No external actions are taken without permission.
- A candidate policy cannot expand its own permissions.
- All code changes are reviewed and tested.
- Rollback must be documented before adoption.
- A failed or inconclusive experiment remains in the research ledger.

## 9. Implementation milestones

1. Add experiment and memory-evaluation schemas to the existing SQLite store.
2. Build deterministic synthetic task streams.
3. Add baseline runners for no-memory, simple retrieval and current memory.
4. Add stale-memory and contradiction tests.
5. Add transfer and adaptation tasks.
6. Build an experiment report with repeatable results.
7. Trial alternative memory policies.
8. Integrate only policies that show robust gains.

## 10. Exit criteria

The lab is useful when it can repeatedly demonstrate:
- Better future task performance than the baseline.
- Lower stale-memory error.
- Better transfer to unseen but related tasks.
- Reproducible results.
- No unacceptable regression in safety, provenance or reliability.

Until then, describe the system as having persistent memory and tested prototypes—not autonomous continual learning.
