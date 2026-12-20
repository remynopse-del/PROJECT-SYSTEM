# He Who Fights with Monsters — Book 3 System Mechanics Index (Provisional)

**Evidence class:** Book canon unless a section is explicitly labelled inference or unknown.  
**Coverage:** Book 3, Chapters 1–69 and Epilogues 1–8.  
**Review state:** First-pass sequential chapter and epilogue coverage complete; cross-chapter reconciliation is underway.  
**Source policy:** Paraphrase and source locators only. No raw chapter text is stored.

## 1. Progression and rank

### Observed
- Characters advance through ranks, with bronze rank representing a substantial change in physical and magical capability.
- Rank advancement increases aura potency and resistance to lower-rank effects, and may change the body and how attributes are used.
- Attributes, essences and abilities are related but not identical progression dimensions.
- Some abilities reach a rank cap until linked attributes reach the required rank.
- Progression can be accelerated through real encounters, deliberate training and consolidation.
- A racial gift can evolve beyond a previous form and replace earlier effects rather than simply adding to them.
- Temporary power sources such as spirit coins can allow a lower-rank user to operate at higher rank for a limited time, with severe resource cost or backlash.

### Important examples
- Jason's Midnight Eyes reaches bronze rank and gains Sense Magic; it then cannot advance until his attributes meet the next threshold. (Ch. 15)
- Clive reaches bronze rank after his Karmic abilities and Power attribute advance. (Ch. 38)
- Jason and Neil cross into bronze rank after the prison and Reaper-sword events. (Ch. 45)
- Sophie and Belinda reach bronze rank during the long astral-space training period. (Ch. 54)
- Humphrey's Attack of the Mirage Dragon evolves into Hero's Sacrifice, replacing the earlier effects. (Ch. 68)

### Inference for implementation
Represent progression as a versioned state transition over attributes, essences, abilities, aura, body, equipment and recovery state. Do not treat a rank label as a single numeric multiplier.

## 2. Essences, awakening stones and abilities

### Observed
- Essences determine a character's broad capability profile. Awakening stones can grant unusual or rare ability combinations.
- Ability categories include spells, special abilities, conjurations, racial gifts and growth-item effects.
- Ability effects can vary by rank and may change category or subtype as they evolve.
- Ability copying, cooldown resets, spell variants, rituals and multi-target effects have distinct rules.
- A skill book can provide a starting technique or theory but does not automatically grant practical mastery.

### Implementation caution
Book 3 does not provide a universal complete formula for essence selection, ability generation, rank scaling or all cooldown rules. Do not invent missing numerical thresholds.

## 3. Mana, magical density and magical saturation

### Observed
- **Magical density** is the strength or concentration of local magic. It influences the strength/rank of monsters that can exist, the power of magic items and rituals, and the stability of astral structures.
- **Magical saturation** is the amount of magic available in the environment. Higher saturation increases the frequency of magical manifestations and the appearance of monsters, essences and awakening stones.
- The two are distinct variables, not synonyms. (Ch. 43)
- Mana condensers and mana lamps can artificially raise local magical density for high-rank rituals. (Ch. 23, 64)
- The Builder's astral tunnel increases magical density and disrupts the dimensional membrane. (Ch. 41, 53)
- The world has a normal cyclical monster surge that releases accumulated magic. The Builder's inter-world siphon delays that cycle. (Ch. 7, Epilogue 8)

### Implementation caution
Keep density and saturation as separate world-state fields. Do not use one scalar to represent both monster rank and encounter frequency.

## 4. Aura, soul and identity

### Observed
- Aura is described as an outward projection of the soul. Its signature can be sensed, suppressed, concealed, projected and altered.
- Aura control can be trained and refined.
- A soul can remain intact when the body is badly damaged or destroyed.
- Soul trauma and soul scars are distinct from physical injuries.
- Soul-projection and damage-echo rituals can inspect different aspects of a person's state.
- Jason's Spirit Warrior title grants greater aura suppression and resistance, and allows a soul attack after fully suppressing a target's aura. (Ch. 21)
- Jason's Defiant racial ability removes certain rank-disparity resistance and suppression effects; it does not erase the inherent power difference between ranks. (Ch. 21)
- A familiar or external entity can attack a soul, but the exact rules are not fully described.

