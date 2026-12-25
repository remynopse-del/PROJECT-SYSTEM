# HWFWM progression, rank and difficulty audit

**Audit date:** 2026-12-25  
**Purpose:** Establish the book-supported progression and difficulty model for Shattered System Dungeon.  
**Authority boundary:** This is a book-canon research note plus explicitly labelled inferences. It is not a LAW ruleset and does not alter Scofox/PROJECT SYSTEM rules.  
**Handling:** Paraphrase and chapter/source locators only. No book prose or raw book files are stored here.

## Executive conclusion

The novels do **not** describe a conventional single character-level/experience-point ladder. They describe several linked but distinct progression tracks:

1. An overall essence-user rank (Normal, Iron, Bronze, Silver, Gold, Diamond).
2. Four attributes: Power, Speed, Spirit and Recovery. Each has its own rank/sublevel.
3. Four essences, normally one bonded to each attribute.
4. Five abilities associated with each essence, giving a twenty-ability set. Each ability advances independently and has rank-specific effects.
5. A displayed percentage toward the next overall rank, which appears to track the four attribute sublevels. The exact calculation is a strong inference from repeated character sheets, not an explicit universal formula found in the reviewed passages.
6. A progression wall/plateau can prevent meaningful advancement even after substantial activity. Rank advancement is not simply a count of kills or a linear XP bar.

For the game, the safest book-faithful direction is to replace the *visible* generic XP-level concept with overall rank, four attributes, essence completion and individual ability ranks. Keep the inherited Shattered Pixel Dungeon level field internally until every save, item, enemy and loot dependency is safely migrated.

## Evidence hierarchy used

- **Primary book evidence:** User-provided EPUBs for Books 1–9, plus the publisher's Book 1 preview.
- **Existing chapter research:** PROJECT-SYSTEM chapter notes for Books 1–3. These are paraphrased observations with chapter locators.
- **Secondary navigation/cross-check:** ProgressionTime volume recaps. These are not treated as primary canon and are not used to establish a rule when the book text is unavailable.
- **Community game adaptations:** Fan-made tabletop/RPG conversions are not book canon and are not used as authoritative sources.
- **Scofox/LAW:** Current source audit does not identify an imported, complete LAW codex/ruleset. Do not re-label book mechanics or inferences as LAW rules.

## Scofox/PROJECT SYSTEM evidence boundary

The PROJECT-SYSTEM evidence policy separates `book_canon`, `law_verified`, `inference`, `game_design` and `unverified`. Book observations and inferences are reference-only; the current rule-import code permits runtime execution only for reviewed, approved and conflict-free `law_verified` or `game_design` records. The PROJECT-SYSTEM LAW source audit says the inspected branch does not contain the complete LAW codex or detailed rule corpus, so it cannot currently substantiate specific LAW mechanics.

The adjacent LAW Dungeon repository contains an append-only `ProgressionLedger` and deliberately has no generic XP or rank formula. This is an architecture reference from a separate game project, **not** a Scofox rule or HWFWM book mechanic.

**Implementation consequence:** preserve the evidence gate. A book observation may inform a reviewed game-design adaptation, but it does not become a LAW rule automatically. Do not invent an XP curve. The 44-point starting budget in the current Android game is not sourced by the inspected Scofox/PROJECT SYSTEM records.

## Book-supported progression findings

### Essence and attribute structure

- The four attributes are **Power, Speed, Spirit and Recovery**.
- An essence bonds to one attribute. The bond is recorded in character status displays; examples include Dark → Speed, Blood → Power, Doom → Spirit and Sin → Recovery.
- An ordinary essence user completes a set of four essences to reach Iron rank. Book 1 shows one essence as 25% of the four-essence requirement; Book 1 explanations describe four essences as the Iron-rank threshold.
- The first three essences can combine to produce a fourth **confluence essence**. This is not simply a fourth unrelated essence selected from the same pool.
- An essence grants one initially awakened ability and four unawakened abilities. A complete four-essence set therefore contains twenty abilities.
- Awakening stones can awaken unawakened abilities. Essence and stone choice influence the likely ability theme, but the result is not presented as perfectly deterministic.
- Book 1 describes the linked attribute increasing through mastery of all five abilities associated with its essence. The precise universal mastery formula and every exception are not established by the reviewed material.

