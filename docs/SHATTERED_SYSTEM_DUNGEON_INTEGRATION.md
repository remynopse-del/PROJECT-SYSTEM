# Shattered System Dungeon — Integration Foundation

Status: design and asset-audit milestone only. This document does not claim that an Android build or a playable Shattered Pixel Dungeon fork has been produced.

## Product goal

Create a private, Android-first personal game derived from Shattered Pixel Dungeon, retaining its turn-based roguelike dungeon structure while replacing its presentation and game rules with the user's supplied art and the authoritative PROJECT SYSTEM ruleset.

Upstream source: https://github.com/00-Evan/shattered-pixel-dungeon  
Upstream license: GNU GPL v3. Preserve upstream copyright/license notices and provide the corresponding source when distributing a modified build. Do not remove attribution or imply endorsement.

## Authority boundary

PROJECT SYSTEM is the game-rules authority. The Shattered Pixel Dungeon codebase is the gameplay/engine foundation only.

- Deterministic game rules decide legal actions, hit/miss, damage, status effects, rewards, rarity, XP, levels, class/race rules, spell costs, cooldowns, resistances, and encounter outcomes.
- AI/System narration may explain validated state and offer legal choices; it must not invent or commit game outcomes.
- Do not fill gaps with arbitrary RPG assumptions. If a requested rule is not yet implemented or canonically specified in PROJECT SYSTEM, mark it as unresolved and add a domain-design/test milestone before enabling it.
- Keep the in-game System identity, Scofox, distinct from the player character. Scofox remains a restrained, text-only System presence; no avatar, voice, or controllable body.
- Preserve deterministic seeds/replayability and event provenance where the engine supports them.
- Preserve slow progression, causal encounters, valid quiet periods, and restrained notifications.
- Use a hybrid encounter model only where the PROJECT SYSTEM combat domain supports it: exploration transitions to turn-based combat on validated hostile detection, player attack, or hostile hit. Do not fake missing combat calculations.

## Ruleset integration map

The game adapter must consume versioned PROJECT SYSTEM domain data for:

1. Character creation: races, classes, origins, attributes, starting choices, restrictions.
2. Progression: XP sources, thresholds, levels, stat growth, skill/ability unlocks, caps, advancement choices.
3. Combat: action legality, initiative, accuracy/evasion, damage, armour, criticals, range, line of sight, turn ownership, escape, defeat and victory.
4. Magic: schools, spell definitions, targeting, mana/resource costs, cooldowns, cast conditions, scaling, status application and resistance.
5. Abilities: active/passive abilities, prerequisites, costs, cooldowns, ranks, upgrades and effect resolution.
6. Bestiary: species, race/faction, senses, movement, AI goals, abilities, resistances, immunities, drops and encounter ecology.
7. Items: equipment slots, weapons, armour, consumables, materials, rarity tiers, affixes, enchantments, durability and loot tables.
8. Difficulty: floor/depth bands, biome hazards, encounter composition, elites, bosses, reward budgets and explicit difficulty modifiers.
9. World and narrative: locations, factions, quests, discoveries, NPC goals, causal encounters and journal history.

Every gameplay-facing value must be read from the versioned ruleset/state or be a clearly identified base-game mechanic retained by explicit adapter decision. No player-facing stat, level, rarity, reward or ability may be fabricated by UI code.

## Asset audit (email subject: "Pixel d")

Three ZIP attachments were found and read from the user's email.

### FreeCharactersAnimationsAssetPack (2).zip

- Contains Human Soldier Sword & Shield and Monster Slime sprite sheets, with idle, walk, attacks, block, hurt, death and jump/fall animations.
- The included License.txt allows personal and commercial use and modification, says credit is appreciated, and prohibits redistribution/resale of the asset itself.
- Treat as private-use game content only unless the asset author confirms broader redistribution rights. Do not publish the raw pack or a standalone extracted asset archive.

### Tiny RPG Character Asset Pack 02 v1.01-Free Demon_A&Blood Monster_A (1).zip

