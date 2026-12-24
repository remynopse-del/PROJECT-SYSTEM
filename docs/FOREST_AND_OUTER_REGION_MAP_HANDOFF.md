# PROJECT SYSTEM — Forest, Points of Interest & Outer Boundary Map Handoff

Status: five map concepts generated and publicly shared; visual/production QA and map assembly remain outstanding.
Branch: feature/scofox-visual-ui-pass

## NON-NEGOTIABLE: MATCH THE ORIGINAL STARTING-TOWN MAP
The original starting-town map is the primary and authoritative visual reference for every map created for this world. This is not merely a loose style inspiration. Every forest expansion, rocky region, cliff boundary, cave, pass, waterfall and future overworld map must look as though it belongs directly beside or around that exact map.

Canonical map:
- Task: `864139e8-4d8c-4e4d-ab5c-ddb44221b195`
- Reference: https://mcp.runwayml.com/s/748d7633-3b71-45a4-a0a6-0b3f012ada88?via=chatgpt&ref=QXhmfu55DU

Before generating or editing any map, inspect the canonical reference. Use it as the image/reference input whenever the image tool supports reference images. Do not rely on a written description alone.

Match and preserve:
- Exact straight-down orthographic 2D camera and map orientation; no isometric or perspective view.
- Pixel-art rendering language: pixel cluster size, edge treatment, outline weight, texture density, shading, contrast and level of detail.
- Palette relationships and colour balance, including vegetation greens, earth/wood browns, ground colours, water, rock and restrained supernatural accents.
- Relative scale and proportions of buildings, trees, paths, roads, water features and terrain details.
- Path/road widths, shapes, terrain transitions, tree-canopy treatment, shoreline treatment and how landmarks are drawn.
- Overall visual density, readability and game-map presentation.

Geographic continuity is equally important:
- New maps must be plausible adjoining expansions of the original town map, not unrelated maps with a similar genre.
- Continue roads, trails, rivers, streams, forest edges and terrain transitions from the actual map where their edges meet.
- Keep north/orientation, scale and landmark placement coherent. Do not invent contradictory geography at shared boundaries.
- Do not move, redraw, replace, or silently redesign the original town, its buildings, streets, paths, trees, water or landmarks.
- If an adjoining edge is not visible or cannot be inferred reliably, mark the connection as unresolved instead of inventing a false match.

If a generated concept differs visibly from the canonical map, classify it as a loose concept only or reject it; do not call it production-ready. Correct it using the original map as reference before proceeding. Consistency with the original takes priority over adding more POIs or visual spectacle.

## Scope
This batch expands outward from the existing starting town into a coherent, large top-down overworld:
1. Starting town and immediate dense woodland surroundings.
2. Four forest-region map concepts with distinct fantasy/post-apocalyptic points of interest.
3. A large outer rocky biome.
4. A massive enclosing cliff/escarpment ring around the wider playable basin.

## Canonical visual and design rules
- Earth at the beginning of System integration: modern infrastructure remains recognizable, but is abandoned/overgrown and beginning to interact with supernatural phenomena.
- Dense woodland: varied canopy sizes, undergrowth, fallen trunks, stream corridors, clearings and narrow trails.
- POIs should be distinct silhouettes with believable approach paths. Integrate restrained fantasy elements into contemporary Earth ruins.
- No labels, UI, watermarks, character sprites or decorative map legends in artwork.
- Preserve the original town map as canonical. New maps are surrounding-region concepts, not permission to overwrite or redesign the original.
- Keep maps compatible in visual scale. Record native dimensions; do not resize destructively.

## Points of interest across the forest regions
Use variety; do not duplicate every POI in every map:
- Overgrown roadside service station, rusted vehicles, abandoned motel.
- Collapsed radio mast, ranger/fire lookout tower.
- Emergency shelter, survivor camp, scavenger hideout.
- Half-buried pre-System research bunker and sealed hatch.
- Crashed utility transport reclaimed by roots.
- Abandoned road checkpoint and highway debris.
- Mossy standing-stone ring, runic gateway or shrine.
- Luminous fungal grove, subtle anomaly crater.
- Ruined manor/estate, sinkhole exposing concrete infrastructure.
- Ravine stream, marsh pond, narrow bridges and waterfall gorge.

