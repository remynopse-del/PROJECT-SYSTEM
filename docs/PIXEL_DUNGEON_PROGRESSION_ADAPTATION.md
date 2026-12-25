# Pixel Dungeon Format — Progression and Familiar Adaptation

Status: design proposal for Shattered System Dungeon. This document constrains the broader rank/familiar proposal to the actual play format: small turn-based grid maps, tile movement, discrete actions, floor transitions, limited inventory, tactical combat, consumable resources, and high consequences for mistakes.

## 1. The central design rule

Progression must create new tactical decisions on a small grid. It must not turn the game into an MMO, idle RPG, party battler, or a screen full of passive bonuses.

A turn is valuable. Every system must respect the action economy:
- One deliberate player action advances the world by one game turn.
- Movement, attacking, using an item, interacting, resting and changing equipment use the established turn rules.
- No familiar, status, summon, passive aura, or Scofox message may secretly grant extra player turns.
- Enemies and hazards resolve in a predictable order after the player's committed action.
- UI inspection, opening a character sheet, reading Scofox's already-known explanation and viewing inventory do not consume a turn.
- Scofox messages are event-driven and restrained. A message does not pause combat or create an extra action.

## 2. Campaign structure: reconcile HWFWM ranks with roguelike runs

HWFWM ranks take a long time and require major breakthroughs. A normal Pixel Dungeon expedition is short and often ends in death. Do not compress Normal-to-Transcendent into one dungeon run.

Recommended structure: **persistent adventurer + discrete dungeon expeditions**.
- The player character, chosen nature/background, essence configuration, permanent abilities, familiar bond, rank, discoveries and hub relationships persist between expeditions.
- Each expedition creates a fresh floor sequence, enemies, loot placement and tactical challenge from its seed.
- The player enters from a safe hub or threshold, explores a bounded set of floors, then extracts/returns through a valid exit or dies.
- Death is serious: lose expedition-carried loot and temporary run resources; preserve only what an explicit, tested recovery rule permits. Do not casually erase the entire long-term HWFWM character on every death.
- A classic permadeath mode may be added later as an optional separate ruleset. It must not be the default if the design promises long-term rank progression.
- The hub is a small menu/room, not an open-world MMO. It supports healing, familiar care, training, crafting, NPC services and expedition preparation.
- A complete rank breakthrough is a campaign achievement that may require multiple expeditions, story events, mentors, materials and trials.

This is an original adaptation to resolve the format conflict, not a claim about HWFWM canon.

## 3. Character levels and HWFWM ranks

Use two distinct progression scales:
- **Expedition level:** short-term level earned during a single expedition. It resets when the expedition ends. It grants a small number of tactical choices, talent points or temporary build adjustments.
- **Rank:** persistent campaign progression: Normal/Unranked, Iron, Bronze, Silver, Gold, Diamond, Transcendent. Rank does not reset between expeditions.

Do not create ten internal levels for every HWFWM rank in the first release. That would create a very long grind and confuse the clear Pixel Dungeon level-up loop.

Recommended first-release approach:
- Expedition level follows a compact curve tuned to the selected floor count. XP is gained from meaningful encounters, exploration discoveries and objectives, not repeated farming.
- A level-up is a brief choice screen with a small number of useful options (e.g. one talent point or one of a few stat/skill improvements). It does not grant an entire new ability set automatically.
- Rank advancement uses a separate checklist of campaign conditions and a breakthrough event at a safe hub/story location.
- No level-up can bypass an essence-slot requirement, awakening requirement, revelation, mentor condition or other rank gate.
- If a run ends before the player spends a level-up choice, store the pending choice safely; do not silently discard it.
- Exact XP curve, expedition level cap and floor pacing are balance decisions to be set after playtests.

## 4. Floor-based pacing

