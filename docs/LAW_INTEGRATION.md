# LAW authority bridge

## Purpose

PROJECT-SYSTEM may use the user's LAW project as an authorised source of rules, concepts, and design constraints. LAW remains a separate project and source of authority; this document defines a controlled bridge, not a merger of the repositories.

Primary LAW project: [LAW Dungeon](https://github.com/remynopse-del/-LAW-Dungeon).

## What has been verified from the LAW repository

The current LAW Dungeon README describes the project as an Android-first, turn-based pixel-dungeon game using the LAW world/codex as its authoritative source of setting rules. It establishes these explicit constraints:

- LAW is authoritative for setting rules; gameplay rules must be explicitly verified before becoming executable.
- Evidence labels remain distinct: `book_canon`, `law_verified`, `inference`, `game_design`, and `unverified`.
- Unknown, incomplete, or unapproved rules fail closed and cannot silently affect gameplay.
- Progression thresholds, ability costs, effects, and generic XP curves must not be invented.
- Visuals and animation communicate outcomes; they do not determine combat results.
- The target is portrait, touch-friendly, offline-first 2D gameplay, with actual device compatibility still requiring testing.
- Godot 4/GDScript is the runtime; Python supports offline validation; JSON stores structured records and evidence.

The LAW Dungeon README also states that the HWFWM source audit is incomplete. Observations must not automatically be treated as universal rules.

## Separation of knowledge classes

PROJECT-SYSTEM must preserve the following independent classifications:

| Classification | Meaning | May become executable? |
|---|---|---|
| `law_verified` | Explicitly verified against the LAW source/codex, with a locator and version | Only after rule validation and approval |
| `book_canon` | Explicitly stated in an authorised book source | No; book canon is not LAW |
| `inference` | Interpretation derived from one or more sources | No, unless separately approved as game design |
| `game_design` | An original PROJECT-SYSTEM design decision | Only after explicit review and versioning |
| `unverified` | Missing, ambiguous, incomplete, or conflicting support | No |

Do not collapse these labels into a generic confidence score. A high-confidence inference is still an inference, not a verified LAW rule.

## Import and provenance requirements

Every imported LAW record must retain:

- stable source identifier and exact repository/file path (or codex document identifier);
- source revision, commit SHA, and retrieval date;
- section, page, heading, or other precise locator where available;
- verbatim rule statement only where permitted; otherwise a faithful concise paraphrase;
- classification and verification status;
- dependencies, prerequisites, exceptions, and known contradictions;
- reviewer and approval history;
- supersession links when the source changes.

A repository README is project policy and architecture documentation. It is not a substitute for the underlying LAW codex. Do not infer specific metaphysical, character, ability, combat, or progression rules from the README.

## Rule activation gate

A rule may enter a simulation ruleset only when all of the following are true:

1. Its source is accessible and identified precisely.
2. Its meaning, scope, dependencies, and exceptions have been reviewed.
3. Its classification is appropriate and not `unverified`.
4. Any required game-design translation is recorded separately from the source rule.
5. The implementation has deterministic tests for valid, invalid, boundary, and conflicting cases.
6. The rule is versioned and approved by a human reviewer.

Unknown or conflicting cases must return an explicit unresolved result. They must not silently fall back to invented mechanics.

## Safe cross-project reuse

PROJECT-SYSTEM may reuse LAW concepts and verified constraints for research, comparison, and simulation architecture. It must not:

- modify the LAW repository as part of PROJECT-SYSTEM work;
- present book canon, community claims, or inference as LAW;
- copy LAW implementation files wholesale without an explicit reuse decision and licence review;
- assume that permission to use LAW material means permission to redistribute the underlying codex;
- claim complete LAW coverage until the relevant source corpus has been inventoried and reviewed.

## Initial integration work

1. Build a metadata-only LAW source inventory with revision and locator fields.
2. Add a LAW rule adapter that imports reviewed records without changing their source classification.
3. Add validation that blocks unverified rules from executable simulation rulesets.
4. Add cross-source comparison reports showing agreement, contradiction, and gaps between LAW and authorised LitRPG canon.
5. Keep all raw book/codex text out of the public PROJECT-SYSTEM repository unless its rights and licence explicitly permit storage there.

## Current limitations

The bridge has now been checked against the LAW Dungeon `feature/m27-law-rule-registry` tree at commit `e3404ff3e0b790424d97020a87f354d87fc2b142`, including `Scripts/Rules/RuleRecord.gd`, `Scripts/Rules/RuleRegistry.gd`, `docs/milestones/M27_LAW_RULE_REGISTRY.md`, `docs/ARCHITECTURE.md`, and `README.md`.

The inspected code confirms a narrow runtime gate: a record needs `law_verified`, `verified`, `executable=true`, and `approved_for_runtime=true`; unknown IDs and duplicate registrations are rejected. The M27 document explicitly says the registry is not the LAW codex and does not implement automatic promotion, approval identity/permissions, a rule-effect interpreter, or complete codex import.

The inspected branch tree contains no underlying LAW codex/source corpus. The architecture and registry files define policy and validation boundaries; they do not substantiate specific LAW mechanics. Therefore no detailed metaphysical, ability, combat, progression, or setting rules are asserted here, and no LAW rules have been imported as executable PROJECT-SYSTEM rules.

See `docs/LAW_SOURCE_AUDIT.md` for the exact inspected-file inventory and remaining gaps.
