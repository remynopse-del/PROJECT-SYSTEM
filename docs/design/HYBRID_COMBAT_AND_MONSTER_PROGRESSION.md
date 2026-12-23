# Hybrid Combat and Monster-Derived Progression

**Status:** design specification  
**Project:** PROJECT-SYSTEM / Scofox  
**Purpose:** define a reusable, engine-neutral gameplay contract that a future game can call. This document specifies game-simulation behaviour; it does not claim that fictional powers or supernatural mechanics exist in the real world.

## 1. Product boundary and identity

Scofox is the named System identity in PROJECT-SYSTEM. The repository charter also describes a broader, evidence-aware real-world research ambition. These concerns must not be conflated.

Use explicit profiles/rulesets:
- **Game profile:** fictional attributes, monsters, abilities, loot, levels, combat and quests are valid only inside a named game world and versioned ruleset.
- **Research profile:** claims about reality retain evidence classes, provenance, uncertainty, consent and safety constraints. Game rewards never become real-world achievements or capabilities.

Scofox should retain a coherent identity across profiles—continuity, concise status messages, memory, restrained notifications and transparent state—but each profile has separate state, permissions and rules.

The game engine owns rendering, animation, input and sound. PROJECT-SYSTEM owns authoritative world state, perception, combat, progression, rewards and System events.

## 2. Core experience

The player explores in real time. The world is not permanently turn-based. Turn-based combat begins only when one of the following happens:

1. A hostile enemy detects/spots the player.
2. The player initiates an attack against a hostile enemy.
3. A hostile enemy successfully hits the player while the player was not already in a combat encounter.

When none of these conditions is true, ordinary exploration remains real-time.

### 2.1 State machine

The initial state machine is:

```text
EXPLORATION_REALTIME
  | enemy_detection_confirmed
  | player_attack_hostile
  | hostile_hit_player
  v
COMBAT_TURN_BASED
  | all hostiles defeated
  | player escapes / disengages
  | hostiles lose contact and disengage
  v
COMBAT_RESOLUTION
  |
  v
EXPLORATION_REALTIME
```

Valid transitions are explicit events, not AI-generated narration. A save may occur in either exploration or combat state.

### 2.2 Trigger semantics

**Enemy spots player**
- Perception is evaluated during real-time world updates.
- When a hostile's detection check succeeds, emit `enemy_detected_player` and enter turn-based combat immediately, before that enemy performs a new attack.
- Detection is based on measurable rules: range, line of sight, occlusion, facing if used, lighting, noise, stealth, movement, enemy senses and alertness.
- Merely having an enemy nearby does not start combat if it has not detected the player.

**Player attacks enemy**
- The attack intent triggers combat before resolution.
- Preserve the initiating attack as the player's first committed combat action.
- Do not execute it twice, skip it, or grant an extra free action during the mode transition.

**Enemy hits player**
- If the hostile was already visible/aware and its attack is part of a detected encounter, combat should already have started before its attack is resolved.
- If an unseen/untracked hostile attack lands during exploration, resolve that one incoming hit as the initiating event, then enter combat from the post-hit state. The attacker must not receive a second free attack merely because combat began.
- If an unseen attack misses, do not automatically claim that the player has been hit; use the game's chosen detection/near-miss rule to decide whether combat starts.

## 3. Real-time exploration simulation

- Player movement and ordinary world updates run in real time, with a configurable fixed simulation step.
- Perception checks occur at a deterministic cadence and use stable entity IDs and the world seed.
- Nearby actors receive detailed updates; distant actors use lower-cost abstract simulation.
- Enemies can patrol, sleep, hunt, investigate sounds, flee, guard territory or pursue authored goals.
- An enemy can notice a player without instantly attacking. Detection starts turn-based mode; its next move/attack is governed by the combat initiative rules.
- Noise and visual information may alert additional enemies. They join only if they can perceive the event or reach the encounter under the rules.
- No constant System notifications: quiet activity remains quiet.

## 4. Turn-based combat

The tactical model is tile/grid based, inspired by the readable action economy of Pixel Dungeon. It should be implementable by a 2D top-down game, but the rules engine must not depend on Godot or any specific engine.

### 4.1 Round structure

Version 1 uses one committed action per eligible actor per round:
1. Determine the eligible actors and initiative order.
2. Accept one legal player action.
3. Resolve that action through deterministic rules.
4. Resolve enemy and allied turns in initiative order.
5. Advance durations, cooldowns, damage-over-time, regeneration and local encounter simulation.
6. Check victory, defeat, escape and disengagement conditions.
7. Emit a complete ordered event report.

Supported action categories:
- move one or more legal tiles according to movement rules;
- melee attack;
- ranged attack;
- use an active ability;
- use an item;
- interact with a tactical object;
- wait, defend or prepare;
- attempt to flee.

The UI may present buttons, menus or keyboard/controller inputs; these are game-engine concerns. The core receives typed action requests and returns typed results.