A dungeon floor should have one or more clear tactical purposes:
- introduce a new enemy behaviour, terrain feature, resource pressure, puzzle or environmental hazard;
- provide a meaningful choice between risk and reward;
- give the player space to use the abilities already earned;
- occasionally offer a rest/safe room, merchant, shrine, rescue or narrative encounter;
- create a clear route toward a floor guardian, boss, objective or exit.

Do not require a familiar, class, essence or ability to solve every floor. Every mandatory obstacle needs a baseline route or a clearly signposted alternative.

Rank gates should not be placed every few floors. Use several expeditions, milestones and major bosses/trials for each major rank. A boss can be a gatekeeper, but killing a boss alone must not automatically grant a rank if the other requirements are unmet.

## 5. Essence and ability systems on a small grid

- Keep four essence slots as a character-sheet system; do not display four large permanent panels over the map.
- In combat, expose only equipped/available abilities in a compact quickbar, with cooldown/resource cost and target/range cues.
- Every ability must specify: action cost, range, line-of-sight, target shape, damage/effect, duration, cooldown or resource cost, status interaction, rank scaling and counterplay.
- Area effects must show the affected tiles before confirmation.
- A movement ability must obey grid collision, occupancy, map bounds and hazard rules.
- A summon or familiar ability must not create an unlimited number of entities or block corridors permanently.
- An ability that affects multiple enemies should be balanced against the cost of spending the player's turn and the risk of enemy responses.
- Ability unlocks occur at safe progression screens or authored events, not in the middle of a dangerous turn unless the game explicitly pauses before the choice.
- Do not copy book ability names/effects without verified source material and a defined game implementation.

## 6. Familiar design for Pixel Dungeon

A familiar must be a tactical grid companion, not a second player with an independent real-time schedule.

### First-release familiar rules
- One active familiar at most.
- The familiar occupies a grid tile and has visible health/status. It can move through legal tiles and cannot pass through walls or closed doors unless its species rules explicitly allow it.
- The familiar receives one bounded companion behaviour opportunity per player turn, resolved as part of the same turn. It never creates an additional world turn.
- Default AI is simple and legible: follow, hold position, defend, or use a species ability when its conditions are met.
- The player can issue a compact command: Follow, Hold, Guard, or use a specific unlocked ability. Commands consume a turn only if they cause an in-world action; opening the command panel does not.
- If the familiar is too far away or separated by closed doors, it follows legal paths and cannot teleport unless a specific earned ability says so.
- It cannot occupy the same tile as the player, block the only exit, stand on a hazard indefinitely, or permanently obstruct a narrow corridor.
- Familiar attacks and abilities resolve within the same turn economy as monsters. They must not create a free extra player attack every turn.
- Familiar health and recovery are separate from player health. At zero health, the familiar is incapacitated/withdrawn according to a clearly defined recovery rule; no surprise permanent death in the first release.
- No familiar loot inventory in v1. It may carry one defined utility item only if that item has a clear UI and weight/slot rule.

### Familiar growth between expeditions
- Bond and species progression persist between expeditions.
- Familiar tactical level may advance slowly through use and training, but cap it relative to player progression.
- Evolution requires a species-specific milestone, a bond threshold, a resource and a safe hub event. It is never a random post-combat mutation.
- Evolution should change one or two tactical properties (movement, defence, scouting, attack pattern, utility), not add a sprawling independent talent tree.
- One active familiar is enough for the first release. Additional roster capacity can be a later rank reward, but only one should accompany the player in a narrow dungeon.

## 7. Other progression tracks and UI footprint

Every progression track must earn its screen space and provide a useful decision:
- Attributes: four core stats only; derived combat values are inspectable.
- Talents: a small tree with mutually meaningful choices, not dozens of passive percentage bonuses.
- Weapon proficiencies: improve through relevant use and trainers; show concise milestone progress.
- Crafting: small recipes and material upgrades at the hub or designated floor stations; avoid crafting menus during active combat.
- Equipment: limited slots and readable trade-offs; item rarity is not a synonym for power.
- Reputation: a few consequential faction relationships, displayed at the hub and in relevant dialogue.
- Bestiary/knowledge: optional information that helps the player make tactical decisions (senses, resistances, behaviour, known abilities).
- Titles and achievements: mostly descriptive, with modest and explicit rewards.
- Familiar: one compact panel and contextual command wheel.
- Scofox: speech bubbles only for meaningful events, warnings and player-requested explanations.

