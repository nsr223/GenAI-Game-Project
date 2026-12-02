# Task: isometric PixiJS stage for one room, as grey boxes

## Goal and why
The team chose isometric rooms assembled from separate object sprites, rendered with PixiJS behind the existing HTML interface. Before any art is drawn, build the stage that holds it: one room, the Medical Bay, made of grey boxes from a layout file. This fixes the projection, the scale and how hotspots line up, so that later every sprite is drawn to the same grid. It also produces the guide images that the art prompts will paint over. Today hotspots are guessed on top of a flat picture and miss their objects; here they must come from the same numbers that draw the room.

## Context
- Read `AGENTS.md`, `docs/summaries/frontend.md`, World Bible 3.5 (Medical Bay), 7 (atmosphere) and 8.1 (fixed NPC positions); search the headings instead of reading the whole file. Then `frontend/static/scene.js`, `scene.css`, `index.html`, `player.js`, `audio.js`, `frontend/scenes.json` and `frontend/server.py`. This task is approved inside its scope: no plan approval needed.
- The player UI is plain HTML, CSS and ES modules served by `frontend/server.py`; no build step, no CDN at runtime. `scene.js` `showRoom(view)` places hotspot buttons from `scenes.json` boxes `[left, top, width, height]` in percent of the 16:9 scene. `audio.js` reads `document.body.dataset.room` and the `game:result` event; leave both working.
- PixiJS 8.23.0 (MIT) is in `frontend/static/vendor/pixi/` as `pixi.min.mjs` with its `LICENSE`. Use only that file. WebGL renderer.
- The Medical Bay: compact infirmary, objects `medical_exam_station`, `medical_records_terminal`, `medical_supply_cabinet`, `medical_report_desk`, one exit `main_corridor`. Olivia Hart is always there. The player reaches it from the start room through Crew Quarters and Main corridor.

## Build
1. **Layout file** `frontend/static/iso/medical_bay.json`: room size in metres (about 4 × 3 m floor, 2.3 m high), and for every object and exit its id, floor position `x, y`, footprint `w, d`, height `h` in metres, which back wall it stands against (if any), and an optional `sprite` path (none yet). One anchor point for each person who can be present. Exits are door openings in a back wall. Sizes plausible for a ship's infirmary.
2. **Projection, one rule for everything.** 2:1 isometric, x to screen right-down, y to screen left-down, z up. At scale 1: `screenX = (x - y) * 64`, `screenY = (x + y) * 32 - z * 72`. Worked example: the floor point (1, 0, 0) is at (64, 32); a 1 m tall box corner above it is at (64, -40). Scale the whole room to fit the scene with a margin, and keep one scale per room.
3. **Stage module** `frontend/static/stage.js`: draws the floor, the two back walls with the door opening, and every object as a shaded prism with a thin dark outline, sorted back to front. Where an object has a `sprite`, it draws the sprite at the object's anchor instead, at the same scale. Around the room: a dark storm-blue surround with light rain and a very slight roll, no more than half a degree. A warm and a cool light tint so it reads as a room, not a diagram. Each present person appears as a small round portrait pin at their anchor, from `/static/art/characters/<id>.webp`.
4. **Hotspots from geometry.** For every object and exit, the stage reports the bounding box of its projected prism in percent of the scene. `showRoom` uses those boxes instead of `scenes.json` for rooms that have a layout, so the buttons sit exactly on the prisms. The buttons stay HTML: same labels, focus order, keyboard and screen-reader behaviour as now. The canvas is decorative (`aria-hidden`).
5. **Fallback.** No layout for the room, no WebGL, or any stage error: the scene behaves exactly as today, with the flat image and `scenes.json` boxes. Respect `prefers-reduced-motion` (no roll, no rain movement). Stop animating while the tab is hidden.
6. **Guide images.** A URL parameter, off by default and not linked in the UI, renders a single object's prism alone on a transparent background at scale 2 (or the whole room without people), so it can be saved as a PNG. Save the Medical Bay room guide and one guide per object as evidence.

## Constraints
Edit only `frontend/static/stage.js`, `frontend/static/iso/`, `frontend/static/scene.js`, `frontend/static/scene.css`, `frontend/static/index.html` (one script or style line at most) and new `tests/test_frontend_iso_stage.py`. No other dependency, no image generation, no change to engine, data, story or other screens. Keep the existing flat-image path working for all other rooms. Spoiler rules in `AGENTS.md` apply to every label.

## Pass/fail checks (real browser, 1440×900 and 1280×720 unless noted)
1. The Medical Bay renders as grey-box isometric room, reached by moving there from a new game; other rooms still show their flat images.
2. For every object and the exit, a click at the centre of its prism's front face triggers that object's inspect or move, and no other. Automate and report all five.
3. The projection example in Build 2 holds in code; a test checks that layout ids equal the room's objects and exits in `data/locations.yaml`, so drift fails the suite.
4. Keyboard only: Tab reaches the same controls in the same order as before; Enter works; focus is visible on the canvas room.
5. Olivia's pin appears at her anchor; the "In this room" button above the scene still opens her dialogue.
6. With WebGL disabled, and with a thrown error forced inside the stage, the scene falls back to the old behaviour without console errors from game code.
7. Reduced motion: nothing moves. Hidden tab: no animation frames.
8. Median and 95th-percentile frame interval over 3 s in a foreground tab, beside the same measure on the flat-image Mess Hall in the same tab.
9. Guide PNGs: transparent background, prism edges crisp, one per object plus the room.
10. 390×844: the room fits without horizontal scroll and hotspots still line up.
11. Full test suite passes; console clean; no process left running.

## Return
A check table with observed values; screenshots at 1440×900, 1280×720 and 390×844, each opened and described, including flaws; the guide PNGs; the layout file's sizes and why; files changed; untested points. Score 1–10 with reasons: reads as a room, hotspot fit, fits the ink-and-wash direction as a base for art. Report under 900 words in `course/evidence/14-iso-stage/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.
