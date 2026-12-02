# Independent Review: Room Visuals Direction, Process and Code

## Verdicts

- **Idea:** **Stop.** Layered depth-drifting rooms sacrifice lighting, atmosphere and ship proportions for <1 CSS px of parallax while multiplying art work 5–9× over single paintings.
- **Process:** **Inverted and churn-heavy.** Six Codex runs (34.8 M tokens, pushing the scarce weekly budget to 92%) built four successive pipelines before validating one cohesive room aesthetic or ship floorplan, leaving zero finished rooms for the player.
- **Code:** **Solid fallback, heavy debt.** Roughly 2,570 lines of stage, tool and test code plus 913 KB of PixiJS carry three render paths, 255 lines of bundled offline raycasting, obsolete fitters, accessibility regressions and a test hack that disables normal-play parallax.

## Findings (ranked by importance)

1. **Layered cutouts lose atmosphere and currently deliver <1 px of parallax.**
   Single painting `docs/prompt-log/game-visuals/img/16-mess-hall-game.webp` (warm sconce glow, integrated shadows) and `img/09-identities.webp` look far stronger than layered composite `img/18-composite-room-v5.webp` (bare walls, flat neutral-lit cutouts, generic oval shadow at `frontend/static/stage.js:478-488`, no lighting shader). Worse, `layerFraming()` (`stage.js:518-524`) divides edge clearance by `STRESS_DRIFT = 6` (`stage.js:12`) so `?test-drift=6` (`tests/test_frontend_layered_stage.py:236`) never clips sprites. On current Mess Hall sprites (`clearance = 21.8 px`), normal pan collapses to `1.58 px` and parallax to `1.06 px` in export space (**0.89 and 0.60 CSS px** on the 960 px stage).

2. **The layered architecture multiplies art and CV cost without serving the game or rubric.**
   Eight core rooms (4–8 objects each, `data/locations.yaml`) mean ~45–50 coordinated drawings versus 9 paintings. Image models do not trace geometry: empty room v6 widened the back wall ~3% and dropped the floor ~30 px (`prompts/assets/CHANGELOG.md:201`), while in-place objects drifted 86–684 px (`CHANGELOG.md:202`). Keeping geometry as truth demands automatic wall warping (unsent prompt 18) and custom alignment tools—ungraded by the rubric (`docs/summaries/presentation.md:10-17`), which rewards prompt craft, documented iteration and prototype coherence. Meanwhile `cabin_player` (start room) has no art, six rooms use 384 px thumbnails with auto-grid buttons (`frontend/static/art/README.md:13-17`), and four ready v2 portraits remain ungenerated (`CHANGELOG.md:51-77`).

3. **Process churn spent 34.8 M Codex tokens without reaching the player.**
   Entries 14–19 pivoted four times in ~24 hours (`docs/prompt-log/game-visuals.md:113-168`): isometric stage (14, discarded), tilted eye-level (15/15 v2, superseded), single-painting fitter (16, non-automatic and obsolete), layered sprites with four mid-run pivots (17), unsent warp prompt (18) and bulkhead fix (19, resetting Mess Hall to grey-box stand-ins). Narrow pass/fail checks missed real defects: visibility checks produced island cabinets (15 v2), pixel-error checks allowed 25 hand-typed edges in `tools/room_observations/mess_hall.json` and a +93% deeper table (`16-build-report.md:29`), and 6× drift checks crippled 1× parallax.