**Primary references:** Book 1, Chapters 8, 15, 19 and 99; Book 2, Chapters 5, 7 and 8.  
**Research records:** [Book 1 Ch. 8](HWFWM_BOOK1_CHAPTER_8.md), [Book 1 Ch. 15](HWFWM_BOOK1_CHAPTER_15.md), [Book 1 Chs. 17–25](HWFWM_BOOK1_CHAPTERS_17_25.md), [Book 1 Ch. 99](HWFWM_BOOK1_CHAPTER_99.md), [Book 2 Ch. 5](HWFWM_BOOK2_CHAPTER_5.md), [Book 2 Ch. 7](HWFWM_BOOK2_CHAPTER_7.md), [Book 2 Ch. 8](HWFWM_BOOK2_CHAPTER_8.md).

### Overall rank, attribute sublevels and ability ranks

- The observed overall ladder is **Normal → Iron → Bronze → Silver → Gold → Diamond**. Transcendent states and exceptional transformations appear later, but should not be added to the ordinary player progression without further research and a deliberate design decision.
- Overall character rank, attribute rank/sublevel and individual ability rank are separate status fields. A character can have abilities that are ahead of other abilities, and an ability can reach a tier before the character's overall rank does.
- Ability displays include a rank, a numbered sublevel and a percentage (for example, Iron 0, Bronze 8, Silver 3 with progress percentages). Abilities unlock different effects at Iron, Bronze, Silver and higher tiers.
- Ability advancement can plateau despite frequent use. Training, deliberate practice, ability integration and appropriate challenges matter; simply repeating the same activity is not guaranteed to keep producing gains.
- An ability can be prevented from advancing into a higher tier until the user's attributes have reached the corresponding rank. Book 5 gives this restriction for Jason's perception ability.
- Book 6, Chapter 41 shows an earlier **ability-growth bottleneck**: Jason's attributes are still Silver 3, but abilities that reach Silver 4 advance extremely slowly or stop. Book 7, Chapter 15 separately identifies **the fourth threshold in all four attributes (Silver 4)** as the commonly recognised Silver-rank “wall”. Book 8 refers back to Jason reaching that attribute wall. These are related but distinct observations: do not collapse the ability-level slowdown into the four-attribute wall. Neither is evidence that all characters automatically rank up after a fixed number of fights.

**Primary references:** Book 2, Chapters 5 and 22; Book 3, Chapters 14, 21 and 45; Book 4 status display; Book 5, Chapter 4 and Silver-rank transition; Book 6, Chapter 41; Book 7, Chapter 15; Books 8–9 follow-on status and wall references.  
**Research records:** [Book 2 Ch. 22](HWFWM_BOOK2_CHAPTER_22.md), [Book 3 Ch. 14](HWFWM_BOOK3_CHAPTER_14.md), [Book 3 Ch. 21](HWFWM_BOOK3_CHAPTER_21.md), [Book 3 Ch. 45](HWFWM_BOOK3_CHAPTER_45.md).

### Rank-up transition and physical change

Book 5, Chapter 31 depicts Jason's Bronze-to-Silver transition as a substantial bodily transformation: a purge phase, the breakdown of the old body and reconstruction in the new rank. The event produces a powerful aura projection. This is one character's observed physiology, not a universal animation specification for every race, but it establishes that a rank-up is more than changing a number in a status panel.

Book 5, Chapter 32 also describes Silver-rank resilience and damage reduction as distinct from attack capability: even relatively weak undead can be difficult to clear when they retain Silver-level durability and mitigation. Encounter planning therefore needs to model rank-based resilience separately from offensive strength.

### Progression pace

Book 5 provides a particularly useful pacing reference:

- Jason's Iron-to-Bronze progression takes about a year and a quarter and is described as a normal timeframe.
- The standard Bronze-to-Silver progression is described as about three years, with substantial flexibility.
- Opportunity and dedication are identified as major factors. Monster surges can accelerate advancement by providing unusually good opportunities.
- The later stages of a rank are harder to advance through than the earlier stages.