### 4.2 Initiative and fairness

- Initiative is computed from versioned actor attributes and encounter conditions, with seeded tie-breaking where needed.
- Surprise/ambush is an explicit state derived from perception, stealth and alertness—not a narrative judgement.
- A mode transition never gives an actor an unearned duplicate turn.
- If the player initiated an attack, that attack is committed once; the remainder of the round follows initiative.
- If an enemy detected the player first, it does not receive a free attack simply for noticing. Its turn follows initiative unless a separately defined ambush rule applies.
- Speed may affect initiative in v1. Additional actions per round should be a later, explicitly balanced ruleset feature.

### 4.3 Spatial and tactical rules

- Grid coordinates, movement cost, terrain blocking, range, line of sight and area-of-effect shapes are ruleset data.
- Ranged attacks and abilities must validate range and obstruction.
- Actors cannot occupy invalid/blocked tiles unless the ruleset defines a special movement ability.
- Pathfinding proposes movement; the rules engine validates the resulting step.
- Enemy AI selects from legal actions. It cannot bypass action costs or spatial constraints.

### 4.4 Damage and effects

Combat resolution must use explicit, versioned formulas for:
- attack accuracy and defence/evasion;
- armour/resistance and damage types;
- critical outcomes, if enabled;
- shields, barriers and temporary protection;
- healing and resource restoration;
- status effects, duration and stacking;
- cooldowns and resource costs;
- death, incapacitation and revival, if the ruleset supports them.

The first playable ruleset should stay small. Avoid introducing a large collection of stats before each one has a clear gameplay purpose and tests.

### 4.5 Combat end conditions

Combat can end when:
- all hostile actors are defeated or otherwise removed from the encounter;
- the player successfully escapes and no hostile can continue the encounter;
- the player breaks line of sight/contact and hostiles complete a defined search/disengagement process;
- a scripted encounter resolution explicitly ends the combat under validated rules.

Do not return to real-time simply because the player has moved one tile away. Use explicit disengagement state and a short configurable confirmation period to prevent mode-switch exploits.

### 4.6 World time during combat

- Combat rounds advance world time by a defined amount.
- Local actors, hazards and effects that can influence the encounter continue to update.
- Distant world activity may be coarsened or deferred; it must not create an unavoidable off-screen attack during a tactical round.
- Persist enough state to resume a combat encounter after app closure or process restart.

## 5. Monster-derived progression

HWFWM is a research reference for broad progression design patterns, not a source to copy verbatim. The original PROJECT-SYSTEM implementation should use its own terminology, content, tables, balance and formulas.

### 5.1 Research observations and evidence quality

