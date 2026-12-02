# Task: eye-level stage with guide and depth images

## Goal and why
The team changed direction: the player sees each room through the investigator's eyes, from the doorway at standing eye height, not from above. Each room will become one painting that an image model paints over a grey-box render of the same view. Because the render and the painting share one camera, the grey boxes also give an exact depth map, which lets PixiJS move near and far parts of the painting differently when the view drifts. Build that pipeline now, before any painting exists: the grey-box render stands in for the painting until one is added.

## Context
- Read `AGENTS.md`, `docs/summaries/frontend.md`, World Bible 3.4 (Mess Hall) and 3.5 (Medical Bay); search the headings. Then `frontend/static/stage.js`, `frontend/static/scene.js`, `frontend/static/iso/`, `tests/test_frontend_iso_stage.py` and the last report, `docs/prompt-log/game-visuals/evidence/14-build-report.md`. This task is approved inside its scope: no plan approval needed.
- The current stage draws the Medical Bay isometrically from `frontend/static/iso/medical_bay.json` (metres). Keep the layout values, the HTML hotspot buttons, the fallback, the motion rules and the tests that still apply; replace the isometric drawing.
- Known flaw to fix: `scene.js` switches the stage on only for the id `medical_bay`, and the stage reads one fixed file. Any room with a layout must work, and a room without one must keep its flat image.

## Build
1. **Camera per room** in the layout: eye at 1.65 m, standing just inside the corridor door, looking into the room, level horizon. The screen shows 48.5° horizontally, about a 40 mm lens. The painting is 20% wider than the screen, so the full image covers about 57°; it is 2048 × 960 px.
2. **Three exports per room**, from that camera at 2048 × 960, by a URL parameter that is off by default: `guide.png` (light grey flat-shaded boxes with thin dark edges, walls, floor and ceiling, no labels), `depth.png` (8-bit, near is white, far is black, linear between the nearest and farthest visible surface) and `ids.png` (one flat colour per object id, black elsewhere). Save them in `frontend/static/rooms/<room_id>/`.
3. **Stage:** shows `rooms/<room_id>/painting.webp` if it exists, else `guide.png`, filling the scene. The view drifts with the pointer across the extra 20% width, at most 10% of the image width either way, eased. Near surfaces shift up to 12 px more than far ones, read from `depth.png` in a shader. A slow vertical sway of at most 3 px suggests the ship's movement. Reduced motion: nothing moves. Hidden tab: no frames.
4. **Hotspots** come from `ids.png`: each object's visible pixel bounding box, mapped into the scene and moved with the drift so the buttons stay on their objects. An exit behind the camera (the door the player came through) becomes a control along the bottom edge of the scene labelled with its destination; an exit in view, such as the lab door between wet and dry lab, is a normal hotspot.
5. **Second room:** a layout for the Mess Hall from World Bible 3.4, with its four objects and its exit, in the same format. Present people stay as small round pins at their anchor, projected with the same camera.

## Constraints
Edit only `frontend/static/stage.js`, `frontend/static/scene.js`, `frontend/static/scene.css`, `frontend/static/iso/` (rename it to `frontend/static/rooms/` if that is simpler), `frontend/static/rooms/` and `tests/test_frontend_iso_stage.py`. No new dependency, no image generation, no change to engine, data or other screens. No room id in code.

## Pass/fail checks (real browser, 1440×900 and 390×844)
1. Medical Bay and Mess Hall render from their doorways at eye height; Crew Quarters still shows its flat image; a search of the code finds no room id.
2. In both rooms, a click at the centre of each object's visible area triggers that object and no other, at drift fully left, centred and fully right. Report every click.
3. The behind-the-camera exit control moves the player to the corridor.
4. The exports exist at 2048 × 960; in `depth.png` the floor brightens toward the camera; `ids.png` holds exactly the room's object ids. A test checks that a point straight ahead of the camera projects to the image centre.
5. Reduced motion, hidden tab, WebGL off and a forced stage error behave as in report 14.
6. Full suite passes; console clean; no process left running.

## Return
A check table with observed values; for both rooms the three exports and a screenshot at 1440×900, each opened and described, including flaws; files changed; untested points. Report under 700 words in `course/evidence/15-eye-level-stage/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.
