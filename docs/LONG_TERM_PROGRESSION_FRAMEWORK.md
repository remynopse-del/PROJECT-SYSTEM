# Shattered System Dungeon — Long-Term Progression Framework (Proposal)

Status: design proposal; not merged or authoritative until reviewed and accepted into PROJECT SYSTEM.

Evidence labels:
- Book-aligned reference: broad HWFWM progression concepts; verify against licensed books before canon claims.
- Community reference: secondary wiki summaries, useful for discovery, not authoritative canon.
- Original game proposal: mechanics introduced to make a playable dungeon game.
- Scofox rule: an implementation rule that must be encoded, versioned and tested before it can govern play.

## 1. Design principles

1. Preserve the HWFWM rank ladder and meaningful advancement gates.
2. Do not flatten rank advancement into ordinary XP grinding.
3. Use small internal levels to provide dungeon-scale rewards without claiming they are book canon.
4. Every reward must have a source: player action, quest, training, discovery, crafting, essence event, companion bond or rank breakthrough.
5. Scofox validates eligibility and records outcomes. Scofox does not invent rewards, reroll essences or silently change rules.
6. Rank gaps matter. A lower-rank character should not defeat a much higher-rank enemy through ordinary attrition.
7. Keep player, familiar, equipment, ability and world progression separate but connected.
8. Save advancement as immutable, versioned events so load/replay never grants duplicate rewards.

## 2. Two-layer progression model

### Rank (major power tier)

Proposed ladder: Normal/Unranked → Iron → Bronze → Silver → Gold → Diamond → Transcendent. The broad order and major distinctions are based on HWFWM community reference material and must be checked against primary book text.

### Game level (small milestones inside a rank)

Original game proposal: use levels 1–10 inside each rank band. The UI displays both, for example Iron · Level 4. These ten levels are a game convenience, not HWFWM canon. A character does not rank up merely by filling an XP bar.

- Levels 1–3: learn the rank's basic capabilities and establish a build.
- Levels 4–6: deepen abilities, unlock tactical choices and encounter complexity.
- Levels 7–9: demonstrate mastery, complete rank-specific trials and prepare a breakthrough.
- Level 10: eligible for the rank breakthrough only when all non-XP requirements are satisfied.

Do not set final XP thresholds until combat pacing and dungeon length have been playtested. XP is one input, never the sole advancement condition.

## 3. Rank gates and progression phases

### Normal / unranked
- Start with the one rolled starting essence in slot 1; slots 2–4 empty.
- Learn basic combat, exploration, crafting, survival and Scofox interaction.
- Establish attributes: Power, Speed, Spirit and Recovery.
- Discover essence-compatible materials, mentors, awakening resources and safe training.
- Rank-up preparation must include the required essence configuration and a valid advancement process; no random level-up can bypass it.

### Iron
- Book-aligned reference: all four essence slots are occupied by this rank; ability awakening may still be incomplete.
- Game systems: unlock additional essence slots through explicit story/world progression, not arbitrary level rewards.
- Begin the gradual supernatural body transformation as a rank feature.
- Abilities can remain locked until the relevant awakening requirements are met.
- Encounters begin to include coordinated monster behaviours, faction responses and dangerous elite threats.

### Bronze
- Book-aligned reference: all abilities are unlocked and advanced to Bronze [0].
- Treat this as a major build-completion milestone, not a small stat increase.
- Add ability synergy trials, advanced combat behaviours and deeper crafting.
- Ability ranks and the character's overall rank must be stored separately.

### Silver
- Book-aligned reference: a major jump in attributes, durability and supernatural capability.
- Rebalance the whole world simulation: lower-rank creatures, hazards and equipment should no longer scale linearly against Silver characters.
- Unlock high-impact movement, defence, area effects and environmental interactions only where supported by the character's actual abilities.
- Silver encounters should involve factions, territories and strategic objectives, not just larger health pools.

