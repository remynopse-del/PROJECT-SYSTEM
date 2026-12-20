# Python Toolchain and Upstream Repository Research

**Status:** Initial research shortlist. No new forks or dependencies are claimed as created or installed by this document.

## Current PROJECT-SYSTEM baseline

- Python requirement: >=3.11.
- Runtime dependencies: none mandatory.
- Development extra: pytest >=8.
- Optional extras currently include semantic retrieval and LangGraph.
- CI: Python 3.11, 3.12 and 3.13 compileall plus pytest.
- No explicit Ruff, formatter, type checker, coverage threshold, mutation testing or pre-commit configuration was found in the inspected project metadata and workflows.

This is an inventory of the inspected files, not a full audit of every source module.

## Candidate tooling

| Area | Candidate | Role | Pilot decision |
|---|---|---|---|
| Environments and packaging | uv | Reproducible project/environment and dependency management | Compare against current pip/setuptools workflow |
| Lint and format | Ruff | Fast linting and formatting | First low-risk pilot |
| Static typing | Pyright or mypy | Catch interface and type errors before runtime | Compare on representative modules; select one primary checker |
| Tests | pytest | Existing test framework | Retain |
| Property-based tests | Hypothesis | Generate edge cases and shrink failures | Add to optional dev/test extra after pilot |
| Coverage | coverage.py | Measure exercised code paths | Report first; avoid arbitrary global threshold |
| Hooks | pre-commit | Standardise local checks | Pilot after commands stabilise |
| Matrix sessions | Nox or tox | Reproduce CI environments locally | Compare; avoid adding both without need |
| Mutation tests | mutmut or cosmic-ray | Measure whether tests detect seeded defects | Pilot only on critical pure modules |
| Security | pip-audit / OSV tooling | Dependency vulnerability checks | Add as scheduled/advisory first, then gate by policy |
| Documentation | Sphinx or MkDocs | API and architecture documentation | Only if current Markdown becomes insufficient |

## Upstream repositories to study

### Core tools
- Python: https://github.com/python/cpython
- pytest: https://github.com/pytest-dev/pytest
- Hypothesis: https://github.com/HypothesisWorks/hypothesis
- Ruff: https://github.com/astral-sh/ruff
- uv: https://github.com/astral-sh/uv
- mypy: https://github.com/python/mypy
- Pyright: https://github.com/microsoft/pyright
- coverage.py: https://github.com/nedbat/coveragepy
- pre-commit: https://github.com/pre-commit/pre-commit
- Nox: https://github.com/wntrblm/nox
- tox: https://github.com/tox-dev/tox
- mutmut: https://github.com/boxed/mutmut
- Cosmic Ray: https://github.com/sixty-north/cosmic-ray
- pip-audit: https://github.com/pypa/pip-audit

### Learning and reference repositories
- The Algorithms / Python: https://github.com/TheAlgorithms/Python
- Exercism Python track: https://github.com/exercism/python
- Property-based testing tutorial: https://github.com/rsokl/testing-tutorial
- Architecture Patterns with Python: https://github.com/cosmicpython/book

### Upstream contribution practice
pytest's contributor guide explicitly recommends forking, syncing upstream tags, pre-commit checks, running tests through tox and keeping changes focused. Use this as a model for any future upstream contribution: https://docs.pytest.org/en/stable/contributing.html

## Existing user-owned forks relevant to PROJECT-SYSTEM

The user already has forks of these larger architecture/data projects:

- Graphiti: https://github.com/remynopse-del/graphiti
- LlamaIndex: https://github.com/remynopse-del/llama_index
- Qdrant: https://github.com/remynopse-del/qdrant
- LangGraph: https://github.com/remynopse-del/langgraph
- Cognee: https://github.com/remynopse-del/cognee
- Docling: https://github.com/remynopse-del/docling
- Ragas: https://github.com/remynopse-del/ragas

These are useful for architecture and integration research, but they are not substitutes for dedicated Python language/tooling repositories. Keep experimental changes on feature branches and use pull requests; do not modify upstream default branches.

## Fork and branch workflow

Preferred workflow for future external repository study:

1. Identify the authoritative upstream repository and license.
2. Read README, contribution guide, security policy, release notes and supported Python versions.
3. Record upstream default branch and exact commit SHA studied.
4. Use a fork for long-running comparative experiments when repository ownership and fork creation are available.
5. Keep each experiment on a named branch; never mix unrelated experiments.
6. Rebase or merge upstream changes deliberately; do not silently overwrite local work.
7. Run the upstream test suite before interpreting a local modification.
8. Submit upstream pull requests only for generally useful changes, with tests and contributor-policy compliance.
9. Keep project-specific adapters in PROJECT-SYSTEM rather than carrying unnecessary upstream patches.
10. Record license, provenance, test commands, outcomes and rejected alternatives.

**Connector limitation:** The currently available GitHub actions expose branch and pull-request operations but no fork-creation action. Therefore this plan uses existing forks and branches in PROJECT-SYSTEM for now; it does not claim to have created new forks. A new fork can be created by the repository owner through GitHub's Fork interface if/when needed.

## Evaluation method

For each candidate, record:
- exact version/tag/commit;
- supported Python versions and platform support;
- install footprint and transitive dependencies;
- configuration complexity;
- local and CI execution time;
- false-positive/false-negative examples;
- maintenance/release activity;
- security policy and license;
- effect on offline use and reproducibility;
- measured benefit on PROJECT-SYSTEM code;
- adopt / defer / reject decision with rationale.

## Initial recommendation

1. Pilot Ruff in report-only mode against the full repository.
2. Pilot Pyright and mypy against a representative sample; choose one checker after reviewing noise and configuration.
3. Add Hypothesis tests for SQLite invariants, deterministic simulation, event replay and parser boundaries.
4. Measure coverage for risk visibility, not as a vanity target.
5. Introduce pre-commit after CI commands are stable.
6. Run mutation testing on a small critical module before scaling it.
7. Keep uv as a candidate until lockfile and contributor workflow are compared with current pip/setuptools.
