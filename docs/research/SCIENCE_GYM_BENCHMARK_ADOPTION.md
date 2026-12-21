# Science-Gym benchmark adoption assessment

**Status:** User-owned fork located; integration assessment and specification. No dependency has been added to the PROJECT-SYSTEM core.  
**Reviewed:** 2026-12-21

## User's fork and upstream provenance

- User fork: https://github.com/remynopse-del/Science-gym
- Upstream parent: https://github.com/Pibborn/Science-gym
- Default branch: `main`
- Fork comparison at review time: identical to upstream (`Pibborn/Science-gym`), with zero fork-only commits; therefore the fork currently serves as the user's own tracked copy rather than a modified implementation.
- Fork metadata identifies the upstream repository as both `parent` and `source`.
- The fork's `pyproject.toml` declares package version `0.3.0`, Python `>=3.9`, and `GPL-3.0-only`; `sciencegym/__init__.py` currently reports `0.1.0`. Resolve this version mismatch before pinning a release.
- The package declares a large dependency set, including Gym/Gymnasium, NumPy, pandas, Weights & Biases, TensorBoard, Stable-Baselines3, PyTorch, Pygame, Box2D, OpenCV, SymPy and PySR. Most are not appropriate for PROJECT-SYSTEM's core install or a mobile-first lightweight setup.
- The repository includes physics/epidemiology problem and simulation modules, an equation representation, and Gym-style environment interfaces. Its quickstart uses a training-and-symbolic-regression pipeline.

The user's fork is available and can be used as the benchmark source. It is **not yet integrated into PROJECT-SYSTEM**, and no benchmark execution has been verified.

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

Use the existing user fork as an **optional, isolated evaluation adapter**, not as a runtime dependency of the evidence store or production system. Prefer a pinned Git commit in a separate benchmark environment or a git submodule with a clear upstream remote; do not copy the entire repository into the core package.

1. Preserve the fork/upstream relationship and verify the GPL-3.0-only obligations plus all dependency licenses before redistribution or combining code. A separate process/environment boundary is preferred; do not assume a plugin or subdirectory automatically avoids copyleft obligations.
2. Pin a reviewed fork commit and record both upstream base commit and any fork-specific changes. Resolve the `pyproject.toml` 0.3.0 versus `sciencegym.__version__` 0.1.0 mismatch before publishing a versioned integration.
3. Start with a single deterministic environment (e.g. inclined plane or projectile/basketball motion) and inspect its observation/action/reset contracts before writing an adapter. Confirm whether the chosen environment is deterministic and can run headless.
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

## Integration architecture

- Keep the PROJECT-SYSTEM core dependency-free with respect to Science-Gym.
- Run Science-Gym in a dedicated optional environment/container/process, communicating through a narrow JSON experiment protocol.
- PROJECT-SYSTEM controls experiment budgets, seeds, timeouts, allowed environments, and artifact paths.
- The benchmark process returns observations, actions, equations, metrics, and provenance; it receives no secrets, network credentials, or unrestricted filesystem access.
- Store results in the evidence ledger as `simulation`/`benchmark` records, never as empirical physical evidence.
- Begin with CPU-only, headless tests. The upstream quickstart's RL/PyTorch/PySR pipeline may be resource-intensive and is not the first integration target.

## First pilot scope

- Environment: one simple mechanical system.
- Budget: small fixed number of simulator interactions per episode.
- Baselines: random valid sampling and fixed reference model.
- Agent: bounded proposal policy, no external tool access.
- Output: machine-readable experiment log, equation candidates, held-out error, uncertainty and reproducibility report.
- Gate: no physical experiments and no automatic promotion of results to verified scientific claims.

## Research conclusion

Science-Gym is a useful first proving ground because it evaluates the experimental process rather than only answering questions. Its constrained simulations are precisely why it should be treated as a benchmark and not as evidence that Scofox can already conduct open-ended science in the physical world.
