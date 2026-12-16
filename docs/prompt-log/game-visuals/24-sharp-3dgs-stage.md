# Task 24: Production Apple SHARP 3DGS Stage, Animated Porthole Sea, 3D Hotspots & Cleanup

## Goal and why
Experiments 22A, 22B, 23A and 23B proved that **Apple SHARP 3D Gaussian Splatting** paired with SparkJS **`dyno` multiplicative normal-mapped lighting** solves every failure of the previous PixiJS layered pipelines: furniture stays physically bolted to floor rivets and side walls in real 3D, watercolour and ink linework remain untouched with zero inpaint halos, and new rooms require only one master painting plus ~20 s of local SHARP inference ($0.00 API cost).

Replace the legacy PixiJS/layered/fitted stage stack with one clean, offline **Three.js + SparkJS** 3DGS stage shipping **Mess Hall v10** (back-wall porthole) and **Medical Bay v1** live in the playable game, with:
- full-quality uncompressed SPZ v3 splats (keep the original 1.18M Gaussians, no pruning by default),
- animated ink-and-wash stormy waves + slanting rain behind each room's porthole glass, synchronized with a forward-directed lightning light cone into the room and `audio.js`'s thunder events,
- 3D-projected clickable hotspots,
- accessibility fixes from the independent review (`20-review-report.md`),
- full cleanup of PixiJS and all obsolete raycaster/fitter/sprite/inpaint code and experiment scratch assets.

## Context
Read first:
- `AGENTS.md`, `docs/summaries/canon.md`
- `docs/prompt-log/game-visuals/evidence/20-review-report.md` (accessibility & debt findings to fix)
- `frontend/static/scene.js`, `frontend/static/scene.css`, `frontend/static/player.js`, `frontend/static/audio.js`, `frontend/static/index.html`, `frontend/scenes.json`
- `frontend/static/rooms/experiments/sharp-rooms/index.html` (working SparkJS 2.4.0 + `dyno` multiplicative `N·L` lighting reference)
- `prompts/assets/rooms/mess_hall/v10.webp` and `prompts/assets/rooms/medical_bay/v1.webp`
- Local SHARP CLI is installed at `/tmp/sharp-exp/.venv/bin/sharp`. Keys `FAL_KEY` (for cached SAM 3 hotspot masks) are in `.env` (never print secret values).

## Build
1. **Vendor Three.js + SparkJS offline (`frontend/static/vendor/spark/`):**
   - Download pinned `three@0.180.0` (`three.module.js`) and `@sparkjsdev/spark@2.4.0` (`spark.module.js`, plus any auxiliary assets/wasm if not inlined) into `frontend/static/vendor/spark/` and wire imports in `stage.js` so the app makes **zero external CDN/network requests** at runtime. Record the exact versions and SHA-256 checksums in `frontend/static/vendor/spark/README.md`.
