# Task 29D (Hydrogen Handoff): Complete 29A/29B/29C Verification, Live Screenshots & Ship Map Tests

## Context (Handoff from Codex Limit)
Workers 29A, 29B, and 29C completed their core code and art deliverables before Codex hit its 5-hour usage limit during 29A's final screenshot & Playwright verification pass. The coordinator has already wired `frontend/static/map.js`/`map.css` into `index.html`/`scene.js`/`player.js`, merged `cabin_elena` into `rooms.json`/`scenes.json`, and wired `elena_fischer.webp` into Journal `EV-00`.

## Goal
Finish every remaining verification, test, visual QA, and bug-fix item for Entry 29 cleanly:
1. Run the **full offline + Chrome Metal Playwright test suite**:
   - `uv run pytest -q`
   - `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_journal_tabs.py tests/test_frontend_accusation.py -q`
   - Fix any test failure, visual clipping, contrast issue, or console error found!
2. Add a focused Playwright test in `tests/test_frontend_stage.py` verifying the integrated **3-deck interactive Ship Map**:
   - Entering `main_corridor` renders the cutaway `.ship-map-img` (no placeholder CSS grid, no WebGL canvas), shows the current-location beacon, and clicking `mess_hall` on the map moves cleanly into `mess_hall`.
   - Clicking `#ship-map-open` (or pressing `m`) opens `#ship-map-dialog`, displays the 3-deck schematic & suspect station badges, and `Escape` closes it cleanly with `0` console errors and `0` external requests.
3. Capture AND visually inspect (`read_file`) **ALL 6 live Chrome Metal screenshots (`1440×900`)** in `course/evidence/29-ui-and-map/`:
   - `29a-mess-hall-ui.png` (refresh with the darkened exit dock + styled `#sound-toggle` + hovered hotspot tooltip + clickable Thomas pin)
   - `29a-dialogue-ui.png` (open Thomas Blake dialogue via clicking `.stage-pin` — confirm room-tinted portrait backdrop & dark contrast)
   - `29a-journal-ui.png` (open Journal `EV-00` showing Elena Fischer's framed archival portrait + inline SVG source-type icons)
   - `29a-accusation-ui.png` (open `#case-file` on Bridge with Sarah Morgan showing circular suspect portraits on accusation cards)
   - `29d-map-corridor-ui.png` (standing in `main_corridor` showing the 3-deck cutaway traversal map replacing the old teal placeholder grid!)
   - `29d-map-dialog-ui.png` (opening `#ship-map-dialog` via `Ship Map` button from Mess Hall!)
   - Fix ANY visual glitch, overlapping label, clipped tooltip, contrast issue, or layout bug you spot in those 6 screenshots before finishing!
4. Write a concise verification report (`< 300` words) in `course/evidence/29-ui-and-map/29a-ui-polish-report.md` summarizing all test counts, FPS / 0-console-error verification, and visual checks across all 6 screenshots.

## Strict Scope
- **May edit:** `frontend/static/{index.html,scene.css,dialogue.css,journal.css,case.css,map.css,scene.js,stage.js,player.js,dialogue.js,journal.js,case.js,map.js}`, `tests/test_frontend_*.py`, `course/evidence/29-ui-and-map/`.
- **Do NOT edit** `prompts/`, `docs/status/`, `docs/prompt-log/game-visuals.md`, `frontend/static/rooms/`, `data/`, or `game/`.
- **Do NOT add external network requests** or hardcode room IDs in `stage.js` / `tools/build_room_3d.py`.

Placement: this machine (local).