Book 6 shows Jason at Silver 3 in all four attributes and 30% toward Gold, then describes him as having hit the Silver wall; meaningful advancement is expected to require years of grinding. Books 7–9 continue to show the wall as a real obstacle.

These are character examples and broad in-world expectations, **not fixed timers**. The game should preserve slow, effortful progression without forcing every player through an identical calendar duration.

#### Additional cross-volume confirmation from the full Book 5–9 EPUB scan

The focused full-text review of the user-supplied Books 4–9 confirms and sharpens the earlier chapter notes:

- **Book 5, Chapter 4:** Jason's status page shows Bronze 7/8/7/7 and 72.5% toward Silver. The same chapter explicitly describes roughly 1¼ years from Iron to Bronze as normal, around three years from Bronze to Silver as a flexible standard, opportunity and dedication as the major factors, monster surges as accelerants, and late-rank advancement as harder than early-rank advancement.
- **Book 5, Chapter 15:** an individual ability reaches Silver 0 and receives a new Silver-tier effect, but its advancement is then explicitly capped until all four attributes reach Silver. This confirms an ability's tier and the character's attribute rank are separate gates.
- **Book 5, Chapters 18 and 25:** an ability is observed advancing quickly when repeatedly applied in a relevant combat situation; another character is warned not to rely on monster cores alone, but to grow both essence abilities and mastery. These are examples of contextual growth and training, not a universal numeric use-to-XP formula.
- **Book 5, Chapter 27:** Jason considers a Gold-rank monster categorically beyond him at Bronze; he describes the Bronze-to-Silver gap as something he had learned to overcome, while Silver-to-Gold is a much larger leap. A coordinated Silver team might change the encounter, but even that is described as uncertain at early Silver.
- **Book 5, Chapters 7 and 50:** abilities that ignore rank disparity exist as explicit exceptions. They do not make an opponent automatically easy to kill; the same passage notes the toughness of higher-rank monsters. Rank protection is therefore a real default, not an absolute rule.
- **Book 7, Chapter 15:** all four attributes at the fourth Silver threshold are explicitly called the “wall” in adventuring circles.
- **Book 7, Chapter 29:** Jason describes having reached the grind-wall on the long path to Gold, with years expected before meaningful progress after the monster surge.
- **Book 8, Chapter 68:** Farrah confirms Jason reached the Silver wall unusually quickly relative to most, reinforcing that reaching it is a distinct plateau.
- **Book 9, Chapter 45:** Taika's advancement slows when monster waves and proto-spaces end. Ordinary random manifestations are less concentrated and generally weaker in most zones, so opportunities to advance through combat become scarcer. Appropriate challenges and access to training/teams affect progression opportunities.

These passages support a slow, opportunity-sensitive advancement model with ability-specific gates and substantial encounter-risk differences between ranks. They still do not supply a universal XP curve, exact rank-disparity damage multiplier, or deterministic advancement clock.

Further focused review of Books 4–9 adds several important refinements:

- **Rank-up is a physical transition:** Book 5, Chapter 31 depicts a purge and reconstruction during Jason's Bronze-to-Silver rank-up, with a powerful aura release. Book 9, Chapters 92–93 show Taika still physically strained after his own Silver transition. The exact body changes may differ by species; do not impose Jason's transformation on every race.
- **There are two observed Silver bottlenecks:** Book 6, Chapter 41 shows individual abilities stalling at Silver 4 while Jason's four attributes remain Silver 3. Book 7, Chapter 15 separately calls all four attributes reaching Silver 4 the recognised Silver wall. Treat them as separate progression constraints until the books clarify their relationship.
- **Silver changes encounter dynamics:** Book 9, Chapter 85 describes three broad monster encounter types—swarms of weaker monsters, balanced packs, and powerful solitary/pair threats. At lower ranks, the strongest monsters are most dangerous and rank-disparity mitigation matters more. At Silver, even weak monsters are highly resilient; one-hit kills become less common, and the most dangerous encounters are groups too numerous to focus down but too tough to clear quickly.
- **Environmental difficulty is more than monster rank:** Book 4, Chapter 2 gives distinct stamina, health and mana recovery penalties in magical desolation. Book 4, Chapters 39–40 and Book 5, Chapters 20 and 53 describe changes in magical saturation/density affecting recovery, manifestation frequency, direct monster appearances and persistent high-rank zones.
- **Advancement routes are plural:** Books 4–6 show core and non-core routes, structured retraining, physical/magical conditioning, deliberate practice and ability mastery. Neither Essence possession nor core absorption guarantees competence.
- **Appropriate challenge changes with rank:** Book 5, Chapter 62 explains that Silver-to-Gold advancement traditionally uses many challenging Silver-rank monsters; Gold-rank monsters are too dangerous to confront casually, even for elite essence users. Book 9, Chapter 75 shows Taika using solo contracts to push into Silver, while Chapter 81 shows a monster surge creating an unusually large population of new Silver-rank adventurers.