## 8. Difficulty and fairness

- Enemies use deterministic, readable turn-based behaviours: patrol, investigate, approach, flank if pathing supports it, attack, retreat, guard or use a telegraphed ability.
- A monster's rank and capabilities do not secretly scale to the player's current rank.
- Show strong telegraphs for high-impact attacks: affected tiles, timing and status effect.
- Higher-rank enemies should be rare and clearly signposted. If a lower-rank player can encounter them, the map must provide a viable escape, stealth or avoidance route.
- Rank difference affects the encounter qualitatively; do not solve it by giving bosses millions of hit points.
- Familiar strength counts toward encounter assessment, but enemies should still focus and threaten the player.
- Consumables, healing, line-of-sight, doorways, choke points, traps and retreat remain central tactical decisions.
- Avoid infinite healing, infinite kiting, familiar body-block loops and corridor softlocks. Add tests for each exploit.

## 9. Scofox and action economy

Scofox is not a visible avatar or a companion sprite. It is the text-only System identity.
- It may explain a newly unlocked ability, rank condition, familiar status, enemy scan or meaningful discovery.
- It must not speak after every step, kill, pickup or ordinary turn.
- Warnings appear before an irreversible high-risk action where the player has enough information to act.
- It never grants a free turn, pauses enemy resolution selectively, changes an outcome after the fact or supplies hidden combat information the character has not earned.
- Player replies are typed; questions about known state do not consume a turn. A request to perform an in-world action must resolve through the normal action queue.

## 10. Required implementation and tests

Build in this order:
1. Verify the existing Shattered Pixel Dungeon turn/action and floor-transition contracts before changing game source.
2. Implement persistent adventurer data separately from expedition/run state.
3. Implement deterministic expedition-level XP and pending level-up choice persistence.
4. Add a rank requirement evaluator and immutable rank-breakthrough event.
5. Add one familiar species with legal grid movement and one bounded action opportunity per player turn.
6. Add a small set of grid-aware abilities with action costs and previews.
7. Add hub progression and familiar care.
8. Add second familiar species and more abilities only after balance tests.

Required tests:
- exactly one world-turn resolution for one player action, including familiar behaviour;
- familiar cannot take an extra turn or attack twice in one player turn;
- familiar pathfinding respects walls, doors, hazards and occupancy;
- familiar never blocks the only route to the exit;
- familiar incapacitation/recovery survives save/load;
- expedition XP and level-up choice are deterministic and idempotent;
- expedition reset does not erase persistent rank/essence/bond state;
- death/extraction applies exactly the defined loss/persistence policy;
- rank advancement rejects missing requirements and commits once;
- area abilities preview the exact affected grid cells;
- all combat actions respect line-of-sight, range, cooldowns and action costs;
- Scofox messages do not alter turn count or combat state.

## 11. First playable scope

The first complete playable loop should be deliberately small:
- one safe hub;
- one compact dungeon with a handful of floors and a clear exit;
- Normal/Unranked character with one starting essence;
- one familiar species with Follow/Guard/Hold commands and one species ability;
- a handful of reviewed abilities with tile targeting;
- expedition levels with a small choice on level-up;
- persistent character record, familiar bond, discoveries and rank requirements;
- extraction and death recovery rules;
- Scofox text bubbles for the starting essence, a meaningful danger warning, familiar bond, and expedition completion.

Do not implement Gold/Diamond/Transcendent abilities or a large familiar roster in the first playable milestone. Preserve their data model and progression hooks, then add them only when the core grid loop is fun, fair and testable.
