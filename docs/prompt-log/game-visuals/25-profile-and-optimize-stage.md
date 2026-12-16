# Task 25: Profile & Optimize SHARP 3DGS Stage (50% Pruning, 60 FPS & Instant Hover/Click)

## Goal and why
Live play-testing of Prompt 24 (`Mess Hall v10` & `Medical Bay v1`) felt laggy — especially when hovering and clicking objects — and Prompt 24 measured only **8.6–11.5 FPS** in Chrome Metal. Profile the live stage first to measure exact per-frame costs, then eliminate the bottlenecks so both rooms load ~2× faster, run smoothly (~50–60 FPS), and respond instantaneously to hover and clicks while keeping the visual quality of the original paintings and coordinated porthole waves + lightning.

## Context
Read first:
- `frontend/static/stage.js` (focus on lines 317–346, 517–675)
- `frontend/static/scene.css` (lines 107–145)
- `tools/build_room_3d.py`
- `docs/prompt-log/game-visuals/evidence/23a-compress-report.md` (proven 50% edge/depth-weighted pruning formula: `opacity × clamp(area_px, 0.05, 4.0) × (1 + 10·∇RGB + 12·∇²RGB + 20·∇z)`, Morton sorting, SPZ v3 `fb=11` → `7.11 MB`, `39.69 dB`, visually identical even at 2× zoom)
- `tests/test_frontend_stage.py`

Four prime suspects to verify via profiling before changing code:
1. `splat.updateVersion()` at `stage.js:554` runs on **every animation frame**, forcing SparkJS to re-evaluate the 1.18M-Gaussian `dyno` generator every frame.
2. `projectHotspots()` at `stage.js:603-624` mutates `left`, `top`, `width`, `height`, and re-serializes 88 polygon vertices into CSS `--clip-poly` (`clip-path: polygon(...)`) on **every frame**, forcing CSS layout/paint/clip-path thrashing and breaking smooth `:hover`/click hit-testing.
3. Full uncompressed `1.18M` splats (`15.1 MB`) double load time and GPU work vs. `50%` pruned (`590k` splats, `~7.1 MB`).
4. `preserveDrawingBuffer: true` (`stage.js:321, 336`) disables Metal swap-chain optimizations, and `pixelRatio` up to `2` quadruples Retina fill rate.

## Build
1. **Profile BEFORE optimizing (hard measurements):**
   - Run a quick Playwright/Chrome profiling script against `frontend.server` (`1440×900`, Mess Hall & Medical Bay) recording:
     - Room load time (ms)
     - Steady-state FPS & mean/p95 frame time (ms)
     - JS time breakdown per frame: `applyLighting()` (incl. `updateVersion`), `renderer.render()`, `projectHotspots()`
     - Chrome `Performance`/event latency or pointer hover + click response time (ms)
     - DOM style/layout recalculation count per second while idle & hovering.
2. **Optimize all confirmed bottlenecks:**
   - **50% edge/depth-weighted SPZ pruning in `tools/build_room_3d.py`:** add 23A's edge/Laplacian/depth-weighted importance pruning + Morton sort + SPZ v3 `fb=11` as the default (`--keep-ratio 0.5`, still supporting `--keep-ratio 1.0`). Re-export `frontend/static/rooms/mess_hall/scene.spz` and `frontend/static/rooms/medical_bay/scene.spz` (~7.1 MB each, ~590k splats; keep existing cached SHARP/SAM outputs so zero API calls are needed!).
   - **Zero-thrash GPU-composited hotspots (`stage.js`, `scene.css`):**
     - Compute each hotspot button's base `left`, `top`, `width`, `height`, `--clip-poly`, and `.symbol` offset **ONCE** on room attach (and on container resize), using the home camera `(0, 0, 0)`.
     - On each animation frame, move each hotspot button and NPC pin ONLY via GPU-composited `transform: translate3d(dxPx, dyPx, 0)` (computed from the projected 3D anchor shift relative to the home anchor, skipping DOM writes if the shift changed by `< 0.1 px`!). Keep `will-change: transform` cleanly scoped so `:hover`, `:focus-visible`, and clicks are rock-solid with **zero** per-frame CSS layout or `clip-path` rebuilds!
     - Verify that hotspot clicks still hit accurately at `1×` AND `6×` left/centre/right drift in both rooms.
   - **Eliminate per-frame `splat.updateVersion()` choke (`stage.js`):**
     - Keep `dyno` multiplicative normal-mapped lighting for the base room light AND for active lightning flashes, **without** calling `splat.updateVersion()` on every calm frame!
     - Specifically: evaluate `splat.updateVersion()` once on init (baking the base room lighting + porthole glass cutout), and **only** call `splat.updateVersion()` during an active lightning flash (throttled to ~20–24 Hz while `flash > 0.01`, plus one final settle call when `flash` returns to `0`) — and for subtle ambient sconce breathing between lightning strikes, either use cheap `splat.recolor` (verify in profiling that `recolor` does NOT trigger a full generator rebuild!) or a lightweight subtle WebGL/CSS glow on the fixture without rebuilding 590k splats every frame!
     - Keep the animated porthole sea shader (`seaMats` `uTime`/`uLightning`) updating smoothly every frame (it's a single 2-triangle Three.js quad — virtually free!).
   - **WebGL renderer tuning (`stage.js`):**
     - Set `preserveDrawingBuffer: false` in normal play (use `true` only if required by a test query param or verify Playwright `page.screenshot()` already works cleanly with `false`).
     - Cap `renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5))` (check whether `1.5` keeps watercolour ink lines crisp at 1440×900 while boosting FPS).
3. **Profile AFTER on the exact same benchmark** and run verification tests:
   - Run targeted tests while iterating; run `uv run --with playwright pytest tests/test_frontend_stage.py` and `uv run pytest` once at the end.

## Constraints
- Edit only `frontend/static/stage.js`, `frontend/static/scene.css`, `frontend/static/rooms/{mess_hall,medical_bay}/`, `tools/build_room_3d.py`, and `tests/test_frontend_stage.py`.
- Zero external network requests, zero API calls (`--skip-sharp` / cache).
- Keep all Prompt 24 features working: always-on `1×` swell + layered pointer parallax, animated porthole waves, coordinated `game:lightning` cone flash, `:focus-visible` & `:hover` labels, `pointer-events: auto`, double-click guard, WebGL fallback, `prefers-reduced-motion`.
- Stop any temporary server/browser when done.

## Pass/fail checks
1. **Before vs. After profile table:** report exact measured FPS, frame ms, `applyLighting`/render/`projectHotspots` breakdown, click/hover response latency, room load time, and SPZ size for Mess Hall & Medical Bay.
2. **Smooth interactive performance:** steady-state FPS at least **3× higher** than before (target **≥ 45–60 FPS** in Chrome Metal at 1440×900); `projectHotspots()` causes **0** per-frame `clip-path` or `left/top/width/height` mutations during animation; hover/click feels instantaneous.
3. **Visual quality preserved:** inspect before/after centre + lightning screenshots of Mess Hall & Medical Bay confirming crisp ink lines (50% pruned `~7.1 MB`), working animated porthole waves, and coordinated lightning flash.
4. **All tests pass offline:** `uv run --with playwright pytest tests/test_frontend_stage.py` and `uv run pytest` pass with 0 console errors.

## Return
Write a concise report (< 350 words) with the Before/After profiling table and key findings to `course/evidence/25-stage-perf/report.md` (with screenshots alongside it).

Placement: this machine (local), the user named it.
