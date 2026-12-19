# HWFWM Book One — Chapter 29 research notes

**Source:** *He Who Fights with Monsters*, Book One, Chapter 29, “That’s What Adventurers Do”, Gmail-retrieved EPUB.
**Classification:** `book_canon` observations.
**Coverage:** Chapter 29 only; not a complete volume review.
**Handling:** Paraphrased research notes, no raw chapter text.

## Explicit observations

- The Sanguine Horror familiar attacks through many small leeches that can reach soft tissue between a shab's armour plates. This allows it to apply several afflictions rapidly.
- The familiar's leech toxin has an explicit interaction with bleeding: when bleeding is negated, one stored toxin instance can reapply it. Additional toxin instances can accumulate.
- Necrotoxin is a separate stacking affliction that causes ongoing necrotic damage until cleansed; additional instances increase the cumulative effect.
- The chapter illustrates a distinction between applying a condition and maintaining it: healing can remove bleeding, while a linked toxin can renew the condition and consume further healing.
- Shab mobility changes with the environment. In open space it can move laterally to keep its pincers and mouth facing a target, making a joint attack harder than in the confined tunnel.
- Jason deliberately allows a pincer to seize his empty-handed arm, creating a stable opening for a knife attack against the pincer joint. The tactic carries real injury risk.
- Feast of Blood drains a limited amount of health and stamina from a living target only when the target has bleeding wounds or the Bleeding affliction. It differs from Blood Harvest, which is used on residual life force after death.
- Quest completion follows the defeat of the required shabs. The reward is a named accessory and iron-rank spirit coins.
- A monster's loot eligibility is not solely determined by the kill: the interface rejects looting a corpse killed by another person until that person grants permission.
- An iron-rank monster core can be directly absorbed to advance essence abilities, but Jason chooses to seek advice before using it.
- A valuable water essence is given to the local guard who protected the village. The guard intends to preserve it for a grandchild, showing that essences also have social and intergenerational value.
- The guard explains that essence absorption should wait until physical maturity, usually around sixteen or seventeen, with individual variation; this is presented as local knowledge rather than a precise universal test.

## Limits

- The affliction interactions belong to the described familiar and abilities; do not generalise their stacking or cleansing rules.
- The chapter gives no universal loot-ownership law, exact essence market valuation, or complete age-readiness procedure.
- The reward quantities are a single quest outcome, not a reward formula.

## Design opportunities (separate game-design proposals)

- Use typed status-effect definitions with stacking policies, refresh rules, cleansing interactions and explicit trigger dependencies.
- Model familiar attacks as multiple effect applications with target anatomy and armour gaps.
- Distinguish living-target drain from post-death harvesting by target state and ability requirements.
- Make corpse loot permissions and ownership explicit, auditable world state.
- Treat rare essences as social assets that can be inherited, reserved, gifted or contested, while keeping those behaviours as original game design.

All implementation proposals remain `game_design`, not LAW rules.
