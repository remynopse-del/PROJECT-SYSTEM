# Science-Gym benchmark adoption assessment

**Status:** Research assessment and integration specification; no dependency has been added to the core project.  
**Reviewed:** 2026-12-21

## Why this is the first scientific-discovery benchmark

Science-Gym is an open Python testbed for agents that collect experimental data, design experiments, and infer equations governing simulated physical and epidemiological systems. Its published description covers seven environments: lever law, projectile motion, inclined plane, Lagrangian points, brachistochrone, SIRV epidemiology, and droplet friction. The paper describes Gym-compatible bindings and equation discovery as the benchmark target.

Primary references:
- Paper: Cerrato et al., “Science-Gym: a simple testbed for AI-driven scientific discovery,” *Machine Learning* (published online 7 January 2026), https://doi.org/10.1007/s10994-025-06914-x
- Repository: https://github.com/Pibborn/Science-gym
- Documentation: https://pibborn.github.io/Science-gym

## What it can and cannot demonstrate

It can test whether an agent can:
- choose observations and experiments within a defined action space;
- collect data efficiently;
- distinguish candidate models and infer equations;
- reproduce discoveries across seeds and noise conditions;
- explain uncertainty and avoid overclaiming from limited observations.

It cannot, by itself, establish:
- general scientific intelligence;
- the ability to autonomously invent experimental actions or operate physical equipment;
- a new law of nature;
- the existence of mana, magic, paranormal effects, or unknown forces;
- safe or reliable physical-world experimentation.

The paper itself identifies limitations: the experiment/action space is prescribed, new actions are not discovered, embodied actuator control is not included, and equation outputs do not suit every complex system. Treat those as benchmark boundaries, not minor details.

## Integration decision

Use Science-Gym as an **optional, isolated evaluation adapter**, not as a runtime dependency of the evidence store or production system.

1. Verify the upstream GPL-3.0 license and dependency licenses before redistribution or vendoring. Prefer an optional install extra or a separate benchmark environment.
2. Pin a reviewed release/commit and record Python/platform/dependency versions.
3. Start with a single deterministic environment (lever or projectile motion) and inspect its observation/action contracts before writing an adapter.
4. Establish baselines: random valid actions, a simple hand-coded strategy where appropriate, and a fixed reference equation-discovery method.
5. Add a bounded agent only after the baseline harness works.
6. Record every experiment: benchmark version, environment, seed, initial conditions, action sequence, observations, data, model candidates, equation, score, runtime, and failure reason.
7. Evaluate on held-out seeds/noise conditions. Keep tuning data separate from test data.
8. Require repeated runs and report variance, not just the best score.
9. Add explicit abstention and uncertainty reporting when multiple equations fit the observations.
10. Keep all benchmark outcomes labelled **simulation**.

## Proposed acceptance criteria

A first adapter is accepted only if:
- it installs in an isolated environment without changing core dependencies;
- one selected environment can be reset, stepped, and closed reproducibly;
- a baseline run produces a complete experiment record;
- seeds and configuration reproduce the same run where the environment is deterministic;
- the scorer compares discovered equations on held-out points, not only training observations;
- tests cover invalid actions, timeouts, missing optional dependency, and malformed results;
- benchmark reports never enter the real-world evidence ledger as empirical physical evidence.

## Scofox-specific evaluation

Do not start by asking a language model to “discover physics” from a prompt. Start with a transparent experimental loop:
1. State the unknown equation family or explicitly state that it is unknown.
2. Select a small set of candidate experiments with predicted information gain.
3. Query the simulator under a strict action and observation budget.
4. Fit candidate equations using a pinned symbolic-regression implementation.
5. Evaluate predictions on unseen conditions.
6. Compare with baselines and record failed hypotheses.
7. Generate a human-readable report with data and reproducibility metadata.

A model may propose experiment choices, but the deterministic harness controls limits, validates actions, calculates metrics, and records the result.

## First pilot scope

- Environment: one simple mechanical system.
- Budget: small fixed number of simulator interactions per episode.
- Baselines: random valid sampling and fixed reference model.
- Agent: bounded proposal policy, no external tool access.
- Output: machine-readable experiment log, equation candidates, held-out error, uncertainty and reproducibility report.
- Gate: no physical experiments and no automatic promotion of results to verified scientific claims.

## Research conclusion

Science-Gym is a useful first proving ground because it evaluates the experimental process rather than only answering questions. Its constrained simulations are precisely why it should be treated as a benchmark and not as evidence that Scofox can already conduct open-ended science in the physical world.
