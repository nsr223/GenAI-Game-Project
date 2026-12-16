# Task: cut each room into layers from its finished painting

## Goal and why
Drawing room objects separately failed: the image model ignores where an object stands, draws it from the wrong side, and loses the room's light. A manual test showed a better way. The finished painting of the furnished room is the master. Each object is cut out of it with a SAM 3 mask, the empty room is made by one inpainting edit pasted back only inside the masks, and each layer drifts by where it touches the floor. At four times the normal drift nothing tore, and every layer kept the master's light and character. Turn that test into one command per room and a stage that shows its result, and fix the drift bug that an independent review found.

## Context
- Read `AGENTS.md`, `docs/prompt-log/game-visuals/evidence/20-review-report.md`, `frontend/static/stage.js`, `frontend/static/scene.js`, `frontend/static/rooms/layouts.json` and the Mess Hall files, `tests/test_frontend_layered_stage.py` and `tests/test_frontend_iso_stage.py`. This task is approved inside its scope: no plan approval needed.
- The manual test, step by step (`prompts/assets/CHANGELOG.md`, section "Layers cut from the master painting"):
  1. Master: `prompts/assets/rooms/mess_hall/v7-2.webp`, 2048 × 960, painted over the furnished guide of the current layout.
  2. Masks: fal.ai `fal-ai/sam-3/image`, one request per short noun phrase (`prompt`, `return_multiple_masks`, `include_boxes`, `sync_mode`, image as a data URI); about 1.4 s and $0.005 each. Phrases used: "table", "cabinet" (two instances), "cooking pot", "coffee machine", "notice board", "strap". Text prompts find no rails.
  3. Rails: a band from 110 px above to 5 px below each cabinet's top, as wide as the cabinet plus 15 px; inside it, pixels that differ between master and empty room by more than 28 (of 255, mean over channels) belong to that object.
  4. Empty room: one OpenAI image edit (`gpt-image-2.6-sunburst`, 2048 × 960, quality medium) of the master with a mask of all objects and bands, grown by 16 px, and the prompt in `prompts/assets/rooms/mess_hall/v9.md`; the result pasted back onto the master only inside the grown mask with an 8 px feather. The raw edit changes everything slightly, so the paste-back is required.
  5. Layers: master pixels inside each object's mask, edge softened by about 1 px. Overlapping objects share one layer.
  6. Drift: each layer shifts in proportion to its lowest opaque row minus the horizon row; the empty room shifts by its back-wall floor line. The horizon comes from the room's camera.
- Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env`. Installed and usable: numpy, Pillow, httpx, python-dotenv. No other dependency.

## Build
1. **Layout:** each object gets the noun phrases that find it and whether it stays part of the room painting (flat wall items such as the noticeboard: no layer, its hotspot from its mask, its depth the wall's). When a phrase returns several instances, assign each to the object whose projected box it overlaps most; no pixel position is typed in.
2. **One command per room**, for example `uv run python -m tools.layer_room <room_id> <master painting> --prompt <inpaint_prompt.md>`: read and check both keys at startup, naming a missing one without printing values; run the masks, bands, empty-room edit (using the given prompt file, or a short room-agnostic default if omitted) with paste-back and layers as above; write the empty room, one transparent layer per object, the masks and a manifest (layer order, floor-contact rows, horizon, hotspot outlines) into `frontend/static/rooms/<room_id>/layers/`. Cache every API answer by request, so a rerun costs nothing and gives the same files.
3. **Stage:** when a room has a layer manifest, show the empty room and its layers, each drifting as in step 6 of the test, at the designed normal amplitude. Do not draw the synthetic oval shadow under manifest cut-out layers (the painted room already carries the real lighting and floor shadows). Use the 6× factor only inside the stress test, never to shrink normal motion (the review's finding). Hotspots come from each layer's mask and from the masks of objects kept in the room. Without a manifest, everything works as today.
4. **Mess Hall:** run the command on `prompts/assets/rooms/mess_hall/v7-2.webp` with `--prompt prompts/assets/rooms/mess_hall/v9.md` and show the result in the game.

## Constraints
Edit only `frontend/static/stage.js`, `frontend/static/scene.css`, `frontend/static/rooms/`, `tools/` and `tests/`. No hardcoded room IDs or room-specific prompt text in `stage.js` or `tools/`. Tests never call a real API: use recorded answers. No new dependency, no change to engine, data or other screens. Leave the older stand-in and single-painting paths in place; a later task removes them.

## Pass/fail checks
1. Every Mess Hall object gets a mask; report phrase, instance, score and pixel count per object.
2. Outside the grown mask, the empty room equals the master exactly; report the maximum difference.
3. At 1440 × 900, normal drift: report the table's and the back wall's shift in CSS px against the design. At 6× drift: no hole, no tear, pots, rails and coffee machine move with their cabinets; screenshots opened and described.
4. A click on each object's painted area triggers that object at drift left, centre and right, the noticeboard included; a click on bare wall triggers nothing.
5. A second run of the command makes no API request and gives byte-identical files; full suite passes without network; console clean; no process left running.

## Return
The check table with measured values; the screenshots; API requests made and their cost; the command to take a new room from master painting to game. Report under 400 words in `course/evidence/21-layer-room/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.
