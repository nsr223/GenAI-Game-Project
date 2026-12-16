# Task: fit a room's geometry to its painting

## Goal and why
Each room now has a target layout in metres, and an image model paints the room using the grey-box render of that layout as a rough composition sketch. Painted freely, the room looks far better, but the furniture lands a little away from its boxes: the stage then puts hotspots and depth in the wrong places, and the depth shift tears edges. Keep the target layout as the design, and give each painting its own fitted copy of the geometry, adjusted until its boxes sit on the painted furniture. Depth and hotspot masks are then rendered from the fitted copy and match the painting.

## Context
- Read `AGENTS.md`, `frontend/static/stage.js`, `frontend/static/rooms/layouts.json`, `frontend/static/rooms/export.html`, `frontend/static/rooms/painting.js`, `tests/test_frontend_iso_stage.py` and `docs/prompt-log/game-visuals/evidence/15b-build-report.md`. This task is approved inside its scope: no plan approval needed.
- The painting to fit: `prompts/assets/rooms/mess_hall/v4-sunburst-2.webp` (2048 × 960, painted over `frontend/static/rooms/mess_hall/guide.png`). Its galley counter is left, the table centre front, the coffee station cabinet right, the noticeboard on the back wall. The table is a top on two pedestals, so only its top and pedestal feet mark its box.
- Installed and usable: numpy, Pillow. No other dependency.

## Build
1. **Fitted variant:** `frontend/static/rooms/<room_id>/fit.json` holds only what differs from the target: camera position, turn and downward angle, room size, and per object position and size. The stage and exporter use the target layout merged with `fit.json` when a painting is present, the target alone otherwise. `layouts.json` stays unchanged.
2. **Fitting tool:** one command, for example `uv run python -m tools.fit_room mess_hall <painting>`, that finds the fitted values automatically. Suggested method: an edge map of the painting, then a search over the camera first (wall corners, floor and ceiling lines), then each object within ±0.4 m and ±25% of its size, minimising the distance from the projected box outline to the nearest painted edge. Any method that meets the checks is fine. The projection must be exactly the one the stage uses; prove it with a test that compares both for known points.
3. **Apply to the Mess Hall:** copy the painting to `frontend/static/rooms/mess_hall/painting.webp`, write `fit.json`, and export depth and ids from the fitted geometry.

## Constraints
Edit only `frontend/static/stage.js`, `frontend/static/rooms/`, a new `tools/` package and `tests/`. Target layouts stay as they are. No new dependency, no image generation, no change to engine, data or other screens.

## Pass/fail checks
1. For every Mess Hall object, the mean distance from its projected outline to the nearest painted edge, before and after fitting, at 2048 × 960; after fitting at most 12 px for each object. Report the table.
2. An overlay of the fitted outlines on the painting, opened and described: name every edge that still misses by more than 20 px.
3. In the game at 1440 × 900, the Mess Hall shows the painting; a click on the painted centre of each object (the table top, the galley doors, the coffee cabinet door, the noticeboard) triggers that object, at drift left, centre and right.
4. With `painting.webp` removed, the room uses the target layout and guide again; the Medical Bay is unchanged.
5. Running the tool twice gives the same `fit.json`; full suite passes; console clean; no process left running.

## Return
The check table; before/after values; the overlay and a 1440 × 900 screenshot, each opened and described, including flaws; the fitted values and how far they moved from the target; how long one fit takes. Report under 500 words in `course/evidence/16-fit-geometry/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.
