# PROJECT SYSTEM — Full AI Handoff: Game, Art, Animation and World Rules

**Updated:** 2026-12-24  
**Project:** PROJECT SYSTEM  
**Repository:** https://github.com/remynopse-del/PROJECT-SYSTEM  
**Current art reference branch inspected:** `feature/scofox-visual-ui-pass`  
**Status:** Production handoff and asset register. This document records decisions and deliverables; it does not claim that hosted art has been imported into the game.

## 0. Mandatory first actions for any AI or developer

1. Read this document completely.
2. Read [ART_ASSET_PIPELINE.md](ART_ASSET_PIPELINE.md).
3. Inspect the current repository tree, README, project specification, current implementation branch, open issues/PRs and the latest test status before editing code.
4. Inspect the original starting-town map and every asset linked in the asset register below. Do not rely on filenames or prompts alone; visually inspect the actual images/GIFs.
5. Search the user's connected project context/Notion and the current conversation for newer decisions before making a change. This handoff is a synthesis of the conversation up to 2026-12-24, not permission to override newer instructions.
6. Work in small reviewable milestones. Preserve the current working state, use a feature branch, commit source and manifests, and report exactly what changed and what remains unverified.
7. The user works primarily on Android. Keep the game and workflows practical for Android, and provide a playable browser/Android test build after meaningful code changes where the repository/build pipeline supports it.

**Never claim** that a file was imported, tested, committed, or integrated unless you actually did it and can identify the commit/build/test result.

## 1. Project identity and player experience

PROJECT SYSTEM is a phone-first, 2D top-down RPG set on Earth at the beginning of a System integration. The world should feel like a recognisable modern world being disrupted by extraordinary systems, monsters and magic—not a fully mature generic fantasy world from the start.

The in-game System is an entity/interface, not a physical character:
- No body and no spoken voice in the preferred implementation.
- Communicates through on-screen speech bubbles; the player types replies.
- Has an apparent interest in the player, like the book System, but should not behave like a generic chat assistant.
- Keep its communications restrained and context-sensitive. Silence is intentional. Avoid constant notifications, repeated commentary and interruptions.

### World simulation and encounter design
- Hybrid encounter simulation: the world continues independently in the background; nearby activity receives higher simulation detail.
- NPCs and monsters have their own routines, goals, needs, locations, faction/ecology relationships and responses.
- Encounters may be random, but must also emerge from location, time, player actions/state, nearby activity, ecology, factions and causal events.
- The System may initiate or generate NPC, monster, social, environmental and quest encounters when appropriate.
- Preserve causality and established world state. Do not make encounters feel like disconnected random-table events.
- Progression and leveling should be slow and restrained, inspired by the pacing of the books.

## 2. Source authority and lore discipline

The user wants the System and world researched against *He Who Fights with Monsters* and LAW. Keep evidence categories distinct:
1. **Book canon:** directly verified in a book passage, with book/chapter/page when available.
2. **LAW rules:** directly verified in the user's LAW material. Do not claim LAW was edited unless an actual edit was made.
3. **Official secondary sources:** publisher/author/official sources, clearly labelled as such.
4. **Community material:** Reddit, wikis, videos and fan explanations; corroboration only, not canon.
5. **Inference:** plausible conclusion, explicitly marked.
6. **Original game implementation:** new mechanics created for PROJECT SYSTEM; never present these as book canon.

Do not silently invent canon details, ability names, rarity odds, progression caps, or System behaviour. The ESSENCE workflow and source notes in the Library are relevant research assets. Verify exact rules before implementing them. Keep spoiler level appropriate to the user's request. Summarise in original wording; do not reproduce long copyrighted passages.

Visuals may be inspired by broad qualities of other games/references, but do not rip, trace or ship their proprietary sprites, tiles, maps, UI, sounds or animations.

## 3. Locked visual direction

