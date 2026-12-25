# Essence Rules — Starting Essence Contract

Status: draft rules module; PR #138. No existing player/world save format is changed by this helper.

## Design intent

A newly created player character receives exactly one starting essence, selected from a versioned catalogue using the new game's seed. The game adapter must persist the returned record at character creation. Save/load/replay must consume the persisted record, not rerun the selector.

The player and Scofox are separate entities. Scofox may narrate the committed result; the deterministic rules layer selects and records it.

## Rarity distribution

The source material establishes Common, Uncommon, Rare, Epic and Legendary as essence rarity tiers, but the located books and reference index do not supply numeric random-generation percentages. The following are original game-design weights, not canon odds:

| Tier | Weight | Chance |
|---|---:|---:|
| Common | 7,500 / 10,000 | 75% |
| Uncommon | 1,800 / 10,000 | 18% |
| Rare | 500 / 10,000 | 5% |
| Epic | 150 / 10,000 | 1.5% |
| Legendary | 50 / 10,000 | 0.5% |

Selection is two-stage: select the rarity by weight, then select uniformly within that rarity. Unknown-rarity catalogue entries are retained for research but excluded from the roll. Weight values are integer basis points and must sum to 10,000.

## Determinism contract

The selector uses SHA-256 counter-based draws with a domain-separated UTF-8 input containing the rule version, catalogue version, game seed, draw index, and rejection counter. The first draw selects a rarity bucket; the second selects an entry in that bucket. Rejection sampling avoids modulo bias.

A Java/Android adapter must implement the exact byte/string encoding, big-endian 64-bit extraction, rejection threshold, and draw order. Add shared golden vectors before shipping a second-language port.

## Catalogue boundary

The packaged catalogue currently records 147 names from a community-maintained HWFWM index: 89 Common, 24 Uncommon, 11 Rare, 12 Epic, 6 Legendary, and 5 Unknown. It stores names and rarity only. It is not an official publisher database; entries should be verified against licensed primary sources before final canon status.

Do not infer stats, attributes, spells, abilities, status effects, confluence results, or balance from an essence name. Those belong in separately reviewed PROJECT SYSTEM rules and original game content.

## Current implementation boundary

PR #138 adds:
- packaged name/rarity reference catalogue;
- catalogue validation and duplicate-ID rejection;
- deterministic seeded rarity-first selection;
- roll provenance including seed, catalogue ID/version, and rule version;
- tests for catalogue coverage, deterministic results, unknown-rarity exclusion, weights, seeds, and duplicate IDs.

It does not yet:
- add an essence field to WorldState/player entities;
- add an append-only player-creation/essence-assignment event;
- implement save/load migration or replay integration;
- generate or unlock abilities;
- connect the Java game adapter or browser game UI.

## Next implementation

1. Confirm CI and review the catalogue.
2. Add a versioned `assign_starting_essence` event or player-creation transaction that stores the complete roll record exactly once.
3. Add replay validation and save/load round-trip tests proving the essence cannot change on reload.
4. Publish cross-language golden vectors for the Android Java port.
5. Connect the game character-creation screen and Scofox message to the committed player-state result.
6. Browser-test the creation flow and test the Android build separately.
