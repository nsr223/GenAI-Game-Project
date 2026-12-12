# Task 40 · Hotspot markers in view

Task 40: fix the hotspot markers found by the E2E sweep.

Read `AGENTS.md` first. Work in this worktree on branch `feature/visuals-sleeping-rooms` (PR #31). Do not commit.

Findings, from `docs/prompt-log/game-visuals/evidence/e2e/e2e-c-sweep.md` (read it, with its screenshots):
1. **Major:** in 3D at 1440×900, the Dry Lab `lab_internal_door` marker centre sits at x = −1.6 px, off-screen and unclickable. Several more markers clip at the side edges:
   - Wet Lab `wet_lab_door_main` (both sizes) and `lab_internal_door` (1280×720);
   - Dry Lab `dry_lab_viewing_panel`;
   - Room B: Daniel's and the player's berths at 1280×720;
   - Room A: Lucas's and Elena's berths at both sizes.
2. **Minor:** two 3D markers have zero size and are invisible, though their label pills work:
   - Wet Lab `wet_lab_viewing_panel`;
   - the locked Dry Lab → Wet Lab exit.

   Both work in the 2D fallback.

## Goal
At 1440×900 and 1280×720, in 3D and 2D, every marker and its label sit fully inside the visible stage, at least 24 px from each edge. Every marker is visible, and clicking its centre opens the right object or exit.

## Approach
- Find the cause first. Likely candidates:
  - hotspot anchors placed where the 16:10 crop cuts the painting;
  - how `stage.js` places markers for hotspots whose polygon runs off-screen;
  - how markers are created for objects that have no 3D anchor (the zero-size ones).
- Prefer a general fix in `stage.js` (for example, clamp a marker into the safe area, or move it to the visible part of its polygon so it still sits on the object) over hand-moving anchors. Use data changes in `scene.json` only where an anchor is simply wrong.
- Do not repaint anything, and do not change `data/` or the engine.
- No hardcoded room IDs in `stage.js` or `tools/build_room_3d.py`.

## Tests
- Add a Playwright test that, for every room in 3D at 1440×900 and 1280×720, checks every visible marker is inside the safe area, has non-zero size, and hit-tests its own control.
- Run `uv run --with playwright python -m pytest -q` and report exact counts.
- Before/after screenshots of the Dry Lab, Wet Lab, Room A and Room B go in `docs/prompt-log/game-visuals/img/40-*.webp`. Look at them and say whether each marker sits on its object.
- Add a prompt-log entry 40 in `docs/prompt-log/game-visuals.md`, plus a spec file `docs/prompt-log/game-visuals/40-hotspot-markers-in-view.md` holding this prompt.

## Deliverable
Uncommitted changes, test counts, the screenshots, and the root cause in two sentences.
