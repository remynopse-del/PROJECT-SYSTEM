# Architecture

## Design approach

Build a dependable knowledge and research foundation first. Do not begin with a self-modifying autonomous agent. Every layer should have explicit inputs, outputs, provenance, tests, and permission boundaries.

## Logical layers

1. **Source registry** — records bibliographic and web metadata, retrieval date, licence/access notes, and source reliability rationale.
2. **Evidence model** — stores atomic claims separately from sources and records classification, uncertainty, scope, and review status.
3. **Knowledge store** — starts with SQLite. Move to PostgreSQL only when concurrent use, scale, or operational requirements justify it.
4. **Retrieval** — lexical/full-text search first; add vector retrieval only after measurable evaluation demonstrates value.
5. **Research workflows** — specialist agents gather material; a separate reviewer checks provenance, contradictions, and unsupported conclusions.
6. **Evaluation** — tests retrieval, factual grounding, citations, safety, and regression behaviour.
7. **Simulation** — a separate engine for fictional RPG rules and persistent-world state. Fictional mechanics must never silently become claims about reality.
8. **Interfaces and operations** — CLI first, then web/mobile UI; logging, backups, permissions, monitoring, and rollback.

## Research divisions

- LitRPG and fictional System design.
- AI, cognitive science, neuroscience, and computer science.
- Hardware, accelerators, networking, energy, and cooling.
- UAP, extraterrestrial life, paranormal and other unexplained claims.
- History, archaeology, mythology, religion, magic, alchemy, and folklore.

## Data flow

A source is registered, relevant material is extracted under permitted access, atomic claims are proposed, each claim is linked to its supporting or contradicting sources, and a reviewer assigns or confirms its status. Retrieval answers should expose the source trail and uncertainty.

## Autonomy boundary

Research automation may propose searches and draft records. It must not silently modify model weights, deploy code, spend money, contact people, control physical devices, or change permissions. Such actions require explicit approval, tests, and rollback plans.
