# PROJECT SYSTEM — Forest, Points of Interest & Outer Boundary Map Handoff

Status: concept-art generation batch submitted; generated images must be visually reviewed and processed before gameplay integration.
Branch: feature/scofox-visual-ui-pass

## Scope
This batch expands outward from the existing starting town into a coherent, large top-down overworld:
1. Starting town and its immediate dense woodland surroundings.
2. Multiple forest-region map variants with distinct fantasy/post-apocalyptic points of interest.
3. A large outer rocky biome.
4. A massive enclosing cliff/escarpment ring around the wider playable basin.

## Canonical visual and design rules
- 2D orthographic straight-down top-down view only. Never isometric or perspective.
- Crisp clustered pixel art; consistent tile scale, outline weight, palette and readability with the starting-town map.
- Earth at the beginning of System integration: modern infrastructure is still recognizable, but abandoned/overgrown and beginning to interact with supernatural phenomena.
- Palette: olive and forest greens, warm earth/wood browns, ochre, muted slate rock, restrained teal/cyan magical light; violet only rarely.
- Dense woodland should feel layered and natural: varied canopy sizes, undergrowth, fallen trunks, stream corridors, clearings and narrow trails.
- POIs should be distinct silhouettes and have believable approach paths. Use restrained fantasy elements integrated into contemporary Earth ruins.
- No labels, UI, watermarks, character sprites or decorative map legends in the artwork.
- Preserve the original town map as the canonical starting settlement. New maps are surrounding regions/alternate arrangements, not permission to overwrite or redesign the original.
- Keep all maps compatible in visual scale. When exact pixel dimensions are unknown, do not resize destructively; record native dimensions and plan tile-scale normalisation during processing.

## Points of interest across the forest regions
Use variety; do not duplicate every POI in every map:
- Overgrown roadside service station, rusted vehicles, abandoned motel.
- Collapsed radio mast, ranger/fire lookout tower.
- Emergency shelter, survivor camp, scavenger hideout.
- Half-buried pre-System research bunker and sealed hatch.
- Crashed utility transport/aircraft reclaimed by roots.
- Abandoned road checkpoint and highway debris.
- Mossy standing-stone ring, small runic gateway or shrine.
- Luminous fungal grove, subtle anomaly crater.
- Ruined manor/estate, sinkhole exposing concrete infrastructure.
- Ravine stream, marsh pond, narrow bridges and waterfall gorge.

## Outer terrain structure
The large-scale map should read as nested geographic zones:
Town -> dense forest -> mixed forest valleys/ravines -> rocky badlands and ridges -> massive enclosing cliffs/escarpments.
Cliffs form a natural boundary, not a flat rectangular wall. Include only a few traversable passes, switchbacks, cave mouths and a waterfall gorge. The terrain should imply a much larger world beyond the playable basin.

## Asset batch task IDs
Original town reference:
- 864139e8-4d8c-4e4d-ab5c-ddb44221b195

Previous town layout variations (submitted in prior turn):
- b727addc-e0b7-47d7-803a-1af7ea541a1c — forest-edge town
- dafc8720-6ab9-458f-84db-8a50cb86c17d — winding village
- 67590cd5-1a19-4913-bf74-fb7707efc37f — enclosed clearing

New forest region batch:
- 0c4f7a8b-0c4b-413a-9520-b1a6f912310b — service station, radio mast, standing stones, watchtower
- 7d0af3fb-7d82-46c5-9e1b-7f4861d6d9b6 — research bunker, wreck, anomaly shrine, survivor camp
- e1a39cb6-f713-45a7-bfdf-db1e5c9d4cd0 — ruined estate, checkpoint, fungal grove, sinkhole
- c77063a6-7729-48dc-9b28-10dbdaaf5ea1 — fire lookout, scavenger truck, runic gateway, derelict motel

Massive outer-region map:
- c0dcfd53-7a74-4bf4-b93c-b239325c3e83 — forest, rocky biome and enclosing cliff ring

## Instructions to the next AI / map artist
1. Read this document and docs/AI_ART_ASSET_HANDOFF.md before editing or generating anything.
2. Retrieve the task IDs above from the connected Runway asset library; task IDs are provenance identifiers, not downloadable URLs.
3. Wait for every generation to finish. Create durable public share links only if the project owner requests sharing. Keep the original town reference immutable.
4. Visually inspect each map for correct top-down camera, coherent roads, readable POIs, dense forest coverage, consistent tile scale, and absence of unwanted labels/UI.
5. Classify each image as concept art, production candidate, or rejected. Do not claim game-ready status from prompt text alone.
6. Build a master world layout by placing the original town inside the forest regions, then extending outward to rocky terrain and the cliff boundary. Avoid seams, duplicate landmarks, impossible path connections and contradictory rivers.
7. Keep separate source images and processed derivatives. Never overwrite originals. Record source task ID, native dimensions, edits, tile scale, and output path in an asset manifest.
8. If slicing into tiles, preserve canopy silhouettes and cliff edges; create collision/navigation masks separately from visuals. Trees, cliffs, water and POI structures need appropriate collision boundaries; do not infer collisions solely from painted pixels.
9. Do not let concept maps silently replace the canonical starting map or alter game canon. These are art direction assets only.
10. For Android performance, use chunked map loading, reusable tiles/atlases and controlled overdraw. Keep dense canopy as visual layers where needed, with gameplay visibility handled separately.
11. Report exact QA findings, rejected outputs, processed files, and remaining work. Never claim integration, collision setup, or build testing unless actually completed.

## Current status
Generation requests were accepted and inline previews are expected to update as they complete. Public share URLs, pixel-level QA, tile extraction, and Godot integration are not yet verified by this handoff.
