# Buried Grotto — small browser playtest

This is the first expanded playable slice in PROJECT-SYSTEM. It is deliberately limited to a **40 × 28 tile** underground map so movement, visibility, combat and UI can be tuned before the world grows.

## Open the playtest

[Open the browser playtest](https://raw.githack.com/remynopse-del/PROJECT-SYSTEM/feature/buried-grotto-small-playtest/playtest/buried-grotto/index.html)

The page is static and runs locally in the browser. Save data is kept in browser localStorage. No server, account, paid service or external asset is required.

## Controls

- Move: WASD or arrow keys; touch D-pad on phones.
- Collect nearby resources: E or Collect.
- Attack: Space or Attack (must be adjacent).
- Tactical encounter: Strike, Cinder Pulse, Defend or Flee.
- Save / Load: local browser save.
- Type into the Scofox box to send a reply.

## Gameplay rules in this prototype

- Exploration is real-time and combat is turn-based.
- Hostile detection uses line of sight and light; proximity alone does not trigger combat.
- An attack that starts combat is recorded and resolved once; the turn order starts after that opening action.
- Initiative and movement are deterministic for a fixed seed.
- The mandrake keeps its authored health, speed and perception values; no player-level scaling is applied.
- Resources, loot, statuses and ability cooldowns are stateful and saved.

## Source separation

**Book-grounded reference — HWFWM Book 1, Chapter 2:** the chapter research record describes a carnivorous mandrake emerging from the ground, disorienting its target with spores, and attacking with a vine-like appendage. The prototype's creature description and behaviour are an adaptation of those observed traits. This is not a reproduction of the book encounter or a claim that the prototype's numerical stats are canon.

**PROJECT-SYSTEM original mechanics:** the 40 × 28 layout, tile palette, map seed, encounter numbers, turn order, resource placements, prototype loot quantities, and Cinder Pulse ability are original implementation choices. Cinder Pulse is not presented as a canonical HWFWM ability.

**Visual direction:** original pixel-art shapes and lighting guided by the user-provided Core Keeper gameplay video emailed on 22 December 2026. The implementation uses warm orange-brown cave earth, chunky readable tile shapes, deep cave shadows, local torchlight pools, cyan/green crystal glow, high-contrast character silhouettes and drifting ambient motes. These are broad visual cues only; every shape is drawn originally in the browser and no Core Keeper assets are included.

**Scofox:** text-only, no avatar and no voice. Dialogue in this first browser slice is scripted locally; it is not yet connected to the remote Scofox model or knowledge store.

## Tests

From this directory:

```bash
npm test
node --check core.js
node --check game.js
```

The tests cover map bounds, proximity-not-detection, line-of-sight blocking, encounter transitions, exactly-once opening actions, fixed enemy threat, resource collection, ability costs/cooldowns, and save restoration.

## Known prototype limits

- One hostile and one expanded map; no procedural multi-room expansion yet.
- Browser gameplay core is a client-side vertical-slice implementation; it is not yet wired to the Python event journal or the LAW rules adapter.
- Scofox replies are scripted.
- No Android APK is produced by this browser-only milestone.
- Visuals are canvas-drawn placeholder pixel art, not a final sprite atlas.
