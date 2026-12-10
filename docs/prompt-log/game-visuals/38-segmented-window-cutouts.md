# Task 38: cut windows and portholes with segmentation masks, not geometry (`codex`, `gpt-6.2-sol`, `medium`)

## Why
The user reports the windows still show the problem Task 37 was meant to fix. Task 37 masked only screen and tank animations; windows and portholes were never in scope. In `frontend/static/stage.js` (room fragment shader, `main()`, about lines 626-639) the painting is discarded:
- Bridge: inside 4 straight `insideQuad` boxes from `windows[].quad_uv`, gated by `abs(P.z - uW*Pos.z) < 0.55`. The painted panes have rounded corners and slanted frames, so the cut does not follow the glass, and the depth gate leaves patches of painted glass.
- Portholes: inside a circle at `radius * 0.96`, gated by `abs(P.z - uP*Pos.z) < 0.45`. It cannot follow the painted inner rim.

The user's direction: one segmentation for both the painting and what shows through it.

Branch `feature/visuals-storm-animations`, uncommitted Task 36/37 work in this worktree. Build on it, do not revert it. Do not commit.

## Part 1: glass masks
- Extend `tools/build_animation_masks.py` (Task 37) or add a sibling so one rerunnable command also segments the **glass** of every window and porthole: the 4 Bridge panes and the porthole(s) of every room whose `scene.json` has `portholes` (mess_hall, medical_bay, wet_lab, dry_lab, cabin_player, cabin_elena, upper_stairs, plus any others found). Use SAM 3 text phrases ("window glass", "porthole glass", ...), box fallback from the existing quad/circle if text fails.
- Mask = glass only, inside the frame/rim, excluding mullions, bolts, rims. Feather 1-2 px inward.
- Store as a channel of the room's `anim_mask.png` (create one where missing) or a separate `window_mask.png`, your choice; reference it from `scene.json` (e.g. `"window_mask": {"src": ..., "channel": n}`), mirrored in `rooms.json` if it carries this data. No hardcoded room IDs in `stage.js` / `tools/build_room_3d.py`.

## Part 2: stage.js
- In the room fragment shader, sample the glass mask at the fragment's image UV (`vUv`) and discard (or alpha-blend over the sea, if blending works with the current opaque room pass) where the mask says glass. Remove the `insideQuad` window test, the porthole circle test, and both depth gates whenever a glass mask is present.
- Keep the old geometric cutouts only as fallback when no mask exists or it fails to load (no console error).
- Make sure the sea plane(s) behind fully cover every masked pixel at all parallax offsets (enlarge the sea quads; Bridge already uses one continuous sea across panes; portholes currently use `radius * 2.7` squares). No room background or clear colour may show through any masked pixel.
- Window light beams (`portholeBeamContrib`) and lightning sync stay as they are.
- Reduced motion must stay byte-identical.

## Constraints
- Edit only: `frontend/static/stage.js`, `frontend/static/rooms/**` (scene.json, rooms.json, mask PNGs), `tools/`, `tests/test_frontend_stage.py`, and the logs below. Do not change albedo images, hotspots, stairs or people anchors.
- fal.ai budget under $0.30. Ask if more is needed.

## Tests and evidence
- Keep `test_bridge_window_cutouts_and_instrument_animation` and `test_animated_porthole_waves_and_game_lightning_sync` green (adjust only sampling coordinates, never weaken thresholds without saying so).
- New tests: mask schema valid and files exist; a pixel just outside the glass mask (on the frame) is identical across two frames; a pixel inside shows moving sea; fallback works without a mask.
- Run `uv run pytest -q` and `uv run --with playwright pytest -q`; report exact counts. FPS at 1440×900 in Bridge and Mess Hall stays about 60.
- Before/after close-up crops into `docs/prompt-log/game-visuals/img/38-*.webp`: a Bridge pane corner and mullion, and the porthole rim in at least Mess Hall, Medical Bay and one cabin. Also save a full 1440×900 after-frame of Bridge and Mess Hall. Look at each crop and state whether the sea edge meets the painted frame with no gap, no painted glass left, and no sea over the frame.
- Log SAM 3 phrases, scores and cost in `prompts/assets/CHANGELOG.md`; report in `docs/prompt-log/game-visuals/evidence/38-report.md`.

## Deliverable
Uncommitted changes in this worktree, the report and crops.
