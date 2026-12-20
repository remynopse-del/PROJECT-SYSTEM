# He Who Fights with Monsters — Book 3, Chapter 30: The Second-Best Iron Ranker

**Evidence class:** book_canon  
**Source locator:** Book 3 EPUB, OPF spine positions 54–55, `text/part0033_split_000.html` and `text/part0033_split_001.html`.  
**Source edition:** Gmail attachment in message `1a28efcec391aedf`, part `1`.  
**Review status:** Full logical chapter reviewed; split locators retained.  
**Scope:** Paraphrase only; no raw chapter prose stored.

## The three-team battle
- Humphrey begins with an aerial dive attack, amplified by Clive's runes and Neil's buffs. The strike badly damages Hudson, Beth's defender.
- Jason uses stealth to enter Claire's mana shield from inside its protected sphere. The shield blocks attacks from outside but does not prevent an attack that originates inside.
- Jason releases his leech familiar over Claire and Hannah, overwhelming the two ranged specialists with afflictions.
- Phoebe and Sophie engage in a mobile close-combat duel. Sophie uses speed and active defence while Jason applies afflictions to weaken Phoebe.
- Beth protects several teammates inside a lotus shell. The shell prevents outside attacks from harming those within, but it also prevents them from attacking outward.
- Humphrey's team switches targets while the lotus shell is active, focusing on Rick's team.
- Neil's shields are short-lived and can absorb only one attack, so timing is essential. One shield produces a burst effect when it intercepts an attack; another restores the protected ally's mana according to damage prevented.
- Humphrey accepts openings to maintain pressure, trusting Neil's shields and healing while Clive's retributive effects punish attackers.
- Clive uses **Exchange Your Fates** to swap Humphrey with Dustin as Dustin charges toward the support line. Humphrey then falls from the sky and delivers a devastating attack.
- When Beth's lotus shell expires, she attacks the clustered team with thorny vines and spores. Neil creates a healing fountain while Clive creates a zone that reflects damage to its source.
- The team pushes through the thorn field under continuous healing. Reflected damage overwhelms Beth, after which the remaining opponents are defeated.

## Canon mechanics and world observations
- Mana shields are spatially bounded and do not prevent attacks originating inside the protected sphere.
- A protective shell can provide temporary invulnerability but also isolate its occupants from the outside battle.
- Short-duration shields require timing and can absorb only a limited number of attacks.
- Healing-over-time and damage reflection can be combined with controlled exposure to defeat an area effect.
- A fate-exchange spell can reposition combatants and turn an aerial attacker into a falling strike.
- Area afflictions can repeatedly attempt application; successful resistance produces a **Resistant** status instance.
- The chapter does not provide exact numerical formulas for the shields, lotus shell or damage reflection.

## System-design implications — inference, not canon
- **Inference:** Defensive effects need explicit geometry, duration, mana cost, interaction rules and inside/outside targeting.
- **Inference:** Team tactics should switch targets when an opponent becomes isolated or protected.
- **Inference:** Healing, damage reflection and area control should be composable effects with deterministic resolution order.
- **Inference:** A simulation should evaluate timing and resource efficiency, not merely ability activation.

## Open questions
1. What is the exact radius and duration of the mana shield?
2. How does the lotus shell end, and can it be disrupted from within?
3. What are the formulas for Neil's shield and mana restoration effects?
4. Does Eye of Karma reflect all damage types or only direct attacks?