### Difficulty implications confirmed by the books

The novels repeatedly show that equal-rank labels are not sufficient to determine encounter difficulty:

- Rank sets a strong baseline for attributes, resilience and ability tier, but ability exceptions can bypass specific protections.
- Monster toughness, body type, mobility, special attacks, resistances, numbers and environmental advantage change the danger of an encounter.
- Team composition, support, tactical preparation, consumables and the ability to exploit a target's weaknesses can alter an otherwise unfavourable matchup.
- A large number of lower-rank opponents can create pressure, but numbers alone do not imply that they can overcome a higher-rank target.
- Rank gap severity is not a uniform linear step. The book examples explicitly distinguish Bronze-to-Silver from Silver-to-Gold.

**Implementation boundary:** threat evaluation should be multi-factor and rule-driven, not a simple “enemy level equals player level” scaler. Exact numeric modifiers remain unresolved until a LAW source provides them.

## High-confidence inference: displayed rank-progress percentage

Several independent character-sheet snapshots match the same arithmetic pattern:

| Source snapshot | Four attribute sublevels | Displayed progress |
|---|---:|---:|
| Book 1, Ch. 99 | Iron 2, 0, 0, 2 | 10% |
| Book 2, Ch. 22 | Iron 5, 0, 0, 5 | 25% |
| Book 4 status display | Bronze 3, 2, 2, 3 | 25% |
| Book 5, Ch. 4 | Bronze 7, 8, 7, 7 | 72.5% |
| Book 6, Ch. 41 | Silver 3, 3, 3, 3 | 30% |

In all five examples, the displayed percentage equals the **average of the four attribute sublevel numbers multiplied by ten**.

**Classification: inference, high confidence, not an explicitly stated universal formula in the reviewed passages.** Do not silently label it book canon or LAW. It is a strong candidate for the game's displayed progress calculation, but the Silver wall and any exceptional rank-up conditions must be represented separately. Do not activate this as an authoritative progression rule until the user approves the adaptation or further primary-text research confirms the formula.

## Book-supported difficulty and encounter structure

### Rank disparity and suppression

- Rank is a meaningful power threshold. A higher-ranked entity suppresses the effectiveness of lower-ranked opponents; lower-rank attacks and abilities can be reduced or resisted because of the rank gap.
- Iron rank grants baseline damage reduction against Normal-rank damage and increased resistance to Normal-rank effects. The books show corresponding higher-rank defensive advantages against lower-rank sources.
- Rank disparity is not an absolute guarantee of victory. Specific abilities, titles, items, tactics and special damage types can bypass or reduce rank-based protection.
- Book 3's **Defiant** evolution is an explicit exception: it removes the enhanced resistance granted solely by rank disparity and removes rank-based aura suppression, while not removing the inherent strength of a higher-rank aura.
- Temporary spirit-coin boosts can partly overcome a rank disadvantage, but the boost is temporary and carries a subsequent weakness period.
- Suppression collars are a distinct item effect that can suppress essence abilities and some racial abilities; they should not be conflated with aura suppression or inherent rank resistance.

**Primary references:** Book 1, Chapter 19; Book 3, Chapter 21; Books 4–7 provide further examples of rank-disparity bypass and resistance.

