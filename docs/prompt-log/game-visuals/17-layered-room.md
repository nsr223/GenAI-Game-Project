# Task: layered room: empty room painting plus one drawing per object

## Goal and why
A single painting of a whole room cannot be split cleanly by depth: when the view drifts, edges tear, and things standing on furniture slide against it. The team now draws each room as an empty room plus one transparent drawing per object, and the stage stacks them by distance. Each object then moves as one rigid piece with exact outlines, hotspots come from the drawing itself, and changing one object no longer means repainting the room. A first object drawing exists and matches the room's style: `prompts/assets/objects/mess_coffee_station/v2.webp`.

## Context
- Read `AGENTS.md`, `frontend/static/stage.js`, `frontend/static/rooms/` (layouts, export page, painting worker, Mess Hall files) and `tests/test_frontend_iso_stage.py`. Reports: `docs/prompt-log/game-visuals/evidence/15b-build-report.md`, `16-build-report.md`. This task is approved inside its scope: no plan approval needed.
- How the coffee station guide was made, by hand: the room guide pixels where `ids.png` has that object's colour, all else transparent, cropped to the object, scaled by 1.43 and centred in a 768 × 1024 canvas so the object fills about 80% of its height. The generated drawing stays inside that outline; things standing on the object (a coffee machine, mugs) extend above or beside it.
- Generated drawings have alpha 253 where they should be opaque.

## Build
1. **Exports per room** (target layout, no fitting): an empty-room guide and depth (walls, floor, ceiling, door openings, no furniture), and per object a guide canvas made as described above, plus a small JSON with its crop rectangle and scale so a drawing can be placed back exactly.
2. **Sprite tool:** one command that takes a room id, object id and a transparent drawing, places it back into room space using that JSON, nudges it so the bottom and width of its opaque area meet the object's projected box (things above the box stay), sets near-opaque alpha to fully opaque, and writes the result into `frontend/static/rooms/<room_id>/sprites/<object_id>.webp` with its placement.
3. **Layered stage:** when `rooms/<room_id>/room.webp` exists, draw it with the empty-room depth; then each object sprite, back to front by distance, each shifted as one rigid piece by its own distance when the view drifts; a soft contact shadow under each object on the floor; one subtle paper-grain overlay across the whole stage, made in code. Hotspots come from each sprite's opaque area. People pins as now. Without `room.webp`, everything works as today (single painting, or guide).
4. **Mess Hall test set:** until the paintings exist, use the empty-room guide as `room.webp`, the coffee station v2 drawing through the sprite tool, and for the other three objects their own guide canvases through the sprite tool as stand-ins. Name stand-ins clearly so they are easy to replace.

## Constraints
Edit only `frontend/static/stage.js`, `frontend/static/scene.css`, `frontend/static/rooms/`, `tools/` and `tests/`. Target layouts stay unchanged. No new dependency, no image generation, no change to engine, data or other screens.

## Pass/fail checks
1. The Mess Hall shows the layered room in the game at 1440 × 900; the coffee station drawing sits on its spot, standing on the floor with a contact shadow. Screenshot opened and described.
2. With a test-only URL parameter that multiplies the drift by 6, every sprite keeps its full outline and moves as one piece (measure each sprite's opaque bounding box at drift left and right: same size, shifted), and nothing behind it shows a hole.
3. Clicks on each object's drawing at drift left, centre and right trigger that object; a click on bare wall triggers nothing.
4. Removing `room.webp` brings back the current single-painting Mess Hall; the Medical Bay is unchanged.
5. The sprite tool is deterministic and its output for the coffee station has no alpha between 1 and 254 except along the outline; full suite passes; console clean; no process left running.

## Return
The check table with measured values; screenshots at normal and 6× drift, opened and described, including flaws; how a new object drawing goes from file to game, as two commands; files changed. Report under 500 words in `course/evidence/17-layered-room/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.

## Follow-up message, sent during the run
Change to Build 1, the per-object guide canvases: render each object alone, from the room's camera, with no other object present, so its full outline is visible even where another object stands in front of it in the room (the galley counter is partly hidden behind the table). Do not cut the guide out of the room guide with ids.png; that cuts off hidden parts. Keep everything else in the task as it is, and report the full and the visible outline size per object.

## Second follow-up message, sent during the run
One more requirement for the sprite tool and the layered stage: objects stand straight in the room. Each object stays square to the room as in the layout, front face parallel to its wall, upright, its base on the floor at its box's floor outline. The sprite tool may only scale and shift a drawing, never rotate or skew it. Add a check: the bottom front edge of each placed drawing runs parallel to its box's projected bottom front edge within 1°, and its base sits on that edge within 4 px. Report both values per object.

## Third follow-up message, sent during the run
Third change, to the camera, before you export the new guides: upright edges must be exactly vertical in every export. Keep each room's camera level (no downward tilt) and get the same framing with a vertical lens shift instead: move the image window down so the horizon lands at the same height in the picture as it does now at the centre column, and the same floor stays in view. Store the shift per room in place of the downward angle. Apply this to the target camera used by the stage, the empty-room guide and depth, the per-object guides and the hotspot masks. The single-painting path with `fit.json` may keep its fitted tilt. Add a check: in each room's empty-room guide and each object guide, every wall corner and vertical box edge is vertical within 1 px over its length; report the shift per room.

## Fourth follow-up message, sent during the run
Fourth change, to the per-object guides: also export each object's complete, unoccluded guide at full room size, 2048 × 960, in its place in the room, with the empty room drawn faintly (about 25% opacity) around it and everything else transparent, as `rooms/<room_id>/objects/<object_id>-inplace.png`. Object drawings will be made on this full canvas, so the sprite tool must also accept a 2048 × 960 drawing that is already in place: then it only checks it and makes small corrections. Make the per-object check from the second message an acceptance test the tool prints for every drawing: the angle between the drawing's base edge and the box's projected floor edge, and the gap between them, with pass or fail at 2° and 4 px.