- Contains Demon_A and Blood Monster_A sprite sequences/sheets, including idle, walk, two attacks, hurt and death; both shadow and no-shadow variants.
- The matching official itch.io listing identifies the author as Zerie and provides the license: personal and commercial video game use and modification are allowed; redistribution, resale or re-upload of the assets (modified or unmodified) is prohibited; credit is appreciated but not required.
- Source/license reference: https://zerie.itch.io/tiny-rpg-character-asset-pack-02
- These assets may be integrated into the game, but must not be published as a standalone pack or raw asset download. Keep the source/license record with the project.

### Super Pixel Effects Gigapack (Free Version) v3.4.0.zip

- Contains 6,095 PNG frames grouped into Explosions, Fantasy Spells, Impacts, Lightning, Magic Bursts, Sci-fi, Smoke Bursts, Splatters, Symbols and Fire.
- The included guide recommends 15 FPS (about 66.7 ms/frame).
- Its included license summary permits bundling the effects inside a game/application, including commercial and non-commercial use, but requires attribution and forbids re-uploading the asset pack as a standalone pack.
- Required credit: "Super Pixel Effects Gigapack — Will Tice / unTied Games" (or "Pixel Art Assets — Will Tice / unTied Games").
- Keep the license and credit in the game's credits/about screen and source distribution.

## Planned visual replacement

- Player: map the soldier's idle/walk/attack/block/hurt/death sequences to the player animation state machine after validating cell size, frame order, pivot and direction support.
- Enemies: map Demon_A and Blood Monster_A to distinct enemy definitions; the official Zerie license permits use in personal and commercial video game projects but forbids standalone redistribution. Map Slime only for private use unless broader redistribution rights are confirmed.
- Effects: build a curated effect registry from the gigapack. Assign effects to spell cast, projectile, hit, critical hit, elemental/status application, buff/debuff, death, environmental hazard and boss actions. Keep gameplay timing independent of animation timing.
- Retain a consistent tile footprint and pivot so the sprites fit the dungeon grid. Generate explicit atlases/manifests and validate frame bounds, frame durations, pivots and transparent padding.
- Do not replace unrelated terrain/UI assets until matching replacements are available; avoid a mixed-scale visual result.

## Android delivery requirements

- Target the user's Android phone first. Provide an installable APK for private testing and a browser preview where feasible.
- Keep source, build instructions, licenses, attribution and asset provenance alongside the project.
- Test touch movement, targeting, inventory, menus, text scaling, screen rotation, save/resume, pause/resume, battery/performance and offline operation.
- A build is not complete until it installs and launches on a real Android device and a short dungeon run is playtested.
- Do not claim an APK exists until an actual APK has been built and its file verified.

## Milestones

1. **Foundation and rights audit** — this document; confirm upstream GPLv3 obligations and asset permissions.
2. **Source acquisition and reproducible Android build** — obtain the upstream source archive/repository, pin a commit, build an untouched baseline APK and record its checksum.
3. **Asset pipeline** — extract approved assets into the game project, normalize atlases/animations, generate manifests and license/credit records.
4. **Rules adapter** — define a typed, versioned interface between the game and PROJECT SYSTEM; add tests for every supported rule path.
5. **Player and enemy visual replacement** — integrate approved player/enemy sprites without changing combat semantics.
6. **Effects and spell presentation** — connect visual effects to validated rule events; visuals never determine damage or status.
7. **System-driven RPG conversion** — races, classes, attributes, progression, abilities, spells, rarity, bestiary, difficulty, loot and quests, implemented only as authoritative rules become available.
8. **Android playtest and release candidate** — build, install, test, fix and provide the APK plus source.

## Current blockers

- The current execution environment could not resolve github.com for a local Git clone. The GitHub connector can inspect repository metadata and text files, but it cannot supply the full binary repository archive to this build environment.
- The two character packs have different redistribution terms. The Zerie pack's official license is confirmed; the FreeCharacters pack prohibits redistribution/resale and should remain private-use unless the author confirms that the intended APK distribution is covered. Keep rights status attached to each asset.
- PROJECT SYSTEM's documented engine is still an incremental deterministic simulation/gameplay foundation, not a complete RPG ruleset or a Shattered Pixel Dungeon adapter. Missing mechanics must be implemented and tested before being used in the game.