### Environmental difficulty and monster ecology

- **Magical density** and **magical saturation** are separate variables.
- Magical density affects the strength/rank of monsters, magical items and rituals that can function normally in an area.
- Magical saturation affects how frequently magical manifestations occur. High saturation can produce sustained monster surges.
- Monster manifestations, local ecology, habitat, monster behaviour and regional magic all affect encounter pressure. Monster rank should not be generated from dungeon depth alone.
- Higher-rank intelligent monsters can be especially dangerous because they coordinate, adapt and exploit openings. Numbers, tactics, terrain and ability synergy matter alongside raw rank.
- Monster cores provide an alternative advancement path. The books describe potential trade-offs: core users may not integrate or master their full ability sets as effectively. This is not the default essence-user path.

**Primary references:** Book 1, Chapter 19; Book 2 provisional system index, Sections 4–9; Book 2, Chapter 53; Books 6–7 examples of magical density, saturation and monster surges.

## LAW implementation constraints confirmed from the source repository

The LAW Dungeon repository contributes an implementation contract that must be preserved when translating the book observations:

- **M25 character and ability framework:** character state separates identity/nature, attributes, Essence slots, racial gifts, equipment and advancement history. Ability records carry source/evidence, effects, targets, activation requirements, costs, duration, cooldown, range, rank, limitations and counters. The availability gate requires a LAW-verified executable ability, acquisition, no suppression and satisfied requirements. This is an eligibility check only; the LAW rule resolver must determine effects.
- **M25 progression:** advancement is recorded in an append-only event ledger. It deliberately does not calculate generic XP or rank thresholds.
- **M26 equipment modifiers:** executable modifiers require LAW verification, explicit approval, a numeric value, target, operation and non-empty stacking policy. The gate collects instructions; it does not perform arithmetic or mutate attributes. No generic equipment bonuses or stacking assumptions are permitted.
- **M27 rule registry:** runtime execution requires all of: `evidence_class=law_verified`, `status=verified`, `executable=true` and `approved_for_runtime=true`. Book observations, inference and game-design records remain reference-only. There is no automatic promotion from HWFWM book canon to LAW-verified, no numeric rule interpreter, and no claim that the full LAW codex has been imported or audited.

**Effect on this game:** progression and combat difficulty must be built as event-driven, source-tagged systems. Attribute/rank/ability values are not executable merely because they resemble book examples. Do not use the current 44-point attribute total as a rank formula or infer equipment/combat modifiers. Unknown rules must fail closed.

## Recommended game translation — original implementation proposals

These are implementation proposals inspired by the books, **not additional book rules**:

1. **Player status:** show overall rank, progress estimate, four attributes, four essence slots, confluence status and per-ability rank/progress. Do not make one generic XP level the player's visible progression.
2. **Attribute growth:** link each essence to one attribute and track the five associated abilities separately. The exact mastery thresholds remain unresolved.
3. **Rank progression:** use the four-essence Iron threshold and the documented rank ladder. Keep later rank-up conditions data-driven and evidence-tagged until fully reconciled.
4. **Progress display:** retain the attribute-average calculation as a high-confidence inference only; make it configurable and visibly distinguish it from confirmed rules until approved.
5. **Pacing:** use training, deliberate practice, meaningful challenges, opportunity and world events. Do not award automatic level-ups for kill counts or use a fixed XP curve.
6. **Difficulty:** assign each monster a rank and behaviour profile. Resolve rank disparity, resistance, aura suppression, ability exceptions, enemy intelligence, group coordination and environment separately. Do not scale every enemy to the player's current level.
7. **World simulation:** track magical density and saturation independently. Density influences feasible monster rank; saturation influences manifestation frequency and surge pressure.
8. **Compatibility:** keep the legacy SPD hero level as an internal compatibility field until its effects on item requirements, enemy scaling, badges, saves and loot have been audited.
9. **Scope:** no familiars are to be added to the current game build. Their existence in the novels does not override the user's explicit scope decision.

## Existing Shattered System Dungeon creation data requiring provenance