- Strict 2D orthographic top-down view. Do not change to isometric, dimetric, 3D or tilted projection unless the user explicitly approves a separate experiment.
- Pixel art with crisp clustered pixels, clear silhouettes, dark controlled outlines, consistent pixel scale and stable palette.
- Existing visual language: earthy olive/forest greens, warm browns and ochres, muted slate, restrained teal and rare violet magical accents.
- Modern early-integration Earth: practical clothing, ordinary objects and places transformed gradually by the System.
- Dense environmental detail is welcome only when walkable paths, exits, hazards, characters and interactables remain immediately readable at phone scale.
- Preserve character identity across every animation and variant: face/hair/clothing/equipment/body proportions/colour palette must not drift.
- The previously requested 48×48-like character proportions are a useful target for ordinary humanoid sprites. Do not resize existing source art destructively; measure and record actual dimensions before normalising.
- Use transparent backgrounds for standalone characters and FX where feasible.
- Use nearest-neighbour sampling and integer scaling. Avoid blur, half-pixel resampling and subpixel movement that causes shimmer.

## 4. Canonical town map — do not redesign

The Runway-hosted original starting-town map is the authoritative composition for the current town:
https://mcp.runwayml.com/s/748d7633-3b71-45a4-a0a6-0b3f012ada88?via=chatgpt&ref=QXhmfu55DU

Use it as the canonical first playable town. Preserve its streets, buildings, paths, trees, water, bridge, landmarks, relative positions and navigation layout. Do not substitute another map, rearrange major features, repaint it into a new composition, or silently change collision/navigation. Lighting studies are references/layers, not replacements for the canonical map.

Map layers should remain separate:
1. Topology/collision/navigation.
2. Base ground and terrain.
3. Ground details and decals.
4. Props/buildings.
5. Actors and gameplay entities with ground-contact sorting.
6. Foreground/occlusion (tree crowns, roof overhangs).
7. Weather, ambient FX and spell FX.
8. Lighting and shadows.
9. UI.

Visual overlays must not modify walkability, collision, spawn positions, resource locations, enemy stats, detection, damage, drops or progression.

## 5. Animation and import standards

Recent Runway animations were requested as 8-frame loops at 140 ms per frame. Treat that as a generation target, not verified final metadata; inspect actual frame count, dimensions, frame timing and loop behaviour.

For each animation record:
- Asset ID and source URL.
- Character/monster identity and variant.
- Animation name and direction.
- Frame count, frame dimensions and frame order.
- FPS or per-frame duration.
- Loop flag.
- Pivot/ground anchor and transparent padding.
- Event frame(s), especially attack contact/impact.
- Whether it is an overlay, actor sprite or tileset animation.
- Provenance/licence and QA status.

Rules:
- Keep one fixed canvas and stable ground pivot across frames.
- No camera movement or zoom.
- Preserve silhouette, outline, palette, anatomy and equipment.
- Attacks: anticipation → active/contact → follow-through → recovery. Gameplay hit events must be driven by game logic, not guessed from the animation.
- Locomotion: stable foot/root anchor; separate visual body bob from world movement.
- Spell effects: readable start, active window, impact/pulse and fade; keep damage area and timing in gameplay data.
- Separate sprite appearance from collision/hitboxes.
- Test on both light and dark backgrounds and over the actual map.
- Convert GIFs to PNG frames/sprite sheets if Godot's import/runtime pipeline requires it. Never simply assume an animated GIF is an ideal runtime sprite format.
- Keep originals immutable; create processed outputs in a separate generated/approved folder.
- Run the repository's manifest validator before importing. Use Sprite Tools for slicing, dedupe, atlas packing and QA; Pixelorama for manual pixel cleanup/onion-skin; Sprite Pose Agent for pose/frame review; Game Assets Maker for permitted extraction/background removal/alignment. These are workflow tools, not runtime dependencies.

## 6. Character production checklist

The existing batches include idle/walk GIFs, a party set and character-creation variants. Use them as references and preserve each character's identity. Do not replace a selected character with a generic new design.

