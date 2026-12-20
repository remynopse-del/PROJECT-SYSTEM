# Python Codebase Baseline

**Snapshot:** 2026-12-20  
**Branch assessed:** `main` after the Python engineering roadmap merge  
**Purpose:** Record the observable starting point before introducing linting or static-type enforcement.

## Repository inventory

- Python requirement: `>=3.11`.
- Runtime dependencies: none declared.
- Optional extras: `dev` installs pytest; `semantic` installs sentence-transformers; `langgraph` installs LangGraph.
- Source package: 27 top-level entries under `src/project_system` (26 Python modules plus the `web_static` directory).
- Test suite: 30 test modules under `tests/`.
- CI workflows: two overlapping Python test workflows.

## Existing CI

### `python-quality.yml`
- Runs on pull requests to main, pushes to main/research branches, and manual dispatch.
- Tests Python 3.11, 3.12 and 3.13.
- Installs `.[dev]`, compiles `src` and `tools`, then runs pytest.

### `tests.yml`
- Runs on pushes to main/feature branches and pull requests to main.
- Tests Python 3.11 only.
- Installs `.[dev,langgraph]`, then runs pytest.

The workflows overlap in test execution but differ in triggers and optional dependency coverage. Preserve the distinction until a deliberate consolidation is tested; the LangGraph-specific extra currently receives coverage only in the single-version workflow.

## Current quality-tool baseline

The project currently has no committed Ruff configuration, mypy/Pyright configuration, coverage threshold, mutation-testing job, or dependency-audit job visible in the inspected project configuration/workflows. This is an inventory observation, not a claim that contributors never run these tools locally.

No lint, type-check, coverage, mutation, or security-audit result is asserted by this document. Those measurements must be produced by reproducible jobs before choosing enforcement thresholds.

## Initial adoption sequence

1. Keep existing tests and the Python 3.11–3.13 matrix as the compatibility baseline.
2. Run Ruff in report-only mode on the repository; review findings and establish a clean/accepted baseline.
3. Compare Pyright and mypy on representative modules before selecting one type checker.
4. Add Hypothesis tests around invariants in storage, provenance, event replay, simulation determinism, and backup/restore.
5. Measure line and branch coverage; set thresholds only after the baseline is understood.
6. Use mutation testing selectively on high-risk invariants rather than imposing a repository-wide score immediately.
7. Add dependency and supply-chain checks with documented handling for advisories and false positives.

## Scope and limitations

This is a repository-structure and workflow inspection based on the default branch at the snapshot date. It does not represent a local execution of the complete test suite, a code-by-code audit of every module, or a benchmark. CI results remain the authoritative evidence for tests run by GitHub Actions.
