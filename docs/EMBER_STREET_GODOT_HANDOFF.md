# Ember Street — Godot handoff and repository status

This document records the current Godot client handoff alongside the PROJECT-SYSTEM integration contract.

## Important separation

- The Godot project is the playable client: scenes, GDScript, rendering, input, combat feel, animation, audio and UI.
- PROJECT-SYSTEM is the optional deterministic simulation/research backend: world state, event provenance, NPC goals, ecology and encounter selection.
- The Godot game must remain playable when the Python backend is absent.

## Current Godot project snapshot

The current local development snapshot is named **Ember Street**. It contains:
- Godot project descriptor and intro/main/player scenes.
- GDScript for intro sequence, game loop, player, mobs, NPC behaviour, HUD and database access.
- JSON data for Essences, abilities, mobs, balance, rules and world state.
- Pixel-art sprites and frame resources for the player, NPCs, monsters, buildings, props and effects.
- A provisional world bible and a PROJECT-SYSTEM integration note.

The intended opening sequence is the terminal boot, accelerating code/glyph display, brief blackout, Essence reveal and blue System notification. Combat is intended to use deliberate commitment/recovery, dodge timing, enemy telegraphs, stamina and Essence abilities.

## Canon and provenance rules

Keep source claims separated as:
- `book_canon`: directly supported by HWFWM text.
- `inference`: plausible interpretation, not settled canon.
- `game_design`: implementation choice for this game.
- `unverified`: requires further source checking.

Do not invent Essence rarity odds or resolve the three-versus-four-Essence Confluence discrepancy without evidence. The current world bible is provisional, not an approved rulebook.

## Repository delivery status — 2026-12-22

This branch currently contains the integration contract at `docs/EMBER_STREET_GODOT_INTEGRATION.md`. The complete Godot project source tree and binary art assets have **not** been committed here yet. The available GitHub connector can commit UTF-8 text and Git blobs, but its repository-fetch interface does not upload a local directory or binary archive in one operation. This handoff file is not a substitute for the playable project.

## Next implementation steps

1. Create a dedicated `Ember-Street` game repository (keep it separate from PROJECT-SYSTEM and LAW Dungeon).
2. Import the full Godot project tree, including all PNG/TRES/TS​​CN/GDScript/JSON files and the exact `project.godot`.
3. Add a Godot headless import/parse validation workflow, then a desktop export and Android export workflow when export templates are available.
4. Add an automated smoke test for the intro-to-Essence-to-gameplay sequence and combat loop.
5. Implement the JSONL bridge described in `EMBER_STREET_GODOT_INTEGRATION.md` only after the standalone Godot client is stable.

## Opening the current integration work

See the [Godot integration contract](EMBER_STREET_GODOT_INTEGRATION.md).