For each playable character and important NPC, plan:
- Idle: down/up/left/right as needed.
- Walk: down/up/left/right.
- Run only if the game movement speed warrants a distinct cycle.
- Turn/start/stop transitions as polish.
- Basic weapon attack.
- Spell cast/channel/ranged attack.
- Hit reaction.
- Dodge/roll/block.
- Death/defeat.
- Interaction/gather/pickup.
- Special ability and status overlays.

Character creation variants may vary hair colour/style, skin tone, body presentation, clothing and other non-sensitive appearance choices while maintaining the same base proportions and rig/anchor. Keep variant metadata separate from gameplay stats; do not infer stat bonuses from appearance.

## 7. Monster production checklist

For every monster, create a reusable identity sheet before multiplying animation variants:
- Canonical silhouette, palette, scale, anatomy, ground pivot and movement footprint.
- Idle, move, alert/notice, attack, hit reaction, ability, death/defeat.
- Optional sleep, feeding, patrol, flee, territorial display and environmental interactions when relevant to ecology.
- Variants should be deliberate (age, size, corruption, biome, colour) and remain recognisably the same species.
- Enemy behaviour and encounter rules must be implemented independently of the art. An animation must never create an attack, hit or stat change by itself.

Current new monster concepts: corrupted forest wolf, mandrake root-creature, toxic marsh slime and skeletal scavenger. The generated wolf bite, mandrake lash and slime hit-reaction extend this set.

## 8. Environment, weather and ambient motion

Create modular kits, not one-off painted maps:
- Ground: grass, dirt, stone, mud, water edges and transitions.
- Nature: trees, stumps, rocks, bushes, flowers, mushrooms, reeds, fallen logs.
- Architecture: walls, roofs, windows, doors, fences, bridges, furniture and signs.
- Props: chests, harvest nodes, lamps, shrines, crafting stations, portals and traps.
- Foreground: canopy, roof overhangs, tall grass and hanging vines.
- Animated details: water, waterfalls, torches, runes, plants, smoke, signs and machinery.
- Weather: rain, puddle ripples, wind, drifting leaves, mist, fireflies and ambient particles.

Place animation assets contextually on the existing town map. Avoid placing every effect everywhere. Ambient motion should be subtle and low-cost on Android.

## 9. Lighting direction and implementation

Three broad town lighting states:
- Morning: cool/neutral daylight, gentle shadows, clear navigation.
- Afternoon: warm sunlight, longer soft shadows, warm windows and readable paths.
- Night: cool blue ambient fill, warm amber lantern/window pools, soft occlusion shadows and rare teal System glow.

The night study is here:
https://mcp.runwayml.com/s/b0437b76-3e6b-4834-a24f-1beef175a462?via=chatgpt&ref=QXhmfu55DU

The three-state lighting study is here:
https://mcp.runwayml.com/s/6cd7ddbd-5659-424d-ba38-a62bbe70ed42?via=chatgpt&ref=QXhmfu55DU

Implementation guidance:
- Lighting is a separate layer/system, not baked destructively into the map.
- Use restrained 2D lights, shadow occluders and selective glow; keep path and actor readability above atmosphere.
- Spell light should be brief and local; persistent runes should be rare.
- Pool particles, cap simultaneous lights, avoid expensive per-object shaders, and provide a reduced-effects option for Android.
- Test readability and performance on the actual target phone.

## 10. Current asset register

All links below are public Runway share links created for this project. They expose the generation and prompt to anyone holding the link. The links are the source of the actual binaries; the ZIP handoff packs may contain URL shortcuts rather than copies of those binaries.

### Canonical map and previous environment set
- Starting town map: https://mcp.runwayml.com/s/748d7633-3b71-45a4-a0a6-0b3f012ada88?via=chatgpt&ref=QXhmfu55DU
- Grass and flowers: https://mcp.runwayml.com/s/236dc5dd-fd09-4121-8e81-381d85c0e4c4?via=chatgpt&ref=QXhmfu55DU
- Wildlife: https://mcp.runwayml.com/s/f091734e-8dc8-45e6-ba6a-f6f5958e78e1?via=chatgpt&ref=QXhmfu55DU
- Ambient effects (water ripple/smoke/sign/lantern/rune accents): https://mcp.runwayml.com/s/e6b489be-0c1e-4f9d-94cd-dbb9f0d230a0?via=chatgpt&ref=QXhmfu55DU
- Previous town environment sprite atlas: https://mcp.runwayml.com/s/6264c28f-1306-4038-820e-631c872f3af8?via=chatgpt&ref=QXhmfu55DU