### Implementation caution
Keep body, memory, identity, aura, soul integrity and runtime vessel as separate conceptual layers. This is a fictional rule system, not evidence that real software has a soul.

## 5. Builder star seeds and consent

### Observed
- A star seed transforms the host's body and acts as a conduit for the Builder's power.
- The Builder cannot simply seize an intact soul by force; the seed's process uses pain and psychological pressure to make the host surrender access to the soul. (Ch. 18–19, 22)
- A person can reject the seed, with the help of an ally or familiar. Rejection can leave severe physical and psychological consequences. (Ch. 19–23)
- The Builder cult recruits through both coercion and voluntary acceptance, including promises of status, power and belonging. (Ch. 46, 54, 57)
- Converted clergy can have their original essence abilities removed and their bodies rebuilt around magical circuits and clockwork cores. (Ch. 61)

### Implementation caution
Do not collapse coerced compliance, manipulated consent and informed voluntary choice into one state.

## 6. Familiars, summons and vessels

### Observed
- A familiar's identity or astral spirit is distinct from its physical vessel.
- Destroying a vessel does not always destroy the familiar, but star seeds may threaten the spirit itself. (Ch. 30)
- Summoned familiars and bonded familiars have different awareness and connection rules.
- Shade can split into multiple bodies, scout remotely, coordinate other familiars and later gain dimensional storage. (Ch. 1, 5, 47)
- Colin evolves into a Sanguine Horror with a leech hive mind and biomass-based healing. (Ch. 25)
- Familiar bodies can be resummoned with rank-appropriate rituals and materials.
- The Builder can use mortal vessels, discard them and repurpose a discarded vessel as an energy ghoul or vampire. (Ch. 57, 61–62, Epilogue 1)

### Implementation caution
Separate familiar identity, body instances, summoning contract, storage, sensory links, autonomy, destruction and reconstruction.

## 7. Combat and status effects

### Observed
- Combat effects include direct damage, afflictions, curses, diseases, poisons, holy effects, aura suppression, soul attacks, barriers, tethers, dimensional containment and execution effects.
- Some abilities stack; some refresh existing conditions; some convert cleansed conditions into offensive effects.
- Rank disparity can reduce the effectiveness of lower-rank attacks, but does not make every lower-rank tactic useless.
- Adaptation, damage-type switching, environmental effects and team coordination can overcome stronger opponents.
- Some effects can be cleansed; others are resistant to particular cleansing categories.
- The order of operations matters: application, resistance, stacking, cleansing, secondary effects and execute scaling can interact.

### Important examples
- Feast of Absolution converts cleansed conditions into Penance and Legacy of Sin. (Ch. 44, 49–50)
- Sin Eater converts resisted or cleansed afflictions into defensive stacks. (Ch. 44, 49–50)
- Karmic Warrior converts damage and healing into Good Karma and Bad Karma. (Ch. 59)
- Hero's Moment provides temporary over-rank power but causes a severe debilitation when it ends. (Ch. 59)
- Unexpected Allies disrupts coordination through illusion and position switching. (Ch. 40, 63)

### Implementation caution
Build an explicit status-effect engine with typed effects, stacking rules, resistance, cleansing categories, triggers, durations, cooldowns and execution order. Do not encode combat resolution in the visual layer.

## 8. Portals, astral spaces and dimensional infrastructure

### Observed
- Jason's Path of Shadows can teleport to visible shadows at iron rank and later sense and use nearby shadows without line of sight. A regional shadow gate requires a previously visited destination and has a significant cost and cooldown. (Ch. 29–30)
- The Reaper astral space has twelve towers around a city, with World Engineer constructs inside. (Ch. 36)
- The towers were originally part of an interdimensional transport system. The Order of the Reaper repurposed the system to use the constructs' power for portals. (Ch. 65)
- The Builder attempts to restore the original transport function to deploy World Engineers into physical worlds. (Ch. 64–66)
- The Builder's beacon establishes a remote dimensional location; a later astral bridge bypasses the existing portal's rank restrictions. (Ch. 53)
- The ring gate anchors the bridge and permits large-scale arrivals. (Ch. 55–56)
- The tower recalibration reverses the transport function and restores a safe portal route. (Ch. 65, 69)

