# He Who Fights with Monsters — Book 3, Chapter 8: Getting Stoned

**Evidence class:** book_canon  
**Source locator:** Book 3 EPUB, OPF spine position 12, `text/part0011.html`.  
**Source edition:** Gmail attachment in message `1a28efcec391aedf`, part `1`.  
**Review status:** Full chapter reviewed.  
**Scope:** Paraphrase only; no raw chapter prose stored.

## Awakening stones and Sophie's abilities
Sophie uses five awakening stones to develop her Mystic and Balance abilities:

- **Sight Beyond Sight (Mystic):** free perception ability that allows the user to perceive auras.
- **Immortal Fist (Mystic):** free special ability. Unarmed attacks deal resonating-force damage, highly effective against physical defences. The user takes no damage from striking objects and can negate all damage from attacks actively intercepted, except when an attack is too powerful or higher-ranked.
- **Radiant Fist (Mystic):** free special ability. Unarmed attacks deal disruptive-force damage, effective against magical defences and incorporeal targets. Unarmed attacks do not trigger retaliation effects. Actively intercepted attacks have their non-damage effects negated.
- **Cloud Step (Balance):** movement special ability with low mana/stamina cost and a 20-second cooldown. The user can step on air as if it were solid ground and becomes briefly intangible. It can be used during cooldown at an extreme mana cost; in mist, fog or cloud it has no cooldown.
- **Mirage Step (Mystic):** movement/dimensional/illusion special ability with low mana/stamina cost and a 40-second cooldown. It moves the user instantaneously along a path to a nearby location, leaving an afterimage.

The chapter notes that Sophie now has a strongly defensive, mobility-based ability set. Unlike a passive tank who withstands repeated attacks, she is an active defender who avoids or intercepts attacks and can be vulnerable to sustained barrages if she cannot reposition.

## Ability interactions and testing
- Jason tests Immortal Fist by striking Sophie with a weapon. She can intercept physical damage without injury.
- A special attack can still apply a non-damage affliction even when the damage is negated.
- When Radiant Fist is active, it can also prevent the non-damage effect of the same attack.
- Jason's weapon Dread Salvation has a triggered effect that can be negated when the target prevents the relevant affliction effect.
- Cloud Step's brief intangibility is tested with small projectiles and the ritual-room floor. The user can pass partly into solid material during the effect, then be pushed out when the effect ends.
- The team identifies possible wall-crossing uses but recognises the danger of being trapped in solid material.
- Repeated use of Cloud Step during cooldown is possible at extreme mana cost, spreading strain across the body rather than waiting for recovery.
- Sophie experiences a low-mana headache after extended practice and takes a break.

## Canon mechanics and world observations
- Cooldowns represent recovery time after using an ability. Repeated use of the same magic can over-stress the body.
- Some abilities can bypass cooldowns by spending large amounts of mana, spreading the strain across the body.
- Damage negation and secondary-effect negation are separate; one ability may block the damage while another blocks the status effect.
- A defensive specialist can be built around active interception and mobility rather than passive durability.
- An ability's interaction with terrain can create unusual movement options and risks.
- The chapter does not provide exact intangibility duration, teleport range or full effect formulas.

## System-design implications — inference, not canon
- **Inference:** Combat resolution must process damage and secondary effects separately, with explicit triggers for weapon effects.
- **Inference:** Cooldowns should model recovery/strain, with an explicit resource-overdraw path if an ability can be forced early.
- **Inference:** Intangibility and collision should have a deterministic re-materialisation rule to avoid trapping a character inside solid geometry.
- **Inference:** Defensive roles should distinguish passive mitigation, active interception, evasion, mobility and counterattacks.
- **Inference:** Ability testing should be incremental, controlled and supervised; a successful test does not establish safety under all conditions.

## Open questions
1. What are the exact duration and range of Cloud Step and Mirage Step?
2. What is the exact mana cost for using Cloud Step during cooldown?
3. How does Radiant Fist determine which retaliation effects it suppresses?
4. What is the full trigger logic for Dread Salvation?
5. How do all five Mystic abilities progress with use?