### First expansion batch — monsters, character and spells
- Corrupted wolf idle: https://mcp.runwayml.com/s/f92865e8-e34f-4d20-89aa-e8e121dd3266?via=chatgpt&ref=QXhmfu55DU
- Mandrake idle: https://mcp.runwayml.com/s/69461ec2-eeae-4ffa-8451-fcccfdef95ec?via=chatgpt&ref=QXhmfu55DU
- Toxic slime idle: https://mcp.runwayml.com/s/946ad867-9df5-46c5-8cd7-5e2556844c3b?via=chatgpt&ref=QXhmfu55DU
- Skeletal scavenger idle: https://mcp.runwayml.com/s/30cb6667-10c8-4309-88f3-ec2ca6b38b9a?via=chatgpt&ref=QXhmfu55DU
- Forest monster attack tell: https://mcp.runwayml.com/s/9f8ef79b-3f4a-4637-b855-0ea8b791d203?via=chatgpt&ref=QXhmfu55DU
- Adventurer combat idle: https://mcp.runwayml.com/s/1d6221b5-ac75-4595-945c-c71d4d2f4daf?via=chatgpt&ref=QXhmfu55DU
- Adventurer walk: https://mcp.runwayml.com/s/e9ecb993-2869-40fa-9fed-3043cd5e8e90?via=chatgpt&ref=QXhmfu55DU
- Runic core spell: https://mcp.runwayml.com/s/4881336e-e531-459a-a781-6a94d2b94dd9?via=chatgpt&ref=QXhmfu55DU
- Fire burst: https://mcp.runwayml.com/s/c1e2daef-36b4-44ad-a38d-0928e01fd15f?via=chatgpt&ref=QXhmfu55DU
- Frost ring: https://mcp.runwayml.com/s/dc36d088-a0d4-4b44-a9ea-0eb94de8b87a?via=chatgpt&ref=QXhmfu55DU
- Lightning arc: https://mcp.runwayml.com/s/3ca40f69-36d0-4dc9-b06b-194e59c68ac6?via=chatgpt&ref=QXhmfu55DU
- Healing sigil: https://mcp.runwayml.com/s/257a10fe-112c-4a34-bd8b-46b7f6cd2024?via=chatgpt&ref=QXhmfu55DU
- Town lighting triptych: https://mcp.runwayml.com/s/6cd7ddbd-5659-424d-ba38-a62bbe70ed42?via=chatgpt&ref=QXhmfu55DU

### Second expansion batch — attack, cast, weather and lighting
- Wolf bite attack: https://mcp.runwayml.com/s/e34ab456-115d-46ea-aea7-e868939c9d09?via=chatgpt&ref=QXhmfu55DU
- Mandrake root lash: https://mcp.runwayml.com/s/52b90946-c141-404d-b3e8-45054cac915b?via=chatgpt&ref=QXhmfu55DU
- Slime hit reaction: https://mcp.runwayml.com/s/7b1f6749-a890-4af2-b54e-78cf0c092d8f?via=chatgpt&ref=QXhmfu55DU
- Adventurer sword attack: https://mcp.runwayml.com/s/b6c62760-5ef3-4a33-9996-f0dc8cf903ac?via=chatgpt&ref=QXhmfu55DU
- Adventurer spell cast: https://mcp.runwayml.com/s/31e46d7d-3b7e-4db7-bf6e-157e1ec93799?via=chatgpt&ref=QXhmfu55DU
- Weather and fireflies atlas: https://mcp.runwayml.com/s/ec82d6dc-211e-46bf-94c5-f006b33b5321?via=chatgpt&ref=QXhmfu55DU
- Town night-lighting study: https://mcp.runwayml.com/s/b0437b76-3e6b-4834-a24f-1beef175a462?via=chatgpt&ref=QXhmfu55DU

