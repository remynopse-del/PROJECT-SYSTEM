# Development roadmap

## Foundation — completed

- [x] Public repository and Python package skeleton.
- [x] Evidence classifications and claim validation.
- [x] SQLite knowledge store.
- [x] Source metadata registry and provenance links.
- [x] Review prompts for unsupported certainty and contradictions.
- [x] CI workflow for automated tests.
- [x] Simulation boundary specification.

## Research engine — next

- [ ] Permitted metadata adapters (Crossref, OpenAlex, arXiv, PubMed where terms permit).
- [ ] Canonical URL and duplicate-source handling.
- [ ] Retrieval records with hashes, timestamps, parser versions, and licence/access notes.
- [ ] Human-approved extraction of atomic claims and passage references.

## Knowledge and retrieval

- [ ] SQLite full-text search baseline and retrieval evaluation set.
- [ ] Source independence and citation-chain tracking.
- [ ] Contradiction candidate discovery with reviewer approval.
- [ ] Export/import and database backup/restore.

## Intelligence layer

- [ ] Model-provider abstraction and configuration.
- [ ] Specialist research agents with a coordinator and independent reviewer.
- [ ] Citation-grounded answer generation.
- [ ] Prompt-injection and untrusted-source handling tests.
- [ ] Cost, latency, quality, and safety evaluation.

## System simulation

- [ ] Typed world and entity model.
- [ ] Deterministic turn engine and seeded randomness.
- [ ] Event log, replay, save/load, and versioned rules.
- [ ] Skills, quests, attributes, and progression.

## Deployment

- [ ] API and browser interface.
- [ ] Mobile-first interface.
- [ ] Authentication, role-based permissions, audit logs, backups, and monitoring.
- [ ] Controlled deployment and rollback procedure.

A roadmap checkbox is only marked complete when code, tests, and documentation exist and have been checked.
