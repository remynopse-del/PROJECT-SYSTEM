# Room Studio

A standalone, local-first browser room editor prototype, maintained on an isolated branch of PROJECT-SYSTEM so it can evolve independently and later be integrated.

## Play
Open `index.html` in a modern browser, or publish this folder as a static site.

## Current prototype
- Large scrollable room with Forest, Night, Plain presets and custom background upload.
- Room resizing and zoom.
- Upload a regular-grid sprite sheet and split it by rows and columns.
- Upload an irregular pose collage and manually draw crop rectangles around each pose.
- Crop order is the order in which rectangles are drawn.
- Preview the selected frames at a configurable FPS.
- Add multiple characters, drag them around, rename, resize, change mood and remove.
- Edit the first/last frame index for each mood (idle, happy, sad, angry, sleepy, surprised).
- Save in browser local storage, export a portable JSON project with embedded image data, and import a previously exported JSON project.
- Responsive layout intended for Android-sized screens.

## Importer behaviour and limits
The importer supports two explicit workflows:
1. **Grid:** evenly spaced cells. Set the correct row and column counts.
2. **Manual crops:** draw a rectangle around each pose in an irregular collage. Frames are ordered by crop creation.

It does not yet automatically infer irregular pose boundaries, identify emotions from image content, generate missing poses, or understand animation semantics. The mood editor assigns frame ranges manually. All mood ranges initially fall back to the full frame range until configured. This is deliberate: automatic emotion recognition should not silently invent animation meaning.

## Integration contract
Project export uses `format: "room-studio-project"`, `version: 1`, room dimensions/background, and character records containing frame images, position, dimensions, FPS, grid metadata, and mood ranges. Keep this format engine-neutral so a Godot importer can consume it later.

## Next milestones
1. Automatic pose-boundary suggestions with user confirmation.
2. A visual timeline with frame ordering, looping and per-mood preview.
3. Character facing directions, movement behaviours, collision and interactions.
4. IndexedDB asset storage and robust large-project persistence.
5. Godot-side JSON importer and shared room/character schema.
6. Browser and Android playtest; verify touch crop selection, large collages, save/export and restore.