### Existing local project art batches in Library
The following archives/images were found in the user's Library and should be reviewed and reused when relevant:
- `PROJECT_SYSTEM_Batch01_IdleWalk_GIFs.zip`
- `PROJECT_SYSTEM_Batch02_Character_Variants.zip`
- `PROJECT_SYSTEM_Gameplay_Implementation_Kit_v0.7.0.zip` (previously located/materialized)
- `Fantasy RPG Character Roster.gif`
- `Pixel Adventurers Walking Animation.gif`
- `Nine-Frame Fantasy RPG Party Animation.gif`
- `Pixel RPG Character Sprite Sheet.png`
- `Fantasy RPG Character Sprite Sheet.png`
- `Fantasy RPG Pixel Art Sprite Atlas.png`
- `Fantasy RPG Magic Effects Sprite Atlas.png`
- `Pixel RPG Hero and Ability Atlas.png`
- `Pixel Art Magic Ability Showcase.png`
- `Fantasy Character Sprite Selection Sheet.png`
- `Pixel-Art Fantasy RPG Character Sheet.png`

Some historical monster batches were not present in the Library search at the time of the earlier packaging pass. Search again before concluding they are unavailable. Do not claim that they are included in any package unless verified.

## 11. Current packaging / handoff state

Previous package:
- `PROJECT_SYSTEM_Starting_Town_Environment_Animation_Pack.zip` — contains the verified prior art archives/reference sheets/implementation kit and shortcuts to Runway-hosted map/GIFs. It was verified as a valid ZIP. The hosted map/GIF binaries were not embedded.
- `PROJECT_SYSTEM_Expansion_Art_Pack.zip` — link-and-document bundle for the first expansion batch; 20 entries, ZIP integrity verified. It contains links/shortcuts and instructions, not duplicate hosted binaries.

This handoff file is the current consolidated instruction source. Newer packs should include a manifest, README, and URL shortcuts. Be explicit about what is embedded vs externally hosted.

## 12. Required next milestones

**Milestone A — asset audit**
- Download each hosted asset using the supported source route where possible.
- Inspect actual visual results, dimensions, transparency, frame count, timing, loop seams and pivots.
- Compare character/monster identity and palette to the reference sheets.
- Identify bad frames, unintended text, inconsistent scale, opaque backgrounds and atlas overlaps.
- Record PASS / NEEDS CLEANUP / REJECT with reasons.

**Milestone B — frame processing**
- Extract GIF frames to PNG.
- Align canvases and pivots without stretching.
- Slice multi-effect atlases into individual elements.
- Produce sprite sheets and Godot SpriteFrames resources.
- Write manifest metadata and run the repository validator.
- Preserve source files and create processed derivatives separately.

**Milestone C — Godot integration**
- Add one character, one monster and one spell as a vertical slice.
- Import with nearest filtering and lossless settings.
- Confirm animation timing and draw order.
- Keep collision/hitboxes and gameplay events in code/data.
- Add lighting as a separate layer; test day/night and effects on Android.
- Provide a playable browser and Android build where feasible.

**Milestone D — full art coverage**
- Expand four-direction character/monster sets.
- Add idle/move/attack/hurt/death/ability cycles for the roster.
- Complete town props, terrain transitions, water, weather, flora, fauna and ambient lighting.
- Build biome-specific modular kits and consistent palette sheets.

## 13. Completion reporting format

Every AI handoff/update must state:
- What sources and repository branches were inspected.
- Which assets were actually opened/visually reviewed.
- Which files were created/changed and their exact paths.
- Which links are public external sources vs embedded files.
- Which QA checks were run and passed/failed.
- Which commits, PRs and builds exist.
- Known gaps and the next concrete task.

**Never silently replace the canonical map, change the camera, change game rules for visual convenience, or present generated concept art as production-ready without QA.**
