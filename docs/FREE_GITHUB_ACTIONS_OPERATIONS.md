# Free-first GitHub Actions operations

This project uses GitHub Actions as its default automation runner. Do not add a paid automation dependency for routine CI, browser tests, or scheduled metadata collection.

## Existing automation

- `.github/workflows/tests.yml`: Python tests; supports push, pull requests, and manual dispatch.
- `.github/workflows/python-quality.yml`: Python 3.11, 3.12, and 3.13 quality matrix; supports manual dispatch.
- `.github/workflows/python-quality-pilot.yml` and `.github/workflows/python-type-checker-comparison.yml`: focused quality checks.
- `.github/workflows/cloudflare-worker.yml`: Cloudflare Worker type check when Worker files change.
- `.github/workflows/scofox-research.yml`: bounded metadata-only research queue worker, scheduled at 08:05 UTC and manually dispatchable.

## Operating rules

1. Use GitHub-hosted standard runners and public-repository free capacity where available. Check current account quotas before increasing schedules or matrix size.
2. Never add a paid runner, hosted GPU, paid API, or subscription without explicit approval.
3. Keep credentials in GitHub Actions secrets and Cloudflare encrypted secrets. Never print, upload, or commit secret values.
4. Keep CI permissions least-privilege; use read-only repository permissions unless a workflow demonstrably needs more.
5. Keep research bounded, metadata-only unless a separate rights-aware full-text workflow is approved, and preserve run reports as short-lived artifacts.
6. Do not deploy production, apply production D1 migrations, or alter production secrets from CI without a separately reviewed release workflow and explicit release authorization.
7. Treat successful tests as evidence about tested code only. They do not prove production deployment or end-to-end Android operation.

## How to run

- Tests: open the repository Actions tab and run **Python tests** using `workflow_dispatch`.
- Quality matrix: run **Python quality matrix** manually when validating a release candidate.
- Research: run **Scofox scheduled research** manually only when the configured control URL and API token secrets are present.
- For normal development, push to a `feature/**` branch and let the existing push/PR triggers run.

## Current engineering gate

The reviewed runtime PR must receive a fresh full Python test run on its latest head. The mobile chat and reviewed-knowledge Worker integration must receive their own current Worker checks and later D1/Android integration tests. No PR is considered production-ready solely because a workflow file exists.
