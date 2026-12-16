# Task: eye-level stage, version 2: aim each room's camera from the doorway

## Goal and why
The eye-level stage works, but its camera shows too little of the rooms. In the Medical Bay the player sees a bare wall with two slivers of furniture and no floor; in the Mess Hall the table is cut off. The team keeps the true doorway view with a natural 40 mm lens: a tight, cramped look into the room is wanted. Version 1 looked straight ahead and level; a person in a doorway turns their head and looks down. Aim each room's camera the way a photographer composes a shot, so that everything the player can inspect is in view. An image model will paint over these guides, so an object that is not in the guide will not be in the painting.

## Context
- Read `docs/prompt-log/game-visuals/evidence/15-build-report.md` and `frontend/static/stage.js`, `frontend/static/rooms/layouts.json`, `frontend/static/rooms/export.html`, `tests/test_frontend_iso_stage.py`. World Bible 3.4 and 3.5 before changing a layout. This task is approved inside its scope: no plan approval needed.
- Everything else from version 1 stays: exports, painting slot, drift, depth shift, hotspots from the mask, the bottom-edge exit, fallback and motion rules.
- Geometry facts, measured in version 1: the screen shows 48.5° horizontally (40 mm across the screen width) and 28.4° vertically; the export is 20% wider. From eye height 1.65 m looking level, the floor appears only beyond 6.5 m; looking 15° down, from about 3 m; looking 20° down, from about 2.4 m. Across the screen, a point 1.5 m to the side is in view only from about 3.3 m ahead, so a diagonal view sees more of a small room.

## Change
1. **Lens stays:** 40 mm across the screen width, eye height 1.65 m, horizon line level (no roll).
2. **Aim the camera per room, like a photographer composing a shot:** the camera may stand anywhere on the corridor door's threshold or up to 0.5 m back in the doorway, including at one side of the door; it may turn left or right to look diagonally across the room, and look down by up to 20°. Looking down makes vertical edges lean slightly toward the bottom; that is accepted. Choose each room's aim so that its objects are in view and the room reads as a place; record position, turn and downward angle in the layout file. The two rooms must differ by at least 10° in turn or downward angle, so they do not look like the same shot.
3. **Rearrange only if aiming is not enough:** you may move objects within each room, turn the room or move its corridor door to another wall. Every object stays plausible for a ship (fixed to walls or floor), and the room area stays within 10% of its current value. The Mess Hall table stays the central piece; the Medical Bay examination station stays free on one long side.

## Constraints
Edit only `frontend/static/stage.js`, `frontend/static/rooms/` and `tests/test_frontend_iso_stage.py`. No new dependency, no image generation, no change to engine, data or other screens.

## Pass/fail checks (measured on the 2048 × 960 exports and the screen view with the drift centred)
1. Every object of both rooms is at least 60% visible in the screen view and occupies at least 1% of the export's area. Report the values per object.
2. Ceiling takes no more than 15% of the export height at the centre column. Report how much floor is visible, even if none.
3. The horizon line is level in the guide; report each room's camera position, turn and downward angle.
4. Every object of both rooms is clickable in the picture at drift left, centre and right; the bottom-edge controls remain only for exits behind the camera.
5. All version 1 checks still pass; full suite passes; console clean; no process left running.

## Return
A check table with measured values; the camera aim per room and why; both rooms' new guide and a 1440 × 900 screenshot, each opened and described, including flaws; layout changes and why. Report under 500 words in `course/evidence/15b-eye-level-stage/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.
