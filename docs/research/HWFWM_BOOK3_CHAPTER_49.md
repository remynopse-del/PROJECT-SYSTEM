# He Who Fights with Monsters — Book 3, Chapter 49: Sin Eater

**Evidence class:** book_canon  
**Source locator:** Book 3 EPUB, OPF spine positions 92–93, `text/part0052_split_000.html` and `text/part0052_split_001.html`.  
**Source edition:** Gmail attachment in message `1a28efcec391aedf`, part `1`.  
**Review status:** Full logical chapter reviewed from the Book 3 archive.  
**Scope:** Paraphrase only; no raw chapter prose stored.

## The vampire horde attacks
- The blood weaver's army reaches the team's defensive platform in a coordinated wave.
- Neil uses **Reels of Fortune**, which produces random effects on random individuals in the area. At bronze rank, a second set of reels is generated, with matching outcomes more likely when many creatures of the same type are present.
- The reels produce lightning and fire attacks against the monster horde.
- Humphrey uses aerial dive attacks and Unstoppable Force to break the first armoured monsters. Sophie uses Eternal Moment to launch a rapid series of Wind Blades.
- Neil follows with **Cornucopia**, a long-duration support effect that provides mana and stamina recovery and adapts boons to each ally's needs.
- The team receives different enhancements: Clive and Belinda gain stronger staff/wand damage, Humphrey gets reduced special-attack costs, Sophie gains stronger passive damage, Neil receives cooldown reductions and familiars also receive benefits.
- The monsters press around the platform. Humphrey and Sophie hold the flanks, Neil's Chrysalis Golem anchors the front, and Stash in hydra form protects the rear.
- Clive's Rune Mantle triggers varied effects whenever allies are attacked, while Mantle of Retribution returns damage to attackers.
- Jason uses Hegemony to apply unavoidable Sin to any enemy that attacks an ally inside his aura. The stacking Sin increases necrotic damage taken.
- Jason moves through the horde while keeping his aura concealed, applying afflictions and using Dread Salvation's hydra whip as a multi-target affliction-delivery weapon.
- The whip's five living heads seek targets independently and make poison effects more potent.
- The chapter establishes the team's initial defensive line but the horde continues to press in.

## New support and aura mechanics
**Reels of Fortune (Prosperity)**
- Bronze effect: a second set of reels makes matching creature types more likely when many of the same target are present.

**Cornucopia (Prosperity)**
- Bronze effect: provides long-duration boons that adapt to each ally's needs, in addition to strong mana and stamina recovery.

**Hegemony (Sin)**
- Bronze effect: attackers who strike allies inside the aura receive an unavoidable instance of Sin.

**Sin**
- Stacking curse that increases necrotic damage taken; additional instances have cumulative effect.

## Canon mechanics and world observations
- A large enemy wave can make random multi-target abilities more predictable when the population contains repeated creature types.
- Cornucopia can tailor different boons to different allies.
- Rune Mantle and Mantle of Retribution provide low-cost, repeated defensive value when many enemies attack.
- Hegemony turns incoming attacks into unavoidable Sin stacks.
- A familiar's multi-headed form can apply several effects in one sweeping attack.
- The chapter does not provide the full probability table for Reels of Fortune or the exact number of enemies in the wave.

## System-design implications — inference, not canon
- **Inference:** Random-effect abilities should account for population composition and show how target distribution affects outcome probabilities.
- **Inference:** Support effects should adapt to role and current state, with the adaptation logic inspectable.
- **Inference:** Defensive auras can create a feedback loop in which attacking the party increases the attackers' vulnerability.
- **Inference:** Combat simulations need wave pressure, flank management, resource recovery and persistent defensive effects.

## Open questions
1. What is the exact probability model for Reels of Fortune?
2. How long do Cornucopia's adaptive boons last?
3. What are the maximum stack and decay rules for Sin?
4. How many monsters are in the blood weaver's full horde?
