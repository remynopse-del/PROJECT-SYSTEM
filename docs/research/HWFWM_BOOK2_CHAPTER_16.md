# He Who Fights with Monsters — Book 2, Chapter 16: Picking Out the Good Ones

**Evidence class:** book_canon  
**Source locator:** Book 2 EPUB, OPF spine positions 26–27, `text/part0019_split_000.html` and `text/part0019_split_001.html`. The first entry is a title fragment; the second contains the chapter text.  
**Source edition:** Gmail attachment in message `1a28efcec391aedf`, part `5`.  
**Review status:** Full logical chapter reviewed; both split spine entries retained.  
**Scope:** Paraphrased chapter observations; no raw chapter prose stored.

## Sophie begins practical monster hunting

- Sophie, Jason and Humphrey take multiple Adventure Society noticeboard jobs in the delta, using the work to assess Sophie's developing abilities and readiness.
- Sophie defeats a Wetland Tentacloid after being grabbed by several tentacles. She adapts by using attacks outside her usual human-opponent fighting style, including biting through a tentacle and physically dragging the creature from the water.
- The System awards Sophie iron spirit coins for the monster defeat and a completed notice quest. A coin reward appears as a physical bag of loot.
- Jason explains that the additional loot reward is a distinctive benefit of working with him; other party members do not automatically receive it for merely being present. The chapter does not fully explain the underlying rule.
- Sophie uses her healing ability after the fight, then continues to further encounters. The group treats the first day as an assessment and training opportunity rather than expecting immediate mastery.

## Sophie's ability: Equilibrium

The chapter displays the ability description:

- **Name:** Equilibrium
- **Essence:** Balance
- **Category:** Special ability
- **Cost and cooldown:** None
- **Current rank:** Iron 0, 00%
- **Effect:** Meditation gradually accumulates instances of **Integrity**, up to a threshold equal to the Recovery attribute plus one.
- **Integrity:** A holy, heal-over-time, mana-over-time and stamina-over-time effect. Each instance periodically restores a small amount of health, stamina and mana; multiple instances have cumulative effects.
- The instances drop off quickly when meditation stops.
- The chapter says repeated use advances the ability, but it does not quantify the exact advancement formula or the amount restored per tick.

## Training and environment

- Sophie struggles because the delta's mud, bogs, obstructions, water and hiding places differ from the stable footing of urban fights.
- Monsters are adapted to their own environments and use terrain and movement patterns that are unfamiliar to her.
- Their non-human forms make their intentions harder for Sophie to read. They also lack the hesitation and social mind-games she relies on against human opponents.
- Sophie must rediscover techniques from her earlier training that she had neglected while specialising in human combat.
- Jason and Sophie identify a shared training opportunity: both use a similar close-combat style, but Jason has more experience applying it against monsters.
- Jason explicitly allows Sophie to decide how far she wants to pursue adventuring and progression. Sophie chooses to see how far her new essence set can take her.

## Healing services and social change

- Jason is known by villagers because he has repeatedly used his abilities to cure disease and poison, although he distinguishes curing from healing physical injuries.
- The Healer's clergy have become more active and provide services without charging the local population, reducing reliance on Jason's occasional visits.
- This change disrupts the previous relationship between the church and noble families, who had enjoyed privileged access to healing services.
- The chapter notes wider institutional disruption after the expedition inquiry, including the revocation of Adventure Society membership for the entire Phael family, even a silver-ranker.

## Canon mechanics and world observations

- Quest completion and monster defeat can award spirit coins separately; the example includes a direct monster reward and a notice-completion reward.
- Loot allocation may depend on actual contribution and/or a special party-member effect. The chapter does not define a general group-loot formula.
- A special ability can have no mana cost and no cooldown while still requiring a specific activity (meditation) to build a temporary stackable effect.
- A stack threshold can be expressed in terms of an attribute: Integrity instances are capped at Recovery + 1.
- A stackable healing effect can restore several resources at once: health, stamina and mana.
- Ability use is associated with progression, but the chapter does not give a numerical use-to-experience conversion.
- Environmental adaptation is a significant factor in monster combat; human combat skill does not transfer perfectly.
- Healing institutions can change pricing and access policies, with wider social and political consequences.

## System-design implications — inference, not canon

- **Inference:** Ability definitions should support trigger conditions, costs, cooldowns, stack types, stack caps, tick effects, duration/decay and progression rules as separate fields.
- **Inference:** A stacking effect needs explicit rules for accumulation, cap, refresh, decay and per-stack contribution.
- **Inference:** Quest rewards and direct encounter rewards should be separate event types to avoid double-counting or confusing reward sources.
- **Inference:** Group reward allocation should be explicit and auditable; proximity or party membership alone should not imply contribution.
- **Inference:** Encounter difficulty should account for terrain familiarity, opponent morphology, behavioural predictability and the player's training history.
- **Inference:** NPC and player progression should support learning from practice, but advancement rates must be evidence-based rather than invented.
- **Inference:** Public services and institutional policies can reshape local economies, status hierarchies and faction relationships.

## Open questions

1. What exactly determines Jason's distinctive party loot benefit?
2. How much does each Integrity instance restore, and how frequently?
3. How does ability-use progression work, and does the rate vary by ability or rank?
4. How does the System judge contribution for party rewards?
5. What are the full rules for quest rewards, noticeboard contracts and direct monster rewards?
6. How do monster habitats affect monster generation, behaviour and difficulty?
