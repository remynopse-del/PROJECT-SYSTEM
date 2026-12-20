# Python Code Quality Gates and Rollout

## Purpose

Define a safe path from the current Python 3.11–3.13 pytest matrix toward a stronger engineering workflow without adding unnecessary mandatory runtime dependencies.

## Gate 0 — Existing baseline

Current CI runs:
- Python 3.11, 3.12 and 3.13.
- `compileall` on `src` and `tools`.
- `pytest -q`.

This remains the baseline until a pilot proves that additional checks are reliable.

## Gate 1 — Lint and formatting pilot

Candidate: Ruff.

Run locally and in a non-blocking CI job first. Categorise findings:
- correctness / likely bug;
- unsafe or suspicious pattern;
- maintainability;
- style only.

Do not mass-rewrite the repository. Fix high-confidence issues in small reviewed changes. Decide whether to enforce Ruff after the baseline has been measured.

## Gate 2 — Static typing pilot

Compare Pyright and mypy on:
- claim and evidence data models;
- SQLite store interfaces;
- source adapters;
- workflow state and callbacks;
- simulation state transitions.

Record errors, false positives, runtime, configuration and external stub quality. Select one primary checker; do not run both permanently unless they catch materially different defects at acceptable cost. Add annotations incrementally, prioritising public interfaces and data boundaries.

## Gate 3 — Stronger tests

Use Hypothesis for properties such as:
- serialise → load → serialise stability;
- event replay equals the final saved state;
- invalid transitions do not mutate state;
- source/claim IDs remain unique;
- every exported evidence edge resolves to a source and locator;
- backup/restore preserves canonical records;
- parser output never fabricates locators;
- filtering and ranking obey declared invariants.

For stateful systems, compare the implementation against a small reference model.

## Gate 4 — Coverage and mutation testing

- Measure line and branch coverage on critical packages.
- Do not equate high coverage with correctness.
- Run mutation tests on selected pure modules and deterministic state transitions.
- Investigate surviving mutations to improve assertions or document intentional behaviour.
- Avoid global mutation testing until runtime and signal quality are understood.

## Gate 5 — Security and supply chain

- Add dependency audit checks for declared dependencies and extras.
- Review GitHub Actions permissions and pin third-party actions to immutable commit SHAs where practical.
- Use least-privilege workflow permissions.
- Keep secrets out of logs and fixtures.
- Validate file size, archive expansion, paths and parser resource consumption.
- Treat book/email/document content as untrusted data, never executable instructions.
- Review licenses before copying or adapting upstream code.

## Gate 6 — Release and recovery

- Build a wheel and source distribution in CI.
- Install the built artifact into a clean environment and run a smoke test.
- Verify CLI entry points.
- Test database backup and restore on a disposable copy.
- Verify deterministic simulation replay from a clean checkout.
- Produce a release note and record supported Python versions.

## Merge checklist

A change should not be considered complete until:
- acceptance criteria are explicit;
- tests cover normal, boundary and failure behaviour;
- static checks are run when applicable;
- source provenance and licence are recorded for borrowed material;
- no credentials or private/copyrighted source text are committed;
- documentation and migration notes are updated;
- CI results are checked on the exact PR head SHA;
- reviewer decisions and known limitations are recorded.

## Rollout rule

Start with visibility, then enforcement. A tool becomes a required gate only after:
1. configuration is stable;
2. false positives are understood;
3. contributors can reproduce it locally;
4. CI runtime is acceptable;
5. it detects a meaningful class of defect;
6. maintenance ownership is clear.

No new mandatory application runtime dependency is justified by a development-quality tool.
