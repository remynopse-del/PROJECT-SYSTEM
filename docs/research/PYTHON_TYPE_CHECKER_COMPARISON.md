# Python Type-Checker Comparison

**Status:** report-only evaluation; no checker is selected or enforced.

## Why compare

PROJECT-SYSTEM supports Python 3.11 and later, has no declared runtime dependencies, and currently has no committed type-checker configuration. The comparison must measure both tools against the same source tree before choosing a long-term checker.

## Evaluation workflow

The `Python type-checker comparison` GitHub Actions workflow runs mypy and Pyright independently against `src/project_system` on Python 3.12. Each command is report-only and cannot block a pull request. Tool versions are printed in the job log so results can be reproduced and compared.

The initial mypy invocation uses `--ignore-missing-imports` to reduce noise from optional integrations that are not installed in the minimal environment. This is an evaluation setting, not a proposed permanent policy. Pyright uses its default configuration because the repository has not yet selected a strictness profile.

## Decision criteria

Review representative modules in these areas:
- SQLite persistence, schema migration and provenance.
- Deterministic simulation and event replay.
- Provider/LLM adapter boundaries and optional integrations.
- CLI and web entry points.
- Public dataclasses, protocols and serialization boundaries.

Compare:
1. Diagnostic count and severity on the same commit.
2. Correctness of findings, especially false positives around dynamic data and optional imports.
3. Ability to express useful contracts without extensive casts or suppressions.
4. Configuration complexity and contributor experience.
5. CI runtime and maintenance burden.

Do not select a checker based only on the smaller diagnostic count. Prefer the tool that finds real defects while allowing clear, maintainable annotations.

## Adoption plan

1. Run the comparison and review representative diagnostics.
2. Add or improve annotations at high-value boundaries.
3. Select one checker and commit an explicit configuration.
4. Start with a non-blocking baseline; fix new diagnostics incrementally.
5. Enable enforcement only after the baseline and exception policy are documented.

## Ruff pilot findings

The first Ruff report-only run completed successfully as a workflow, while Ruff itself found issues. Findings span import ordering, unused imports, modern typing/import conventions, exception types, broad exception handling, mutable class defaults, and a non-executable shebang. The run also flagged many test import-order issues.

These are diagnostic categories, not proof of runtime defects. Address semantic or safety-relevant findings individually; avoid a blind repository-wide autofix. In particular, review exception-type changes, broad exception handling, mutable class attributes and executable file mode deliberately. Formatting and import-only changes can be batched after the behavioural fixes are tested.

## Current policy

- Ruff remains report-only.
- mypy and Pyright remain report-only.
- No checker is a required runtime dependency.
- No global strictness or coverage threshold is introduced by this evaluation.
