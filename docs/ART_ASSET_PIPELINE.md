# 2D Art, Animation and Map Production Pipeline

**Status:** first integration specification and asset QA utility. This is not a claim that external editors or AI models are embedded in the game.

## Goals

- Keep character identity, proportions, palette, silhouette, baseline and pivot stable across frames.
- Produce transparent, frame-aligned sprite sheets with explicit animation timing and direction.
- Keep pixel-art sampling crisp (nearest-neighbour; no accidental filtering).
- Make atlas imports reproducible and validate them before they enter the game.
- Separate map topology and collision from visual tile layers, props, lighting and decoration.
- Preserve the current deterministic map seed and fixed encounter rules; visual production must not change monster statistics or progression.

## Tools selected from the existing forks

| Tool | Use in this project | Integration boundary |
|---|---|---|
| [Sprite Pose Agent](https://github.com/remynopse-del/sprite-pose-agent) | Pose templates, editable joints, in-betweens, frame review and identity checks | Export PNG frames/sheet and pose metadata; review every frame before acceptance |
| [Game Assets Maker](https://github.com/remynopse-del/game-assets-maker) | Extract frames from permitted video references, remove background, align and trim | Keep frame offsets; use its Godot export workflow or the manifest format below |
| [Sprite Tools](https://github.com/remynopse-del/sprite-tools) | Sheet lint, slicing, deduplication, atlas packing, collision/pivot metadata, normal maps | Run QA before import; use nearest-neighbour pixel processing |
| [Pixelorama](https://github.com/remynopse-del/Pixelorama) | Hand cleanup, palette control, onion-skin review and final pixel-art edits | Authoritative manual art editor; confirm installed version compatibility before project integration |
| [TopdownStarter](https://github.com/remynopse-del/TopdownStarter) | Study room composition, 2D light/shadow placement, FSM and map examples | Reference only; do not transplant its game logic wholesale |
| [Godot 2D Top-Down Template](https://github.com/remynopse-del/godot-2d-topdown-template) | Study level/tilemap architecture, save/load and state boundaries | Godot 4.4+ template; README reports a 4.7.2 test, but cherry-pick only reviewed components |

The tools are separate projects, not runtime dependencies. Do not make the game require an editor or an AI service to load.

## Character animation workflow

1. Lock a character sheet specification: top-down camera, target canvas (start at 32x32 for small actors; use 64x64 for larger monsters), palette, outline, ground baseline and pivot.
2. Create or approve one canonical character reference. Record stable identity traits separately from pose/action descriptions.
3. Use Sprite Pose Agent to plan idle, walk (4 directions initially), attack, hurt and death. Preserve one skeleton/proportion guide per character.
4. Where a permitted video reference exists, use Game Assets Maker to extract frames and remove the background. Never use it to reproduce copyrighted game footage/assets.
5. Clean and align frames in Pixelorama. Use onion skinning; keep a shared canvas and ground pivot. Reject frames with silhouette breaks, extra limbs, missing equipment or identity drift.
6. Run Sprite Tools lint/dedupe/atlas/export. Keep 1-2 px gutters and transparent edge extrusion where the renderer requires it.
7. Run the local manifest validator below. Only accepted assets are added to the game's asset directory.
8. In Godot, import with nearest filtering, no lossy compression, and explicit SpriteFrames/AtlasTexture resources. Verify frame durations and pivot on device.

## Manifest QA

The companion script uses only Python's standard library and validates PNG dimensions, frame bounds, overlaps, stable frame size, pivots, FPS and optional per-frame durations.

```bash
python tools/asset_pipeline/validate_sprite_manifest.py path/to/manifest.json
```

Minimal manifest:

```json
{
  "schema_version": 1,
  "atlas": {
    "image": "mandrake.png",
    "width": 128,
    "height": 64,
    "filter": "nearest"
  },
  "animations": {
    "idle": {
      "fps": 6,
      "loop": true,
      "frames": [
        {"x": 0, "y": 0, "w": 32, "h": 32, "pivot": [16, 29]},
        {"x": 32, "y": 0, "w": 32, "h": 32, "pivot": [16, 29]}
      ]
    }
  }
}
```

Frame rectangles in one atlas must not overlap. Keep each animation's canvas and pivot consistent; use explicit offsets only when a deliberate animation requires them. The validator reports errors and exits non-zero, so it can be added to CI.

## Map and environment workflow

- **Topology layer:** room/corridor/wall/water data, collision and navigation. Keep it deterministic from the world seed.
- **Terrain layer:** floor, wall edges, corners, transitions, water and ground variation. Use autotile rules rather than hand-painting every boundary.
- **Prop layer:** mushrooms, crystals, roots, debris, lamps and interactables. Props have stable world coordinates and draw-order rules.
- **Lighting layer:** warm torch pools, cool bioluminescence, occlusion/shadows and a restrained cave vignette. Normal maps are optional and should be introduced only after the base sprite art reads clearly.
- **Encounter layer:** spawn/habitat placement uses ecology, room function and access routes; visual decoration must not change detection, damage or progression rules.
- **QA layer:** check every required point remains reachable, spawn/exit/resource cells remain valid, collision matches the visible tile, and identical seeds reproduce identical maps.

For the current Buried Grotto, retain the existing seeded map, resource coordinates, mandrake patrol and exit while the art pipeline is established. A later map pass can add authored room templates and connected corridors behind reachability tests; do not silently replace the current layout in this asset pass.

## Rights and provenance

Use original project assets or files whose licences permit the intended game use. Verify each asset's source licence and attribution before committing it. Do not train models on assets unless both licence and provenance permit training and derivative use. Core Keeper is a broad visual reference for mood, lighting, environmental richness, map readability and animation quality—not a source of copied sprites, tiles, maps, sounds or textures.

## Next implementation gate

- Add one original player sprite and one original mandrake sprite.
- Produce idle + 4-direction walk sheets, then attack/hurt.
- Validate both manifests and compare animation baselines at 1x pixel scale.
- Convert the Buried Grotto's current tile data into explicit visual terrain IDs without changing collision or seeded topology.
- Only then move the browser playtest renderer to imported atlases and mirror the resources in Godot.


## Reference study: Core Keeper + Dimraeth

This section records the user's explicit visual direction after inspecting the Core Keeper video sent to the project email and the public Dimraeth press material. Treat both as visual studies, not assets to extract or reproduce.

### Core Keeper — primary visual direction

The emailed file `AD _ Why 4 MILLION Players Are Obsessed With This Indie Masterpiece - CORE KEEPER.mp4` was retrieved from Gmail and inspected. It is a 30.45-second, portrait-format, compressed montage with advertising/watermark overlays, so it is useful for broad visual cues but not a clean source for precise frame tracing.

Carry these qualities into original Buried Grotto art:
- Strong, readable top-down tile composition with clear walkable ground, walls and resource silhouettes.
- Dense but organised environmental dressing: small stones, roots, plants, ore, machinery/ruins and props that make spaces feel inhabited.
- Warm orange/brown underground light against cool blue/green mineral and water accents.
- Distinct biomes and local palettes; use clusters and value contrast to make paths, hazards, resources and exits legible.
- Small looping ambient motion for foliage, water, flames, particles and environmental objects.
- Combat and gathering effects that are brief, high-contrast and readable at phone scale.

### Dimraeth — secondary reference for atmosphere and effects

Official references:
- [Dimraeth official website](https://dimraeth.com/)
- [Dimraeth official press kit](https://dimraeth.com/press/)
- [Dimraeth Steam page and screenshots](https://store.steampowered.com/app/2402680/Dimraeth/)
- [Mudtek character/art production devlog](https://www.youtube.com/watch?v=r9pYOkwoolg)

Use Dimraeth as a secondary study for:
- Layered foliage and strong foreground/background depth.
- Directional shafts of light, soft shadow pooling and selective bloom around magical sources.
- Dark-violet/cool-blue cavern palettes contrasted with vivid crystal and spell colours.
- Weighty attack arcs, elemental impacts, ground decals and distinct enemy silhouettes.
- Environmental storytelling through ancient structures, roots, ruins, paths, props and landmarks.
- Carefully composed pixel-art scenes where lighting directs the eye without obscuring navigation.

Dimraeth commonly presents a diagonal/isometric view, while Buried Grotto currently uses a top-down layout. Borrow its lighting, composition, material treatment and effects; do not change the game's camera projection just to imitate a reference. If an isometric experiment is ever considered, it must be a separately reviewed prototype because it affects tile geometry, occlusion, collision and pathfinding.

### Combined art direction for Buried Grotto

- **Base language:** Core Keeper-like readable top-down pixel environment, with original tile and prop designs.
- **Atmosphere:** Dimraeth-like depth, light shafts, shadow layering and selective magical glow, adapted to the existing camera.
- **Lighting hierarchy:** ambient cave fill < local lantern/torch pools < rare magical/crystal highlights. Keep player, hostile and interactable silhouettes readable in all three.
- **Palette:** earthy ochres and umbers for ordinary cave materials; restrained teal/blue for water and mineral light; rare saturated magenta/violet for unusual corruption or magic. Avoid making every object glow.
- **Animation:** short loops with stable pivots; weighted starts/stops; directional attack anticipation, impact and recovery; subtle environmental idle motion.
- **Maps:** readable paths first, then layered decoration. Use wall/ground edge transitions, clustered props, landmark rooms and distinct resource patches. Keep collision and navigation separate from decorative overlays.
- **Mobile performance:** cap simultaneous particles and lights, use pooled effects, prefer small sprite animations over expensive per-object shader effects, and provide a reduced-effects option.
- **Gameplay separation:** visuals never change enemy detection, damage, stats, drop rates, progression, or book-grounded descriptions.

### Asset-use boundary

The emailed Core Keeper video and Dimraeth public screenshots/videos are inspiration and analysis references only. Do not copy, rip, trace, republish, or ship their sprites, tiles, UI, maps, sound, animation frames, logos or other proprietary content. Make new assets with our own silhouettes, tile shapes, palettes, effects and layouts. Check the licence and provenance of any third-party tool or asset before using it in a shipped build.


## Full AI handoff

For the complete project history synthesis, art asset register, game/System constraints, map preservation rules, character and monster animation checklists, lighting guidance, and next milestones, read [AI_ART_ASSET_HANDOFF.md](AI_ART_ASSET_HANDOFF.md) before producing or integrating assets.