4. **Dead leftovers and multi-path bloat weigh down `stage.js`, `tools/` and `rooms/`.**
   - `frontend/static/vendor/pixi/pixi.min.mjs` adds **913 KB** (larger than all 624 KB of `frontend/static/art/`) for one quad and four sprites.
   - `stage.js` (853 lines) bundles three render paths (`441-476/626-653`, `348-374`, `590-598`), **255 lines of export-only raycasting** (`57-311`), redundant `renderer.render(mesh)` (`622`), unconditional `layerFraming([])` (`600`), and UV-clamping ±3 px sway (`537-540, 704`).
   - `frontend/static/rooms/painting.js:1-46` + `stage.js:323-337` spawn 1–2 Web Workers per room entry to hide 404 probes; `scene.js:99-103,153-156` rebuilds WebGL on every roster/item change.
   - Obsolete leftovers: empty `frontend/static/iso/`, `tools/fit_room.py` (411 lines) + `tools/room_observations/mess_hall.json` (83 lines), five pre-prompt-19 fitted files in `rooms/mess_hall/` (~436 KB), superseded 768×1024 `guides/*-guide.png` (`stage.js:296-302`, 32 files in `mess_hall/`), and unused `"finish"` keys (`layouts.json:24,34,44,54`).

5. **Hardcoded geometry and accessibility defects.**
   - `stage.js:466,469` and `tools/place_sprite.py:95-96` assume the `y`-min face is front, misplacing shadows and breaking alignment checks on side-wall furniture (`medical_exam_station`) or non-`y0` doorways; `stage.js:644` mixes `scaleX`-scaled `shade.width` with unscaled `36`; `place_sprite.py:55-62` caps room-sized shifts at ±4 px.
   - `scene.css:110,116-117` hides `.hotspot-label` even on `:focus-visible`, leaving keyboard users an unlabelled `+` dot. `scene.css:124` sets `pointer-events: none` on `.stage-sprite` buttons (breaking touch-to-explore screen readers); `stage.js:818` synthetic `.click()` bypasses `player.js:325`'s double-click guard; `.stage-pin` `title` (`stage.js:549`) never shows (`scene.css:103`).

6. **Stage tests are brittle and mostly skipped.**
   `uv run pytest` yields `169 passed, 22 skipped`—17 of 30 stage tests skip without Playwright (absent from `pyproject.toml`). Browser tests string-patch `stage.js` (`test_frontend_iso_stage.py:395`, `test_frontend_layered_stage.py:200-222`), assert obsolete `PAINTED_CENTRES` (`iso_stage.py:22-28`) and hardcode floor columns (`iso_stage.py:159`). Only the YAML ID check (`iso_stage.py:32`) and fallback test (`iso_stage.py:389`) merit keeping.

## What to Do Next

1. **Generate 9 cohesive single-image rooms + the 4 ready v2 portraits via OpenAI API, and map hotspots in `frontend/scenes.json`.** Reuse the v4 single-painting style (plus `09-identities` fixes) for `cabin_player` and all 8 core rooms (~$1, zero Codex tokens); place boxes in `scenes.json` (2 min/room) and show `.hotspot-label` on `:focus-visible`/`:hover`.
2. **Replace PixiJS with optional ~20-line CSS sway/pan (or static `<img>`).** A 104%-wide `#room-image` with gentle CSS drift gives ship-at-sea motion without tearing, WebGL risk or accessibility regressions.
3. **Document the pivot for the rubric.** Log measured model limits (25–45 px outline drift, 86–684 px placement drift, <1 px parallax) as justified iteration for criteria 2 and 4.

**Drop:** Prompt 18 (warping), layered sprites, `vendor/pixi/`, `stage.js`, `rooms/`, `iso/`, `tools/{fit_room,place_sprite}.py`, `tools/room_observations/`, and both stage test files (keep one `scenes.json`-vs-YAML check; preserve prompt/asset logs).

## Uncertainties

- **Live browser feel:** Playwright is absent from `uv`, so I verified static tests (`169 passed, 22 skipped`), code and screenshots rather than live rendering.
- **Presentation goals:** If a WebGL demo is wanted for criterion 4, keep single-painting Mess Hall v4 as one showcase rather than scaling layered sprites across eight rooms.
- **Dense rooms:** Crew Quarters (8 doors) or Wet Lab (8 objects) may have tight boxes in `scenes.json`; inline SVG polygons over `<img>` handle overlap without WebGL.
