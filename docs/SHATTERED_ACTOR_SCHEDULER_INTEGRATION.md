# Shattered Pixel Dungeon Actor Scheduler — Integration Notes

Status: source-inspection notes for the Shattered System Dungeon adapter. These notes describe the upstream `master` source inspected on 2026-12-25. They are not a claim that the game fork has been modified.

## Source findings

### 1. There is one shared actor scheduler

Source: `core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/actors/Actor.java`.

- Actors store a floating-point `time` value and an `actPriority`.
- `Actor.process()` selects the actor with the earliest scheduled time.
- When times tie, the actor with the higher `actPriority()` is selected first.
- The selected actor's `act()` method runs; its return value controls whether the processing loop continues immediately or yields back to the scene/thread.
- `Actor.add(...)` registers actors in the shared collection and tracks `Char` instances. Adding a `Char` also registers its buffs.
- `Actor.init()` re-registers the hero, current-level mobs and blobs, then restores mob targets.
- `Actor.remove(...)` removes the actor from the scheduler and character collection.

Implication: a familiar must participate in this scheduler. A second, parallel familiar clock or a separate companion turn loop would conflict with the engine's existing time and priority model.

### 2. Existing allies are the closest implementation pattern

Source: `core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/actors/mobs/npcs/DirectableAlly.java`.

- `DirectableAlly` is an NPC based on the existing mob/character actor model.
- It sets `alignment = ALLY`, enables intelligent-ally behaviour, and sets its priority relative to ordinary mobs.
- It already supports follow, defend-position and target-character commands.
- Its wandering and hunting states use the normal grid movement and mob AI paths.
- Its defend-position and movement state are serialized through `Bundle`.

Source: `core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/actors/hero/abilities/huntress/SpiritHawk.java`.

- The Spirit Hawk is implemented as a `DirectableAlly` subclass.
- It is added through `GameScene.add(...)`, so it joins the normal actor lifecycle.
- It uses normal actor `act()` and `spend(...)` scheduling.
- Its temporary lifetime and other companion-specific state are stored and restored with `Bundle`.
- Its commands reuse the existing directable-ally controls.

Source: `core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/actors/hero/abilities/cleric/PowerOfMany.java`.

- The Light Ally is another `DirectableAlly` subclass.
- It uses the existing character and mob combat model, and is registered through `GameScene.add(...)`.

Implication: prefer a familiar-specific subclass of the existing ally framework over a new actor scheduler or a non-actor sprite that independently changes combat state. This is a compatibility direction, not a final class design.

### 3. Scheduling is not identical to a simple integer turn counter

The engine schedules actors using floating-point time, action costs, actor speed and priority. A player action can therefore have timing consequences that do not map cleanly to a separate integer counter.

Implication:
- Keep the PROJECT SYSTEM `world_turn` as an abstract committed-player-action/event identifier for rules and replay.
- Do not equate it with `Actor.now()` or replace the scheduler's time model.
- Before coding the familiar, inspect the exact hero action methods and actor spend/speed interactions in the current game branch.
- Define and test the familiar's allowed action budget against movement, attacks, item use, waiting, haste/slow effects and other time-cost modifiers.
- A companion action must not add a second player action, cancel enemy scheduling, or repeat an attack because a player action consumed unusual time.

### 4. Grid occupancy and persistence must remain engine-owned

Sources: `actors/Char.java`, `levels/Level.java`, `Dungeon.java`, and the ally examples above.

- Familiar movement must use the existing character/grid occupancy, passability and pathfinding rules.
- The familiar must not share a tile illegally, walk through closed doors/walls without an explicit ability, or trap the player behind it.
- Actor state is not persisted merely because a visual sprite exists. Familiar gameplay state must be stored and restored through the game's established bundle/save lifecycle.
- Level loading clears and rebuilds the actor scheduler. A persistent familiar must be reintroduced at the correct point in level restoration and have its target/state restored safely.

## Recommended implementation sequence

1. Inspect the exact current branch versions of `Hero`, `Char`, `Actor`, `DirectableAlly`, `GameScene` and level save/load code before changing them.
2. Prototype one familiar as a subclass of the existing ally pattern, with no new combat power initially.
3. Implement Follow, Hold and Guard by reusing existing directable-ally behaviour where possible.
4. Add explicit familiar action-budget rules and tests before enabling autonomous attacks.
5. Add save/load and floor-transition tests for familiar identity, position, health, command and bond.
6. Only then connect familiar species abilities and persistent PROJECT SYSTEM bond/evolution data.

## Required engine-level tests

- Familiar is registered exactly once and removed cleanly.
- One hero action cannot cause duplicate familiar actions or duplicate attacks.
- Different hero action costs and speed effects do not create unbounded companion actions.
- Actor priority never causes the familiar to skip required enemy responses or act out of order.
- Follow/hold/guard respect grid occupancy, doors, hazards and passability.
- Familiar cannot permanently block the only exit or a critical corridor.
- Save/load and floor transitions restore one familiar with the same identity and state.
- Incapacitation/removal does not leave stale actors in the scheduler.
- Familiar messages and command UI do not themselves advance actor time.

## Scope boundary

This is a source-informed integration plan only. No Shattered Pixel Dungeon Java source, Android build, APK, or playable browser build was changed or tested by this document. The upstream repository is GPL-3.0-or-later; any game-fork changes must preserve its licensing obligations.
