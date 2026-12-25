# Character Creation Rules — Race and Background

Status: **proposed Scofox game rules; not yet approved or integrated**.
Parent system: PROJECT SYSTEM / Scofox.
Target game: Shattered System Dungeon.

## Authority and evidence
Scofox's versioned rules and event journal are authoritative for game mechanics. HWFWM is an inspiration and research reference, not a rules authority for this game's numerical balance. The community-maintained HWFWM wiki is secondary evidence and must not be represented as publisher canon.

The HWFWM community Natures index lists twelve known essence-capable natures: Outworlder, Celestine, Draconian, Elf, Goblin, Human, Lehenik, Leonid, Merfolk, Runic, Smoulder, and Valash. It separately describes magical races including Brightheart Smoulder and Messenger as unable to gain essences. The index reports six inherent nature abilities and possible later evolution, but its known-gifts table is incomplete. Until a nature's traits are verified and implemented, Scofox must not invent them.

The HWFWM community Attributes page identifies Power, Speed, Spirit, and Recovery. These names and broad concepts are a reference. HWFWM does not appear to provide a selectable pre-adventure background system assigning initial attribute packages; that mechanic is original to this game.

## Character creation contract
Character creation is a player-driven, ordered transaction:
1. Player selects a nature/race.
2. Player selects a background.
3. Scofox previews the resulting starting attributes and explains any currently implemented nature traits.
4. Player confirms.
5. Engine generates/accepts one new-game seed.
6. One atomic creation event records the character, nature, background, starting attributes, and starting essence roll.
7. Scofox announces only the committed result.

The player chooses race and background. Neither is randomly assigned. Scofox may explain and validate choices but must not silently substitute or reroll them.

## Nature rules — proposed
- Candidate roster: the twelve known essence-capable natures listed above.
- Nature choice does not modify starting attributes in the first balance pass.
- Nature will eventually determine appearance and verified racial traits.
- No combat, passive, resistance, movement, ability, or attribute effect is allowed until it has an explicit versioned PROJECT SYSTEM rule and tests.
- Magical races reported as unable to absorb essences are excluded from this ordinary starting pool. An alternate progression route would need its own approved rules.
- Incomplete community-wiki records remain flagged as unverified; inclusion in the candidate roster is not proof of primary-source canon.

## Background rules — proposed
Background is a pre-adventure life history, not a class and not a permanent build restriction.

Starting attributes use the four reference concepts Power, Speed, Spirit, and Recovery. Proposed baseline is 10 in each attribute. Each background allocates four additional points, making a fixed total of 44. The current simulation's generic attribute range is 0–100; these values fit that range. The baseline and allocations are original game-balance proposals, not HWFWM canon.

| Background | Power | Speed | Spirit | Recovery |
|---|---:|---:|---:|---:|
| Guard | +3 | +0 | +0 | +1 |
| Scout | +0 | +3 | +1 | +0 |
| Scholar | +0 | +1 | +3 | +0 |
| Survivor | +0 | +1 | +0 | +3 |
| Artisan | +2 | +0 | +2 | +0 |
| Field Medic | +0 | +0 | +1 | +3 |

Background skill tags are initially descriptive only. No extra item, recipe, skill, spell, advantage, or combat modifier is granted until separately defined and tested.

## Determinism and persistence
The creation operation must:
- validate nature/background IDs against versioned catalogues;
- compute attributes from the fixed baseline and selected background table, never from client-supplied arbitrary values;
- record catalogue IDs/versions and ruleset version;
- commit exactly once per new character;
- use the same committed creation seed for the starting essence operation;
- persist the essence roll record and all provenance;
- reject duplicate creation events and inconsistent replays;
- preserve choices and essence exactly across save/load;
- never reroll on load, restart, migration, or event replay.

Creation should be atomic: if any validation or essence-roll step fails, no partial playable character is committed.

## Scofox interaction
Scofox communicates in concise text bubbles, without a body, avatar, or voice. It should explain options and report committed state. Suggested messages:
- Nature recorded: [nature].
- Background recorded: [background].
- Initial attributes established.
- Essence awakening complete: [essence] — [rarity].

Scofox does not claim consciousness, hidden powers, or unimplemented mechanics. The messages above are proposed UI text.

## Required tests and gates
1. Every candidate nature has a stable ID, provenance, evidence status, and an explicit playable/locked status.
2. Every background sums to exactly four bonus points.
3. Every background yields the same total starting attribute budget.
4. Invalid nature/background IDs are rejected.
5. Player selections persist in the creation event.
6. Replaying the creation event is deterministic and does not reroll the essence.
7. Save/load roundtrip preserves all character creation data.
8. Python and Java implementations share golden test vectors.
9. Browser playtest checks selection, stat preview, and confirmation; Android build/device test is separate.
10. No merge to main until reviewed and approved.

## References
- HWFWM Natures (community-maintained): https://he-who-fights-with-monsters.fandom.com/wiki/Natures
- HWFWM Human (community-maintained): https://he-who-fights-with-monsters.fandom.com/wiki/Human
- HWFWM Attributes (community-maintained): https://he-who-fights-with-monsters.fandom.com/wiki/Attributes
