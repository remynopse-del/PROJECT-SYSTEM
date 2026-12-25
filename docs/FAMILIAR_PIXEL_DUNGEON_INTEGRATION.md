# Familiar integration contract for Shattered Pixel Dungeon

Status: source-informed design and persistent data model. This document does not claim that a familiar has been integrated into the Android game.

## First playable familiar

The first release should support one active familiar per adventurer, one small species catalogue, and three commands:

- **Follow:** remain near the player and use normal ally combat behaviour when appropriate.
- **Hold:** remain at the current tile and do not initiate attacks.
- **Guard:** remain near the chosen guard position and engage legal nearby threats using the existing ally combat rules.

The command UI is informational until a command is committed. A command that changes the familiar's in-world behaviour must use the game's established action-cost convention; opening the command panel or inspecting familiar status must not consume time.

## Existing engine architecture

The current game fork contains the upstream `DirectableAlly` implementation in:

`core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/actors/mobs/npcs/DirectableAlly.java`

It already provides:
- `followHero()` to clear a defend position and resume following;
- `defendPos(cell)` to move toward and defend a grid cell;
- `attacksAutomatically` to gate automatic enemy engagement;
- existing hunting/wandering states, grid pathfinding, occupancy and serialization of defend-position state.

The closest precedents are the Spirit Hawk in `actors/hero/abilities/huntress/SpiritHawk.java` and Light Ally in `actors/hero/abilities/cleric/PowerOfMany.java`. Both use `DirectableAlly`, join the existing actor collection through `GameScene.add(...)`, and use the existing character combat and save lifecycle.

### Command mapping proposal

Implement a small subclass of `DirectableAlly` and persist the selected command in its `Bundle`:

- Follow: set automatic attacks on and call `followHero()`.
- Hold: set automatic attacks off; set the defend position to the current familiar tile and stop the initial move-to-position state.
- Guard: set automatic attacks on; defend the current familiar tile or an explicitly selected adjacent legal tile, then stop the initial move-to-position state.

Hold and Guard deliberately share a stationary guard position but differ in automatic engagement. Guard must not make the familiar chase enemies across the floor. Any target selection must continue to obey existing visibility, reachability and combat checks.

This mapping must be validated in-game before it is treated as final. In particular, test how the existing `DirectableAlly.Wandering` and `Hunting` states transition when the defend position is the familiar's current cell.

## Turn economy — unresolved engine integration gate

The PROJECT SYSTEM contract defines one familiar behaviour opportunity within a committed player action. The Shattered engine does not expose that as a simple integer turn counter:

- `Actor` schedules actors by floating-point time and priority.
- `Hero.spendAndNext(time)` spends time and schedules the next actor.
- Hero actions can spend different amounts of time. Some operations use constant time; movement and attacks use speed-adjusted costs.
- `Mob.spend(time)` applies speed/slow modifiers.
- Existing allies are independent actors. A familiar subclass that simply inherits the default ally scheduler may act more or less often than the player depending on time costs, speed effects and actor priorities.

Therefore, do **not** claim that setting familiar speed to 1.0 alone guarantees exactly one familiar action per player action. Before autonomous combat is enabled, implement a tested action-commit gate or explicitly revise the game rule to the engine's shared time model with the user's approval.

Candidate integration point: inspect every hero action completion path and determine whether `Hero.next()` is a safe, exactly-once notification point. Do not hook it blindly: it can be reached from animation/callback paths, rest, and other non-standard flows. The implementation needs a monotonically increasing committed-action token, a deduplication guard, and tests for all hero action types and time modifiers.

Until this is solved, the familiar can be introduced as a non-combat, manually commanded companion prototype, but automatic attacks and special abilities remain disabled.

## Persistent state and floor transitions

The PROJECT SYSTEM model now records a familiar as part of the persistent adventurer:

- stable `familiar_id` and `species_id`;
- bond and growth;
- health and maximum health;
- command preference: Follow, Hold or Guard;
- status: active or incapacitated;
- evolution stage and unlocked ability IDs.

Incapacitation is recoverable; it is not permanent familiar death in the first release. Growth and bond are stored separately. No automatic evolution thresholds or stat bonuses are defined yet.

The game adapter must decide how the familiar survives floor changes. A normal `DirectableAlly` is a level actor; simply serializing it in one level does not prove that it will accompany the player to another level. The durable familiar record belongs with the persistent hero/campaign state, and the actor should be recreated exactly once when a new floor is loaded. Avoid duplicate actors on save/load, floor transitions, resurrection or scene reload.

## Spawn and movement safety

- Spawn only in an unoccupied adjacent passable/avoided tile using the same checks as existing ally spawn code.
- Use the existing character occupancy and pathfinding system; never move by directly editing the map occupancy arrays.
- Do not teleport through walls or closed doors unless a future explicit ability allows it.
- Do not let the familiar block the only exit, stairs, doors or critical one-tile corridors.
- If no legal spawn tile exists, keep the familiar in its persistent reserve state and report a restrained message; do not corrupt the floor load.
- Keep one active familiar maximum in the first playable release.

## Validation checklist before combat

1. Follow, Hold and Guard behave distinctly and survive save/load.
2. Hold never initiates an attack; Guard only attacks a legal threat within its permitted guard area.
3. Familiar movement respects walls, doors, hazards, occupancy and pathfinding.
4. A familiar never blocks stairs, exits or critical corridors permanently.
5. One familiar is restored after save/load and floor transitions; no duplicates remain in `Actor.chars()`.
6. Death/incapacitation removes or deactivates the actor safely while retaining the persistent familiar record.
7. Hero movement, attacks, item use, interactions, waiting, resting, haste, slow, paralysis and actor-priority ties cannot produce duplicate familiar actions or free attacks.
8. Opening the familiar panel or reading Scofox text does not advance actor time.
9. Only after the action-commit gate passes should one species-specific ability and autonomous combat be enabled.

## Scope boundary

This milestone adds durable familiar state to the engine-neutral PROJECT SYSTEM model and documents the Java adapter contract. It does not modify Shattered Pixel Dungeon Java classes, add a production familiar sprite, run Android/Gradle builds, or claim a tested APK.
