# Room Studio

A standalone, local-first browser room editor prototype, maintained on an isolated branch of PROJECT-SYSTEM so it can evolve independently and later be integrated.

## Play
Open `index.html` in a modern browser, or publish this folder as a static site.

## Current prototype
- Large scrollable room with Forest, Night, Plain presets and custom background upload.
- Room resizing and zoom.
- Upload a regular-grid sprite sheet / pose collage; split it into frames by specifying rows and columns.
- Add multiple characters, drag them around, rename, resize, change mood slot, and remove.
- Basic looping animation with configurable FPS.
- Save in browser local storage and export a portable JSON project with embedded image data.
- Responsive layout for Android-sized screens.

## Importer limits
The first importer assumes evenly spaced grid cells. It does not yet automatically segment irregular collages, infer which frames are happy/sad/etc., or generate missing poses. Mood slots are provisional frame-range mappings; the user can select a mood, but a proper timeline/mood-to-animation assignment editor is a next milestone. If a mood has no assigned animation, the character uses the idle range.

## Integration contract
Project export uses `format: "room-studio-project"`, `version: 1`, room dimensions/background, and character records containing frame images, position, dimensions, FPS, grid metadata, and mood ranges. Keep this format engine-neutral so a Godot importer can consume it later.

## Next milestones
1. Irregular collage segmentation with a crop/ordering correction screen.
2. Per-animation frame ranges and mood assignment editor.
3. Character facing directions, movement behaviours, collision and interactions.
4. IndexedDB asset storage and project import.
5. Godot-side JSON importer and shared room/character schema.