### Gold
- Book-aligned reference: Essence Revelations become central; defeating monsters alone is insufficient.
- Original game proposal: use revelation quests, personal trials, ability-use patterns, essence-themed discoveries and meaningful decisions.
- A revelation must be earned and recorded with evidence; Scofox can explain requirements but cannot award one without a valid event.
- Core use, if the game later supports cores, must have explicit consequences and cannot be silently treated as equivalent to ordinary progression.

### Diamond
- Book-aligned reference: peak mortal power and exceptionally rare.
- Original game proposal: require multiple verified revelations, world-scale trials, high-rank mentors or equivalent world events.
- Diamond progression changes world simulation and faction reactions; it is not just another damage multiplier.
- Avoid routine Diamond loot or common Diamond monsters.

### Transcendent and beyond
- Book-aligned reference: transcendence belongs to gods and Astral-level beings; Great Astral Being status has specific exceptional circumstances in the community reference.
- Keep this beyond the normal campaign and gate it behind unique world events, authority and narrative conditions.
- Do not promise a player can reach this tier in the first release.

## 4. Essence and ability progression

- Four essence slots remain the player limit in the current design.
- Starting game rule: one deterministic starting essence, slots 2–4 empty.
- Each essence's ability list must come from a reviewed catalogue. Never infer an ability from an essence name.
- HWFWM reference describes five abilities associated with an essence, with awakening stones used to unlock abilities. Validate exact details and exceptions against books before treating this as final canon.
- Track each ability independently: locked/awakened, rank, proficiency or mastery, cooldown/resource rules, source essence and versioned rule ID.
- Ability progression should reward use, training, discovery and relevant achievements, but avoid automatic grinding that makes all abilities identical.
- Confluence essences are a later progression system tied to valid combinations; they are not part of the ordinary starting roll. Divine and restricted essences require separate eligibility rules.
- No ability or stat bonus should be granted until its catalogue entry has a defined effect, rank behaviour, costs, limits, counters and tests.

## 5. Familiars and companions

Important evidence boundary: this is an original game subsystem unless a specific familiar mechanic is verified in the books. Do not label all game familiars as HWFWM canon.

Separate these categories in data:
1. Familiar: a magically bonded companion with its own identity and progression.
2. Tamed creature: a creature that follows or cooperates with the player but is not necessarily magically bonded.
3. Summoned entity: an ability-created manifestation, usually governed by the ability rather than an independent permanent companion.
4. Temporary ally/NPC: a world character with their own agenda and life.

### Familiar progression (original game proposal)
- Discovery: find an eligible creature, egg, spirit or bond opportunity through world events.
- Bond: complete a compatibility and trust event. Not every creature can become a familiar.
- Growth: familiar gains experience from survival, training, exploration and appropriate encounters; no passive level farming while stored.
- Roles: scout, guardian, disruptor, support, gatherer or specialist. Roles describe behaviour, not a fixed class.
- Abilities: a small, controlled ability set derived from the familiar species and its bond path. Each ability has costs, cooldowns and counters.
- Evolution: rare milestone requiring species-specific conditions, bond strength, environmental resources and a meaningful trial. Evolution must not be a random cosmetic reroll.
- Injury and recovery: familiars can be endangered, exhausted or temporarily unavailable. Avoid permanent loss without clear warning and explicit rules.
- Trust and autonomy: familiar decisions reflect its nature, training, bond and situation; it is not a mindless extra inventory slot.
- Late game: familiar evolution may change its role or unlock a specialization, but must not erase its original identity.

### Balance rules
- One active familiar initially; later capacity increases only through explicit rank/ability unlocks.
- Additional companions can remain at a safe base or in a roster, but should not all fight simultaneously.
- Familiar power must be included in encounter difficulty calculations.
- A familiar cannot exceed the player's effective rank without a documented exception and strong balancing rules.
- No familiar ability may duplicate a player ability without a distinct trade-off.

