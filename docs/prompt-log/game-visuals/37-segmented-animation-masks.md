# Task 37: clip room animations to segmented shapes instead of rectangles (`codex`, `gpt-6.2-sol`, `medium`)

## Why
Task 36's animations sit on flat rectangular quads in front of the room mesh with a thin straight border fade. In the live game you can see the rectangle edges: they cut across painted bezels, tank rims, straps and objects in front. The user's direction: segment the painted room and show the animation only inside the segmented shape. Use **one segmentation for both** the painting and the animation, so their edges always match.

Branch: `feature/visuals-storm-animations` (Task 36 changes are uncommitted in this worktree; build on them, do not revert them). Do not commit.

## Part 1: segment the animated surfaces (SAM 3 on fal.ai, `FAL_KEY` from `.env`)
- For every room whose `scene.json` has a bounded animation (`water_ripple`, `radar_sweep`, `weather_pulse`, `diagnostic_trace`, `screen_flicker`), segment the exact visible surface it belongs to in that room's `albedo.webp`: screen glass inside the bezel, water inside the tank glass. Exclude bezels, frames, rims and anything in front (bottles, straps, hands, cables).
- Use the same method as the earlier SAM 3 work logged in `prompts/assets/CHANGELOG.md` (search "SAM 3"): text phrases, about $0.005 per phrase. If a phrase finds nothing, try 2–3 alternatives, then fall back to a box prompt from the existing quad's projected pixel rectangle. Report any surface that still fails; do not hand-paint masks.
- Feather each mask 2–3 px inward. Pack a room's masks into one `frontend/static/rooms/<room>/anim_mask.png` at the albedo's resolution or half of it (one channel per animation slot, up to 4; more than 4 → a second file). Reference the file and channel from each animation entry in `scene.json` (e.g. `"mask": {"src": "anim_mask.png", "channel": 0}`) and mirror it in `rooms.json` if that file carries animation data.
- Generate masks with a script under `tools/` so it can be rerun. No hardcoded room IDs in `stage.js` or `tools/build_room_3d.py` (`test_no_hardcoded_room_ids_in_stage_or_builder`).

## Part 2: use the mask in `stage.js`
- Clip each bounded animation by its mask in **image space**: for each fragment, project its world position back to the room image's pixel coordinates (the inverse of the existing depth unprojection, same `uFocalPx`/`uImgSize`) and multiply alpha by the mask sample. The rectangular quad then only defines a bounding area; the visible edge is the mask edge.
- If a quad is too small for its mask, enlarge the quad to cover the mask's bounding box plus a margin. Do not shrink the visible animation.
- Alternative the user also accepted: cut the masked pixels out of the room texture and draw the animation behind. Choose this only if image-space clipping cannot work; explain why in the report.
- Unbounded effects (`steam_wisp`, `dust_motes`) get no mask: fade them smoothly to 0 well inside the quad on every side (steam also at the bottom, motes radially by about r = 0.9) so no straight edge is ever visible. Steam should start just behind the rim of its pot or carafe so the rim hides its base.
- No mask file, or the mask fails to load → animation renders as today (graceful fallback, no console error).
- Keep reduced-motion behaviour (`uTime == 0` must stay byte-identical).

## Constraints
- Edit only: `frontend/static/stage.js`, `frontend/static/rooms/**` (`scene.json`, `rooms.json`, new `anim_mask.png`), `tools/` (new mask script, `build_room_3d.py` if the schema needs it), `tests/test_frontend_stage.py`, and the logs below.
- Do not change hand-tuned stair polygons, `people` anchors, hotspots or albedo images.
- Budget: under $0.50 of fal.ai calls. Stop and ask if you need more.

## Tests and evidence
- Add tests: mask schema is valid and each referenced file/channel exists; with a mask, pixels just outside the mask but inside the old quad do not change between frames (no rectangle edge), while pixels inside still animate.
- Run `uv run pytest -q` and `uv run --with playwright pytest -q` (Chrome ANGLE Metal). Report pass/fail counts exactly.
- FPS at 1440×900 in Bridge and Wet Lab must remain about 60.
- Close-up crops (WebP, 1440 wide source) of Wet Lab tanks, Bridge radar/weather screens, Medical Bay terminal, Editing Room laptop, Mess Hall steam and dust, before vs after, into `docs/prompt-log/game-visuals/img/37-*.webp`. Look at them yourself and state for each whether any straight edge is still visible.
- Log: SAM 3 phrases, scores and cost per room in `prompts/assets/CHANGELOG.md`; report in `docs/prompt-log/game-visuals/evidence/37-report.md`.

## Deliverable
Uncommitted changes in this worktree, the report, and crops. Report what passed, what didn't, and any surface whose mask needed a fallback.
