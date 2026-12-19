# LitRPG system-design guide — research synthesis

**Source type:** User-supplied secondary craft reference  
**Source title:** *Write a LitRPG: A Player-Friendly Guide to Creating Narrative Dungeon Crawls, Discovery Quests, Rescue Missions, and More*  
**Use classification:** Secondary design methodology. This is not HWFWM canon, not official LAW doctrine, and not scientific evidence.  
**Scope inspected:** Introductory framework and the System Design section, especially the System Bible, stats/resources, progression and economy material. The source's full 231-page text is not represented as completely reviewed here.

## Main design principles extracted

### 1. Treat the world model as an executable rule system
The guide argues that a fictional world's mechanics should have predictable consequences. A rule is not decorative: when it exists, the world must respond to it. For PROJECT-SYSTEM this translates into explicit state transitions, deterministic rule evaluation, traceable causes and consequences, and tests for invariants.

### 2. Maintain a structured System Bible
The guide recommends one reliable record for mechanics that affect risk, strategy and consequence. It separates:
- fixed laws: cooldown rules, base resource costs, rarity tiers, failure penalties and progression gates;
- scalable state: current attributes, evolving loadouts and faction reputation;
- system-specific world facts: interface terminology, zone rules and other contextual constraints.

PROJECT-SYSTEM already separates sources, claims, executable rules and world state. The next step is to connect those records through stable IDs and versioned schemas rather than create one unstructured encyclopedia.

### 3. Track only mechanics that change decisions
The guide cautions against both under-documenting and trying to pre-build an exhaustive encyclopedia. Prioritise rules that alter risk, strategy or consequences. Keep descriptive culture and background knowledge in linked records rather than forcing every detail into the executable ruleset.

### 4. Define mechanics in distinct categories
The source's proposed record areas include:
- character attributes and derived statistics;
- resources, regeneration and hard caps;
- classes, archetypes and advancement paths;
- skills, spells, prerequisites, costs, cooldowns and scaling;
- loot rarity, drop logic, attunement and durability;
- status effects, stacking, duration, cleansing and immunity;
- death, failure and recovery penalties;
- economy, crafting, scarcity and consumables;
- interface terminology and display rules;
- revision and patch history.

These categories are useful as a coverage checklist. They do not prescribe specific numerical values for PROJECT-SYSTEM or LAW Dungeon.

### 5. Prevent stat overlap and hidden power inflation
The guide recommends giving each primary stat a clear, independent function and explicitly tracking derived effects. If one attribute quietly improves damage, defence, movement and utility simultaneously, it can become a universal best choice and erase meaningful builds. Derived multipliers should be budgeted and tested, not left implicit.

### 6. Make resources create real pressure
Attributes describe potential capability; current resources determine what a character can still afford to do. Recovery rules shape pacing. Small pools with slow recovery create attrition; fast recovery supports aggression but still needs meaningful exposure or opportunity costs. Scarcity should not disappear merely because a scene needs a convenient win.

### 7. Tie progression to visible changed capability
A progression step should have a visible deficit, a meaningful price, and a later deployment that proves what changed. The reward should alter what decisions or tactics are possible, not merely increase a number. Build trade-offs should appear in actual encounters.

### 8. Preserve mechanical continuity through revisions
The guide treats system changes as changes with dependencies: a new item, stat gain or skill affects later encounters and earlier assumptions. Keep revision notes, identify dependent rules and tests, and check a change against earlier uses. Do not silently rewrite a rule to rescue a scene or simulation.

### 9. Make economy and loot affect the world
Loot and crafting should influence scarcity, markets, repair, access, reputation and choices. Rarity needs stable meaning. A reward that becomes common without an in-world cause should trigger an economy review.

### 10. Connect objectives to obstacles, escalation and payoff
The guide frames quests as structured chains rather than isolated reward prompts. For the world engine, quest state should emerge from goals, world events, resources, relationships and causal conditions. Objectives should have prerequisites, blockers, consequences and resolution states.

## Mapping into PROJECT-SYSTEM

| Guide concept | PROJECT-SYSTEM implementation direction |
|---|---|
| System Bible | Versioned claim graph + rule registry + state schemas |
| Fixed laws vs changing state | Separate rule definitions from simulation snapshots |
| Stat independence | Attribute-effect dependency map and balance tests |
| Resource pressure | Time-aware resource model with recovery and consumption events |
| Skill costs/cooldowns | Executable ability definitions with validation and event logs |
| Status effects | Stacking, duration, resistance, cleanse and immunity rules |
| Loot/economy | Provenance-aware drop rules, scarcity, crafting and market simulation |
| Progression loop | Deficit → effort/cost → reward → new capability → new decisions |
| Quest chains | Goal graph, prerequisites, blockers, causal triggers and consequences |
| Revision history | Versioned rules, migration notes, regression tests and deterministic replay |

## Implementation gates

1. Do not import the guide's sample numbers, classes or mechanics as game facts.
2. Every executable rule must be classified as verified LAW, explicitly approved original game design, or another permitted rule source under the repository's evidence policy.
3. A book-canon observation remains a source claim until independently reviewed and intentionally translated into game design.
4. A change to an executable rule must include affected-system tests and a migration/replay check.
5. A world event must record why it occurred, which rules fired, what state changed and which actors were affected.

## Research gaps

- The guide is a craft reference, not a benchmarked software-engineering study. Its recommendations need to be evaluated against PROJECT-SYSTEM's own test and simulation results.
- The complete guide has not yet been systematically reviewed chapter by chapter; the current synthesis focuses on the System Bible and selected design principles.
- Detailed implementation guidance on UI, NPCs, factions, encounters and series longevity should be extracted in later passes.