## 6. Other progression tracks

- Attributes: Power, Speed, Spirit, Recovery. Keep base attributes, equipment modifiers, temporary effects and rank transformations separately visible.
- Skills and proficiencies: weapon styles, evasion, tracking, crafting, medicine, survival, negotiation and lore. Improve through relevant use and training, not generic XP alone.
- Equipment: quality, material, enchantment and rank compatibility are separate fields. Higher rarity does not automatically mean better for every build.
- Crafting: recipes, research, material mastery, specialist stations and faction access.
- Reputation and factions: unlock mentors, services, regions and quests; reputation can be positive, negative or mixed by faction.
- Titles and achievements: mostly descriptive or narrowly scoped bonuses; avoid large hidden stat inflation.
- Knowledge: bestiary, maps, ecology, language, essence research and discovery records.
- World progression: territories, faction plans, dungeon states and NPC careers continue independently of the player's level.

## 7. Rarity and rewards

Use rarity to describe scarcity, not guaranteed power:
- Common: reliable and broadly available.
- Uncommon: more specialized or harder to source.
- Rare: distinctive effects or restricted acquisition.
- Epic: major build-defining potential.
- Legendary: exceptional, usually tied to a story, place, person or difficult condition.
- Divine/restricted: separate eligibility and world rules; not an ordinary random drop.

Keep item rarity, essence rarity, monster rank, ability rank and familiar evolution tier as different fields. Do not collapse them into one scale.

## 8. Difficulty and world simulation

- Rank is a hard indicator of threat, not an exact level equivalence.
- Use encounter bands: safe, manageable, dangerous, desperate and effectively impossible.
- Consider player rank, game level, current health/resources, active familiar, equipment, party size, terrain, preparation and monster intelligence.
- Monsters have their own ecology, territory, goals and threat response. Nearby encounters receive more simulation detail; distant world activity can be abstracted.
- A higher-rank enemy should use superior capabilities and tactics, not merely inflated HP.
- Retreat, stealth, negotiation, traps and environmental advantage should remain viable.
- Scofox warns only when danger is meaningful; silence remains intentional.

## 9. Scofox responsibilities

Scofox is the rules interface and impartial system operator:
- show current rank, level, attributes, essence slots, awakened abilities, familiar state and advancement requirements;
- explain why a requirement is or is not satisfied;
- announce valid milestones after they commit;
- record rule/catalogue versions and source provenance;
- remain silent when there is no meaningful update;
- never invent a book-canon rule, fabricate a reward, reroll a committed result or override a player's explicit choice.

## 10. Required data and tests before implementation

Create versioned schemas for rank definitions and breakthrough requirements; per-rank game-level thresholds; essence and ability catalogues; awakening resources and unlock events; familiar species, bond, growth, injury and evolution; skill/proficiency tracks; equipment and crafting; encounter threat bands; and Scofox message priority and event provenance.

Required tests:
- save/load never grants a second level, awakening, essence or familiar evolution;
- rank-up cannot occur without every required condition;
- lower-rank combat cannot bypass rank protections through unbounded stat stacking;
- ability unlocks are unique and idempotent;
- familiar evolution is deterministic and auditable;
- replaying an event never duplicates a reward;
- every player-visible reward points to a rule ID and event ID.

## 11. Open decisions

Do not silently decide exact XP thresholds and how long each game level should take; whether game level 10 is the only rank-up gate or one of several requirements; the number of active familiar slots at each rank; whether familiars are a core feature or optional branch; exact awakening resource supply and ability unlock pacing; which HWFWM details are confirmed from primary book text versus community summaries; or whether the first release stops at Bronze or includes Silver content.

Recommended first playable scope: Normal → Iron → Bronze, one familiar species line, a small reviewed ability catalogue, and one complete save/load/replay test path. Design the data model for later ranks now, but do not implement late-rank powers until their rules and balance can be tested.