## Outer terrain structure
The large-scale map should read as nested geographic zones:
Town -> dense forest -> mixed forest valleys/ravines -> rocky badlands and ridges -> massive enclosing cliffs/escarpments.
Cliffs form a natural, irregular boundary, not a flat rectangular wall. Include only a few traversable passes, switchbacks, cave mouths and a waterfall gorge. The terrain should imply a much larger world beyond the playable basin. The outer map must retain the original town's actual visual language and scale.

## Asset batch and verified public links

Four forest-region concepts:
- `0c4f7a8b-0c4b-413a-9520-b1a6f912310b` — service station, radio mast, standing stones, watchtower. [Open concept](https://mcp.runwayml.com/s/2e443196-2fe9-4ca6-8731-7588f4b47f22?via=chatgpt&ref=QXhmfu55DU)
- `7d0af3fb-7d82-46c5-9e1b-7f4861d6d9b6` — research bunker, crashed transport, anomaly shrine, survivor camp. [Open concept](https://mcp.runwayml.com/s/03e152ae-1954-4efa-873e-1efd03911d1e?via=chatgpt&ref=QXhmfu55DU)
- `e1a39cb6-f713-45a7-bfdf-db1e5c9d4cd0` — ruined estate, checkpoint, fungal grove, sinkhole. [Open concept](https://mcp.runwayml.com/s/819c1dac-f998-4bbf-a0a9-5f9c0a4dc65a?via=chatgpt&ref=QXhmfu55DU)
- `c77063a6-7729-48dc-9b28-10dbdaaf5ea1` — fire lookout, scavenger truck, runic gateway, derelict motel. [Open concept](https://mcp.runwayml.com/s/b00f2229-8c5f-40ff-b3f6-297ba6f3da25?via=chatgpt&ref=QXhmfu55DU)

Massive outer-region map:
- Task: `c0dcfd53-7a74-4bf4-b93c-b239325c3e83` — forest, rocky biome and enclosing cliff ring.
- [Open massive overworld concept](https://mcp.runwayml.com/s/896d59b3-89eb-4fe9-8f59-24f8897df357?via=chatgpt&ref=QXhmfu55DU)

Note: the three earlier town-variation task IDs were not reliably retained. Do not use guessed IDs. Recover them from Runway history if they are still needed.

## Instructions to the next AI / map artist
1. Read this document and docs/AI_ART_ASSET_HANDOFF.md before editing or generating anything.
2. Inspect the canonical starting-town map first; use it as the image reference for every new map generation or correction.
3. Match its camera, pixel scale, palette, proportions, texture density, terrain language and geographic edge continuity. A generic fantasy pixel-art resemblance is not sufficient.
4. Use the public links above to inspect the concepts; task IDs are provenance identifiers, not download URLs.
5. Classify each image as concept art, production candidate, or rejected. Do not claim game-ready status from prompt text alone.
6. Assemble the master world by extending the actual town geography outward. Check seams, roads, trails, rivers, forest edges, scale and orientation. Do not invent contradictory connections.
7. Keep source images and processed derivatives separate. Never overwrite originals. Record source task ID, native dimensions, edits, tile scale, and output path in an asset manifest.
8. If slicing into tiles, preserve canopy silhouettes and cliff edges; create collision/navigation masks separately from visuals. Trees, cliffs, water and POI structures need appropriate collision boundaries; do not infer collisions solely from painted pixels.
9. Do not let concept maps silently replace the canonical starting map or alter game canon. These are art direction assets only.
10. For Android performance, use chunked map loading, reusable tiles/atlases and controlled overdraw. Keep dense canopy as visual layers where needed, with gameplay visibility handled separately.
11. Report exact QA findings, rejected outputs, processed files, and remaining work. Never claim integration, collision setup, or build testing unless actually completed.

## Current status
All five new map generations have completed and have durable public share links. This confirms generation and sharing only. Pixel-level visual QA, tile extraction, master-map assembly, collision setup, and Godot integration remain outstanding.


## HWFWM book-concept direction — required for future environment art

Use *He Who Fights with Monsters* (Shirtaloon / Travis Deverell) as a substantive worldbuilding reference. The goal is to translate its distinctive magical logic and atmosphere into original PROJECT SYSTEM environments on Earth during the first stages of System integration. Do not fall back to generic fantasy ruins with random glowing crystals.

### Source discipline

Keep these evidence labels in design notes and asset manifests:
- **Book-grounded concept:** a concept supported by the novels or publisher material.
- **Secondary-source lead:** a detail found in a fan wiki, reader summary or community discussion; verify against the books before treating it as exact canon.
- **PROJECT SYSTEM adaptation:** an original implementation inspired by the concept, not a claim that the same place, event or creature exists in HWFWM.
- **Unverified:** do not present it as canon until checked against an available book/chapter.

The publisher's series page establishes the core premise of a world involving magic, monsters, cultists and wizards: https://podiumentertainment.com/series/1925/litrpg-and-gamelit/he-who-fights-with-monsters . Reader summaries and community references can help locate concepts such as Essences, familiars and astral spaces, but are secondary sources and must not override the books. For example: https://www.supersummary.com/he-who-fights-with-monsters/summary/ and https://he-who-fights-with-monsters.fandom.com/wiki/Jason_Asano . Avoid reproducing passages or distinctive prose; use concise paraphrase and original visual design.

### Concepts to translate into original map art

1. **Essences and awakening:** make magical progression feel tangible but rare. Use isolated essence-bearing sites, unusual natural formations, small ritual clearings, traces of an awakening event, or a guarded object embedded in an ordinary Earth location. Avoid making every rock, plant or ruin glow. Do not imply every essence has a universal visual colour unless the books establish it.
2. **Astral spaces and apertures:** show a localized threshold where geography appears to open into a self-contained or altered space. On Earth this might intersect a collapsed tunnel, quarry, forest hollow, ravine or abandoned facility. The boundary should be visually legible through subtle spatial distortion, changed vegetation, impossible depth, displaced shadows or a contained shimmer—not a generic giant sci-fi portal.
3. **Monster ecology:** monsters must appear to inhabit territory, feed, shelter, nest, migrate and compete. Give each habitat evidence: tracks, shed material, damaged trees, feeding remains, burrows, webbing, nests, slime trails, territorial marks or scavenger activity. The ecology should explain why the monster is there.
4. **Familiars and summoning:** use small, specific ritual traces and places where a creature could be called, bound or encountered. Keep these distinct from ordinary monster lairs; ritual geometry, offerings, damaged circles or a prepared chamber should tell a story without UI labels.
5. **Cultists, wizards and dangerous human activity:** retain recognizable modern-Earth infrastructure and show how people have adapted it for occult or magical purposes—repurposed utility buildings, hidden chambers, improvised wards, abandoned camps, barricades and ritual workspaces. Avoid making every human ruin a cult base.
6. **Aura and supernatural presence:** communicate power through environmental response—bent grass, disturbed dust, pressure-like ripples, altered light, drifting motes, still wildlife or vegetation reacting to an unseen source. Keep the effect restrained and readable at small mobile scale.
7. **Ancient sites and greater powers:** suggest age, purpose and scale through monumental but partially buried structures, weathered symbols, aligned stones, sealed chambers or a distant landmark that feels consequential. Keep divine/cosmic presence ambiguous unless a specific book-grounded scene is being depicted.

### New original map concept to develop next: The Ravine Aperture

A narrow forest ravine and stream corridor beyond the existing woodland, with a partially collapsed modern service tunnel or research access cut into the rock. At its deepest point, a restrained astral aperture distorts the far wall and the stream's reflection. The near bank has ordinary Earth vegetation; the far side has subtly altered plant growth, unusual mineral deposits and a few signs of a monster habitat. Include a small, weathered ritual/observation site and evidence of a recent human expedition, but no large city, no overtly futuristic machinery and no dense cluster of unrelated POIs. Make the aperture the clear focal point while leaving a readable route around the ravine.

The scene must remain a plausible adjoining region of the canonical town map. Before generating, inspect and use the canonical map as the actual image reference. Match its exact top-down orthographic view, pixel scale, palette, outline weight, terrain textures, path widths, detail density and geographic language. If the map's adjoining edge cannot be established from the reference, mark the connection as unresolved; do not invent a false road or river continuation.

### HWFWM-inspired environment QA

- Does the location express a coherent magical concept rather than generic fantasy decoration?
- Is the supernatural element rare, purposeful and connected to a readable environmental story?
- Can the player understand approach routes, hazards, shelter and points of interest at mobile scale?
- Does monster placement make ecological sense?
- Are canon facts, secondary-source leads and original adaptations clearly distinguished?
- Does the image visibly match the canonical starting-town map? If not, it remains concept-only or is rejected.


## Continued HWFWM-inspired map concepts (24 Dec 2026)

### The Ravine Aperture — generated concept
- Runway task: `1ebd6270-8f68-4d95-afb8-265c9fe89542`
- Asset: `2a18f3aa-71c9-4584-bc7b-7f868fcb5a40`
- Public view: https://mcp.runwayml.com/s/c1315ce5-39b2-4a3c-96c0-74d50af81152?via=chatgpt&ref=QXhmfu55DU
- Concept brief: forest ravine, stream, collapsed Earth service/research access, contained astral aperture, subtly altered ecology, monster-lair traces, small expedition/observation site.
- Status: generated concept. Do not mark production-ready until visual comparison against the canonical town reference and geographic edge matching are completed.

### The Essence-Bloom Clearing — generated and publicly shared
- Runway task: `6334d17b-2957-4e8a-8b79-a456706587c6`
- Asset: `98505088-0630-470f-bb8b-e4b897651f10`
- Public view: https://mcp.runwayml.com/s/05505da0-6eb5-4b55-8ca8-261c4b3eb09b?via=chatgpt&ref=QXhmfu55DU
- Concept brief: secluded woodland clearing, stone formation and spring with restrained essence-related environmental changes, monster territory evidence, abandoned modern field camp and a weathered marker.
- Status: generation complete and publicly shared. Still concept-only until visual comparison with the canonical town map and geographic continuity QA are completed. Avoid asserting book-canon specifics not yet checked against the novels.

### Next planned map concept — Monster-Controlled Woodland Territory
Develop one coherent woodland territory with a readable monster nest, feeding ground, trails, territorial markers, tracks, damaged vegetation and signs of scavenger activity. The ecology should explain why the creature occupies this location. Keep the supernatural influence restrained and the map geographically consistent with the canonical town reference.


### Monster-Controlled Woodland Territory — generation submitted
- Runway task: `86370793-899a-48eb-8948-1be2860edb66`
- Status: generation submitted; awaiting completion.
- Reference: canonical starting-town map task `864139e8-4d8c-4e4d-ab5c-ddb44221b195`.
- Concept: coherent temperate woodland monster territory with den, feeding ground, converging game trails, territorial claw marks, flattened resting ground, water access, scavenger activity, broken saplings, restrained supernatural ecological signs, and modest human survey traces.
- QA rule: concept only until visually compared against the canonical town map for pixel scale, palette, tree language, paths, terrain detail and plausible geography. Do not mark production-ready before that comparison.


### Monster-Controlled Woodland Territory — generated and shared
- Runway task: `86370793-899a-48eb-8948-1be2860edb66`
- Asset: `919762e3-357c-4aeb-92b0-bc0b29dec34a`
- Public share: https://mcp.runwayml.com/s/bac28fbd-ab1b-4622-b13f-e6775ab94bd1?via=chatgpt&ref=QXhmfu55DU
- Generation complete and publicly shared. The concept follows the planned monster-controlled woodland ecology: den, feeding ground, game trails, territorial damage, water access, resting ground, scavenger traces, restrained supernatural influence and limited human survey evidence.
- QA status: generated concept only. Visual comparison against the canonical town map and geographic connection checks remain outstanding. Do not mark production-ready until reviewed.