The currently retrieved HWFWM pages are from a community-maintained Fandom wiki, not the books themselves:
- The [Essences page](https://he-who-fights-with-monsters.fandom.com/wiki/Essences) describes essence rarity, a set of potential abilities per essence, and abilities being influenced by the user's build.
- The [Awakening Stones page](https://he-who-fights-with-monsters.fandom.com/wiki/Awakening_Stones) says ability awakening is influenced by race, essences, knowledge and what has not yet been awakened; it notes personality as a theory.
- The [Monsters page](https://he-who-fights-with-monsters.fandom.com/wiki/Monsters) describes monster ranks and magical composition.

These are secondary summaries and must not be treated as definitive canon without book/chapter verification. Store each research claim with its exact source, locator, evidence class and verification status. Distinguish:
1. book passage directly checked;
2. official author/publisher material;
3. community/fan summary;
4. inference from multiple sources;
5. original PROJECT-SYSTEM design.

### 5.2 Original progression model: monster imprints

Proposed original mechanic: monsters may leave behind **imprints**—a ruleset-defined record of a trait, adaptation, technique or magical property. This is an original design placeholder, not HWFWM terminology.

An imprint may be earned from:
- defeating a monster;
- surviving or meaningfully engaging with a dangerous monster;
- studying its behaviour or anatomy;
- completing a special encounter or quest;
- crafting/refining a material obtained from it.

Not every kill grants a power. Routine victories should usually grant experience/mastery and ordinary materials. Rare imprints or unlock opportunities are governed by explicit drop rules, player history and progression gates.

### 5.3 Ability acquisition pipeline

A possible ability unlock must pass this deterministic pipeline:

1. **Eligibility:** actor meets rank/level, prerequisite, capacity and ruleset conditions.
2. **Evidence:** encounter history, monster traits, materials, study records or quest flags support the candidate.
3. **Candidate generation:** deterministic rules select from the eligible ability catalogue using the world seed and recorded inputs.
4. **Compatibility:** verify attribute/build affinity, duplicate rules, slot/capacity limits and incompatible effects.
5. **Cost:** apply required resources, materials, training or choice.
6. **Commit:** record the ability in the player state and append a replayable event.
7. **Presentation:** Scofox may explain the unlock in its voice, but cannot invent or alter the result.

The player should sometimes choose between several valid options. The system should avoid repetitive or useless duplicates and support evolving an existing ability rather than endlessly adding more.

### 5.4 Ability data contract

Each ability should define:
- stable ID and content version;
- name, description and tags;
- active/passive/triggered classification;
- prerequisites and rank/level gates;
- resource cost and cooldown;
- target rules, range and area shape;
- deterministic effect definition;
- duration, stacking and interaction rules;
- progression/evolution path;
- drawbacks, limits and counters;
- source/provenance classification if inspired by research.

AI may draft descriptions or propose new candidate content. Only reviewed, schema-valid content may enter the active game catalogue.

### 5.5 Rewards

A monster encounter can produce:
- experience and mastery;
- materials, crafting ingredients and trophies;
- knowledge about species, attacks, weaknesses and ecology;
- quest/faction consequences;
- an eligible imprint or ability-unlock opportunity.

Reward amounts and eligibility must be calculated from encounter context and ruleset tables. Prevent farming exploits using repeat-kill diminishing returns, encounter identity, cooldowns or other explicit anti-exploit rules where appropriate.

## 6. Deterministic authority and replay

The rules engine is authoritative:
- AI can propose dialogue, narrative framing, NPC intent, quest hooks and candidate content.
- AI cannot commit hits, misses, damage, death, loot, XP, ability unlocks or other mechanical outcomes.
- Every random decision uses a seeded RNG whose state is replayable.
- Every action records actor, target, input, ruleset version, RNG result/seed position, outcome and resulting state hash.
- Replaying the same initial state, action sequence and ruleset version must reproduce the same state and event history.
- Invalid actions fail without partially mutating state.

## 7. Engine-neutral API contract

Expose versioned commands and events. Initial command families:

- `exploration.move`
- `exploration.wait`
- `combat.begin` (normally emitted by a trigger, not trusted as an arbitrary client mutation)
- `combat.submit_action`
- `combat.escape`
- `progression.claim_unlock`
- `progression.study_monster`
- `inventory.use_item`

Initial event families:

- `perception.enemy_detected_player`
- `combat.started`
- `combat.turn_started`
- `combat.action_resolved`
- `combat.actor_defeated`
- `combat.ended`
- `progression.experience_awarded`
- `progression.imprint_discovered`
- `progression.ability_unlocked`
- `system.message_created`

All commands must be validated server-side/core-side. The game client must never be trusted to submit a claimed damage result or reward.

## 8. Implementation sequence

1. Audit and preserve the current `WorldSimulation` save/replay/hash-chain contract.
2. Split combat, perception, progression and ability catalogue into focused domain modules while preserving the deterministic kernel.
3. Add a versioned encounter state and transition tests.
4. Add real-time perception and trigger semantics.
5. Add turn sequencing, legal actions, enemy decision selection and disengagement.
6. Add monster encounter records, rewards and imprint/ability unlocks.
7. Persist and replay the full player/combat state.
8. Expose a typed, engine-neutral API and contract tests.
9. Build a tiny non-Godot integration harness.
10. Build the first Godot adapter and playable Android vertical slice after the core contract is stable.

## 9. Initial acceptance tests

- Nearby but unaware enemies do not start combat.
- A successful enemy detection starts combat before the enemy's next attack.
- A player attack starts combat and resolves exactly once.
- An unseen successful hostile hit is applied once and starts combat without a second free attack.
- Occlusion, stealth, light, sound, range and special senses produce deterministic detection results.
- Initiative is stable for the same state and seed.
- Each actor takes only its allowed action(s) per round.
- Enemy joins are caused by valid perception/path rules.
- Cooldowns and status durations advance by the correct number of rounds.
- Escape/disengagement prevents instant mode-toggle exploits.
- A save made mid-combat can be loaded and replayed exactly.
- Monster rewards and unlock offers are reproducible and satisfy all gates.
- Invalid client-supplied damage/reward claims are rejected.
- The same core API can be called without Godot installed.

## 10. Reference links

- [HWFWM Essences — fan-maintained wiki](https://he-who-fights-with-monsters.fandom.com/wiki/Essences)
- [HWFWM Awakening Stones — fan-maintained wiki](https://he-who-fights-with-monsters.fandom.com/wiki/Awakening_Stones)
- [HWFWM Monsters — fan-maintained wiki](https://he-who-fights-with-monsters.fandom.com/wiki/Monsters)
- [Pixel Dungeon turn model — fan-maintained wiki](https://pixeldungeon.fandom.com/wiki/Turn)
- [Pixel Dungeon enemy detection — fan-maintained wiki](https://pixeldungeon.fandom.com/wiki/Game_mechanics/Enemies)

Pixel Dungeon's wiki describes a turn as a time unit in which the hero and NPCs act, and documents enemy notice as dependent on distance and stealth. This supports the broad action-economy and perception ideas here; it is not intended as a direct copy of its implementation.