### Implementation caution
Represent anchors, endpoints, rank restrictions, capacity, cooldowns, dimensional integrity, directionality, environmental interference and exit safety as separate fields.

## 9. Monsters, ecology and manifestations

### Observed
- Magical manifestations can produce creatures based on nearby material and infrastructure, such as wastewater elementals. (Ch. 6)
- High magical saturation increases the frequency of manifestations; density influences what rank of creature can exist. (Ch. 43)
- Flesh abominations adapt their bodies to attacks and contain former Reaper acolytes whose souls remain trapped. Defeating them releases the person. (Ch. 37)
- Blood weavers can build webs, create vampiric servants and coordinate minions through a hive-like control system. (Ch. 39–52)
- Energy ghouls attack souls and consume the magical matrix; consuming a soul can produce a more dangerous transformed entity. (Ch. 62, Epilogue 1)
- Vorger are intangible astral entities whose touch warps living flesh. (Ch. 44)
- Large-scale ecological change follows the removal of keystone organisms, such as the blood root vine. (Ch. 39)

### Implementation caution
Monster generation should use location, material, magic density, saturation, ecology, time, factions and causal history rather than random tables alone.

## 10. Items, inventory and portable bases

### Observed
- Cloud flasks store and deploy a cloud house, ship and other structures. Their functions consume resources and require maintenance. (Ch. 1–2, 5, 8)
- Growth items can evolve with their owner and may require rank-specific materials and rituals.
- Inventory capacity and dimensional-bag slots can expand with rank. (Ch. 47)
- The Orb of Ascension can raise a compatible bronze-rank epic or legendary item through a ritual. (Ch. 60)
- Equipment can have typed materials, resistance profiles, self-repair, healing effects and ability synergies.

### Implementation caution
Items need typed attributes, rank, rarity, provenance, compatibility, capacity, upkeep, transformation and repair rules.

## 11. Institutions and social systems

### Observed
- The Adventure Society performs reassessments, grants ranks, issues contracts, trains new adventurers and coordinates public protection.
- The Magic Society researches rituals, artefacts and advanced magic.
- Churches have distinct divine roles and political interests; the Purity church's pact with the Builder cult was not known to all clergy.
- The Order of the Reaper historically served as a check on tyrants and hunted the undead.
- Local communities can manage their own monster threats and share essences collectively.
- The story repeatedly distinguishes formal authority, informal power, reputation and actual capability.

### Implementation caution
A world model should represent factions, institutions, internal factions, obligations, laws, reputation, resources and trust separately.

## 12. Cosmology and world seeds

### Observed
- The Builder's fundamental role is to create seeds from which physical universes arise.
- A previous Builder was sanctioned for imprinting predetermined patterns into universe seeds.
- Two experimental universes contain worlds that echo one another; one is Jason's original world and the other is the magical world. (Epilogue 8)
- The World-Phoenix strengthened the dimensional membrane to protect the magical world.
- The current Builder uses a link between worlds to siphon magic, delay the monster surge and prepare a dimensional breach.
- The Reaper and World-Phoenix impose limits through a pact. (Epilogue 2, 8)

### Implementation caution
Treat this as fictional cosmology. Do not convert it into real physics or claim evidence for actual multiverse engineering.

## 13. Major unresolved mechanics

- Exact formulas for essence selection, attribute growth, ability scaling and rank thresholds.
- Complete star-seed extraction and rejection rules.
- Exact limits and costs of soul attacks and soul projection.
- Full portal and ring-gate capacity, range and failure conditions.
- Exact relationship between energy ghoul, energy vampire and soul vampire terminology.
- Full identity and restoration rules for a person whose memories and body are reused by a new entity.
- Exact operation of the World Engineer network and the recalibration device.
- The exact mechanism and timeline of the monster surge.
- Jason's fate after the World-Phoenix token is consumed.

## 14. Implementation boundary

This index is a research map, not an executable ruleset. Only rules with explicit, source-located evidence and a reviewed implementation specification may enter the LAW adapter or simulation. Unresolved mechanics remain non-executable and fail closed.