The current game implementation uses a 44-point starting-attribute total, six backgrounds with four-point bonus distributions, and a twelve-nature candidate list. The inspected HWFWM chapters and the current Scofox/LAW source records do not establish the 44-point total or those background bonuses. Treat them as **original game-design data pending provenance**, not as book canon or verified Scofox rules.

The nature candidates and essence catalogue are explicitly drawn from a community-index reference, not publisher canon. The four attribute names are book-supported, but the current 44-point numeric allocation is not the same thing as the books' attribute rank/sublevel progression. Keep these as separate data concepts until a source-backed mapping is found and approved.

The current character-creation code also stores one seeded starting essence and leaves the other three slots empty. Four essence slots are book-supported; the exact starting essence selection method and deterministic seed implementation are game-design choices unless a Scofox source establishes otherwise.

## Unresolved questions — do not invent answers

- Is the attribute sublevel range formally 0–9 for every attribute and every rank?
- Is the progress percentage always the arithmetic mean of the four attribute sublevels, including after the Silver wall?
- What exact mastery threshold advances a linked attribute?
- What are the complete rank-up requirements from Iron to Bronze, Bronze to Silver, Silver to Gold and beyond?
- What breaks the Silver wall, and are there multiple routes?
- What are the numeric rank-disparity damage and resistance formulas?
- What are the exact magical-density and saturation thresholds for monster rank and manifestation frequency?
- How does monster-core taint accumulate and how is it removed?
- What are the complete awakening-stone rarity probabilities and ability eligibility rules?

## Essence rarity and first-Essence acquisition

A focused rarity audit now records exact Book 1–6 chapter locators. Book 1 identifies Dark as uncommon, Sin as legendary/rarest category, and Might as common but highly regarded. Book 2, Chapter 9 describes a five-stage one-to-five-star scale for awakening stones (common one-star, uncommon two-star, epic four-star/second-highest) and calls Rune Essence epic/four-star. Books 2–3 identify Myriad as legendary and Discord as epic; Book 4 identifies Feast as uncommon; Book 5 describes Might as common, Potent as extremely rare and Vast as exceptionally unusual; Book 6 identifies Renewal as second-highest rarity and Dimension as legendary.

**Important limits:** the five-star description is explicit for awakening stones; a complete star-to-name mapping for every Essence category is not fully established. No universal Essence draw/drop percentages are supplied by the books. Common rarity is not equivalent to weak power.

[Full chapter-located Essence rarity audit](HWFWM_ESSENCE_RARITY_AND_ACQUISITION_AUDIT_2026-12-25.md).

## Source coverage as of 2026-12-25

- **Books 1–3:** chapter-level paraphrase records and provisional system indexes exist. Full cross-chapter reconciliation remains incomplete.
- **Book 4:** all 74 chapters received a focused progression/difficulty mechanics scan, with contextual notes for Chapters 1–10, 11–40 and 41–74. Full literary chapter review and cross-volume reconciliation remain pending.
- **Book 5:** all 68 chapters received a focused progression/difficulty mechanics scan, with contextual notes for Chapters 1–10, 11–20, 21–30, 31–40, 41–50 and 51–68. Full literary chapter review and cross-volume reconciliation remain pending.
- **Books 6–9:** all numbered chapters were scanned for rank, ability progression, attribute status, rank disparity, training, monster ecology and environmental magic; high-value passages received direct contextual review and individual review notes. Full chapter-by-chapter reconciliation remains pending.
- **Books 10–12:** the author's official [reading page](https://hewhofightswithmonsters.com/read) states these volumes are available through Amazon and Audible, but their primary text was not found in the current Gmail source corpus.
- **Book 13:** the author's official [homepage](https://hewhofightswithmonsters.com/) advertises a 2026-10-06 release date and links to Podium/Audible. The page's "upcoming" heading is stale relative to the current date, so the dated release information is the useful availability signal. The primary text was not found in the current Gmail source corpus.
- **Secondary recap pages:** useful for navigation and cross-checking, not authoritative when the corresponding novel text is unavailable.

The book review must continue sequentially, recording chapter coverage, contradictions and exceptions. Do not mark a volume complete until its chapter-level evidence ledger and cross-volume reconciliation are complete.