2. **One-command 3D room builder (`tools/build_room_3d.py`):**
   - Command: `uv run python -m tools.build_room_3d <room_id> <master_image>` (supports `--skip-sharp` / cache so reruns with unchanged inputs make zero API calls and produce deterministic outputs).
   - Runs `/tmp/sharp-exp/.venv/bin/sharp` on `<master_image>` to produce the **full-quality original SPZ v3** (`frontend/static/rooms/<room_id>/scene.spz`, no pruning unless `--keep-ratio` is explicitly passed; keep the `.ply` only in `/tmp/` or cache, not committed in `frontend/static/`).
   - Encodes `<master_image>` as `frontend/static/rooms/<room_id>/fallback.webp` (used when WebGL is unavailable).
   - Generates clickable 3D hotspots: uses cached SAM 3 (`fal-ai/sam-3/image`) masks from each object's noun phrases in `frontend/static/rooms/rooms.json` (matching multi-instance detections via normalized hint boxes or layout boxes, no hardcoded room IDs in code), simplifies each mask into a clean 2D polygon + bounding box, and samples the **median 3D `(x, y, z)` depth directly from the SHARP `.ply` Gaussians** inside that mask!
   - Writes `frontend/static/rooms/<room_id>/scene.json` containing:
     - `version: 1`, `splat: "scene.spz"`, `fallback: "fallback.webp"`, `size: [2048, 960]`, `focal_px`, `target_z`
     - `lights`: per-room 3D fixture lights (position in meters, RGB color, radius, flicker profile)
     - `portholes`: optional list of `{x, y, z, radius, beam_dir}` (3D center/radius of the inner glass opening and forward unit direction into the room)
     - `hotspots`: `{ <object_id>: { anchor: [x, y, z], depth_z, box: [x0, y0, x1, y1], polygon: [[x, y], ...] } }`
     - `people`: optional `{ <npc_id>: [x, y, z] }` in clean open room space (ensure Thomas Blake's pin in Mess Hall sits in open space — e.g. beside the dining table — NOT covering the cork noticeboard!).
   - Run `tools.build_room_3d` on **Mess Hall v10** (`prompts/assets/rooms/mess_hall/v10.webp`) and **Medical Bay v1** (`prompts/assets/rooms/medical_bay/v1.webp`), and point `frontend/scenes.json` fallback images for `mess_hall` and `medical_bay` to their new master paintings if appropriate (keeping all existing rooms intact).
3. **Production SHARP 3DGS stage (`frontend/static/stage.js`, `scene.js`, `scene.css`, `audio.js`):**
   - **Room discovery (no hardcoded room IDs):** `stage.js` checks `frontend/static/rooms/<room_id>/scene.json`. Rooms without `scene.json` keep their existing flat `<img>` + `scenes.json` hotspot UI untouched.
   - **Camera motion:** subtle, grounded 1× pointer parallax (`±2.2 cm` H, `±1.2 cm` V, clamped smoothly, with `?test-drift=6` still supported for automated stress testing) plus gentle storm ship-sway. Respect `prefers-reduced-motion: reduce` (static camera, static waves, no flicker) and pause rendering when `document.hidden` is true.
   - **Coordinated animated porthole sea + directional lightning:**
     - For each porthole in `scene.json`: in SparkJS `dyno`, set `opacity = 0` for Gaussians strictly inside the inner circular glass disk (`length(P.xy - porthole.xy) < radius` near `porthole.z`), keeping the 3D brass porthole rim and bolts intact.
     - Place a Three.js shader quad ~`0.15 m` behind the glass rendering a **stylized ink-and-wash stormy sea** (rolling waves, pale foam crests, slanting rain, dark indigo sky matching the room palette, giving real 3D parallax behind the brass rim as the camera drifts!).
     - Use SparkJS `dyno` **multiplicative normal-mapped 3D lighting** (`dyno.gsplatNormal(gsplat)` + `rgb * (ambient + addLight * N·L)`) for each room's fixture light (gentle warm sconce flicker in Mess Hall; quiet steady/subtle clinical exam lamp in Medical Bay) **AND** a **forward-directed lightning cone beam** emerging *out* of each porthole along `beam_dir` onto the floor and furniture (NOT a glowing halo sideways onto the flat wall behind the porthole!), driven by the exact same `uLightning` uniform that flashes the storm sky outside the glass!
     - **Audio sync (`frontend/static/audio.js`):** when `audio.js` triggers a `"thunder"` random event, dispatch `document.dispatchEvent(new CustomEvent("game:lightning", {detail: {room}}))` immediately and play the thunder audio ~250 ms later so lightning precedes thunder naturally; `stage.js` listens to `game:lightning` (and also triggers occasional quiet visual lightning in rooms with portholes if audio is muted).
   - **3D-projected hotspots & accessibility fixes (from `20-review-report.md`):**
     - Project each object's 3D `anchor` and polygon/box through the live Three.js `camera` every frame so clickable buttons and `+` markers stay locked to the painted objects across drift.
     - **Fix all Review 20 accessibility regressions:**
       1. Show `.hotspot-label` clearly on BOTH `:focus-visible` and `:hover` for every stage hotspot (keyboard users never see an unlabelled `+` dot).
       2. Keep stage hotspot `<button>` elements directly interactive (`pointer-events: auto`, clipped/shaped cleanly or hit-tested without `pointer-events: none` breaking touch-to-explore screen readers) and do **not** bypass `player.js:325`'s `event.detail > 1` double-click guard with synthetic `.click()`.
       3. Keep off-screen exits (such as `main_corridor` behind the camera) cleanly docked along the bottom edge strip as accessible buttons.
       4. In `scene.js`, avoid tearing down and rebuilding the WebGL stage when staying in the same room (`!changed`) if only inspection state/roster changes; update pins/buttons in place instead.
     - **Graceful fallback:** if WebGL fails, context is lost, or `.spz` fails to load, cleanly fall back to `fallback.webp` + flat hotspots with zero uncaught errors.
4. **Cleanup of obsolete code & experiment scratch:**
   - Remove PixiJS (`frontend/static/vendor/pixi/`), empty `frontend/static/iso/`, `frontend/static/rooms/export.html`, `frontend/static/rooms/painting.js`, `frontend/static/rooms/preview.html`, `frontend/static/rooms/layouts.json` (if superseded by `rooms.json` / `scene.json`), `frontend/static/rooms/experiments/`, legacy `mess_hall/` and `medical_bay/` guide/object/sprite/layer/fitted files, `tools/fit_room.py`, `tools/place_sprite.py`, `tools/layer_room.py`, `tools/room_observations/`, and `tests/fixtures/layer_room/`.
   - **Preserve** all prompt logs (`docs/prompt-log/`), `prompts/assets/`, and `course/evidence/` completely untouched!
   - Update stage tests (`tests/test_frontend_stage.py`, removing obsolete PixiJS/layered test files) so every test runs **100% offline** (no external network, no real API calls) and validates: YAML object/exit ID match, offline vendor loading, 3D hotspot clicks across drift positions (left/centre/right at 1× and 6×) for BOTH Mess Hall and Medical Bay, bare-wall clicks trigger nothing, animated porthole shader & `game:lightning` sync, `:focus-visible` label visibility, WebGL fallback, reduced-motion, no hardcoded room IDs, and deterministic `tools.build_room_3d` cache/fixture tests.

## Constraints
- Edit only `frontend/static/`, `frontend/scenes.json`, `tools/`, and `tests/`.
- No changes to `game/`, `backend/`, `data/`, `pyproject.toml`, `docs/prompt-log/`, `prompts/assets/`, or `course/evidence/` (except your own report in `course/evidence/24-sharp-stage/`).
- Zero external CDN/network requests at runtime or during tests.
- Keep the original full-quality SPZ splats (~15 MB per room, no default pruning).
- Stop any temporary server/browser before finishing.

## Pass/fail checks
1. **Zero external network requests:** confirm in headless Chrome that loading Mess Hall and Medical Bay makes 0 requests outside `127.0.0.1` and logs 0 console/page errors.
2. **Both rooms live in the game:** capture 1440 × 900 screenshots of **Mess Hall v10** and **Medical Bay v1** inside the real player UI (`frontend.server`) at centre, 6× left/right, and during a `game:lightning` flash (confirming waves animate across two time-separated frames, porthole glass flashes in sync with the directional floor/furniture beam, Thomas Blake's pin does not cover the noticeboard, and furniture stays grounded).
3. **3D hotspot hit testing:** clicks on every object in **Mess Hall** (4 objects including noticeboard) and **Medical Bay** (4 objects) trigger the exact expected inspect action at drift left, centre, and right (both 1× and 6×); bare-wall clicks trigger nothing; `main_corridor` exit works.
4. **Accessibility & fallback:** `:focus-visible` displays the `.hotspot-label` on stage buttons; `pointer-events` is not `none` on interactive buttons; double-click guard is intact; forced WebGL failure falls back cleanly to `fallback.webp` with working hotspots; `prefers-reduced-motion: reduce` freezes drift and waves.
5. **Cleanup & full offline test suite:** `frontend/static/vendor/pixi/`, `frontend/static/rooms/experiments/`, and obsolete tools are gone; `uv run pytest` passes 100% offline (and report Playwright browser test count + full suite count).

## Return
Write a concise report (< 400 words) with the pass/fail table, measured load times & FPS, screenshots, and the one-line command to add a new room to the game in `course/evidence/24-sharp-stage/report.md`. Stop after two failed fixes of any check and report it.

## Mid-run update (Erik, 2026-12-02)
- **Camera motion:** keep a continuous, subtle **1× ocean-swell parallax** running at all times even when the pointer is idle (`~±2.2 cm` H, `~±1.2 cm` V), and add a **stronger, smoothly damped pointer parallax** (`~±5.5–6.5 cm` H, `~±2.5–3.0 cm` V) when moving the pointer over the scene, easing back to the always-on 1× swell when the pointer leaves. Keep `prefers-reduced-motion` freezing all motion and `?test-drift=6` deterministic for tests.

Placement: this machine (local), the user named it.
