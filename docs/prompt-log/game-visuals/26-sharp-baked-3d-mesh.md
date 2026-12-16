# Task 26: Replace Live SparkJS 3DGS with SHARP-Baked 3D Mesh in Pure Three.js (60 FPS)

## Goal and why
Direct on-screen Chrome Metal bisection proved that live SparkJS Gaussian Splat rasterization (590k overlapping translucent splats) is GPU fill-rate bound at **19 FPS (`52 ms/frame`)** even bare with no hotspots, sea quad, or `dyno`, while hovering a hotspot with CSS `filter: brightness(1.3)` pushed it to **18.5 FPS (`75 ms` p95)** — whereas pure Three.js rendering an opaque mesh ran at a locked **60.5 FPS (`16.5 ms`, `p95 = 16.8 ms`)**.

Replace live SparkJS splat rendering in the browser with a **SHARP-baked 3D metric mesh in pure Three.js** (zero SparkJS at runtime!):
- Keep **Apple SHARP offline** (`tools/build_room_3d.py`) to extract each room's exact 3D metric geometry, baking a compact **16-bit inverse-depth PNG (`depth.png`)** + crisp **`albedo.webp`** (`~0.5–1 MB` total per room instead of `7–15 MB` `.spz`).
- Render each room in pure Three.js as a dense **opaque displaced 3D metric mesh** (`256×128` grid, 0% overdraw → **locked 60 FPS** and **< 150 ms room loads**), keeping **every visual feature**:
  - always-on `1×` ocean swell + stronger damped pointer 3D parallax (grounded feet & cabinets, zero floor sliding),
  - animated ink-and-wash stormy sea + slanting rain behind each porthole's circular glass cutout,
  - **per-pixel 3D normal-mapped multiplicative lighting** running smoothly every frame (warm sconce flicker, clinical exam lamp, and forward-directed porthole lightning cone synced with `audio.js`'s `game:lightning` / thunder events),
  - GPU-composited `translate3d` 3D-projected hotspots without CSS `filter` hover stalls.

## Context
Read first:
- `frontend/static/stage.js` (current Three.js stage, porthole sea shader, camera swell/pointer physics, `translate3d` hotspots, `game:lightning` listener)
- `frontend/static/scene.css` (lines 60–150 — notice line 66 `.hotspot:hover { filter: brightness(1.3); }` which caused +11.5 ms/frame hover slowdown!)
- `frontend/static/scene.js` and `frontend/static/index.html` (importmap)
- `tools/build_room_3d.py`
- `frontend/static/rooms/mess_hall/scene.json` and `frontend/static/rooms/medical_bay/scene.json`
- `tests/test_frontend_stage.py`

## Build
1. **Bake SHARP metric 16-bit depth in `tools/build_room_3d.py` (no `.spz` output needed):**
   - Keep running `/tmp/sharp-exp/.venv/bin/sharp` (using existing cached `.ply` files — zero API calls needed!) to obtain the room's metric 3D point cloud (`x, y, z`, `opacity`, `focal_px`).
   - Bake `frontend/static/rooms/<room_id>/depth.png` (`1024×480` 16-bit grayscale PNG):
     - Project opaque SHARP Gaussians (`opacity > 0.25`) into the `1024×480` grid via fast NumPy scatter-min / front-most percentile `z` (taking the visible surface depth `z > 0.2`), fill any tiny unprojected holes via nearest-valid dilation, and apply gentle edge-preserving smoothing (e.g. small 3×3 median + light bilateral pass so walls/floor/tabletop have smooth normals without jagged ridges while preserving crisp object boundaries).
     - Encode inverse depth `u = (1/z - 1/z_max) / (1/z_min - 1/z_max)` in `[0, 65535]` (higher = closer to camera) as a 16-bit grayscale PNG (`depth.png`), and record `z_min` and `z_max` in `scene.json`.
   - Save `<master_image>` as crisp `frontend/static/rooms/<room_id>/albedo.webp` (`2048×960`, WebP quality 92; also keep or point `fallback` to `albedo.webp` / `fallback.webp`).
   - Keep the existing SAM 3 + median-SHARP-depth 3D hotspot/anchor extraction intact!
   - Update `scene.json` (`version: 2`, `albedo: "albedo.webp"`, `depth: "depth.png"`, `z_min`, `z_max`, `fallback`, `size`, `focal_px`, `target_z`, `lights`, `portholes`, `hotspots`, `people`).
   - Re-run `tools/build_room_3d.py` (using cached SHARP/SAM outputs) for **Mess Hall v10** and **Medical Bay v1**, and remove the old `scene.spz` files.
2. **Remove SparkJS from vendored dependencies & importmap:**
   - Delete `frontend/static/vendor/spark/spark.module.js` (and `addons/postprocessing/Pass.js` if unused); keep pinned `three@0.180.0` (`three.module.js`, `three.core.js`) offline in `frontend/static/vendor/spark/` (or keep folder name so importmap stays clean and update `README.md` checksums). Remove `@sparkjsdev/spark` from `frontend/static/index.html` importmap.
3. **Pure Three.js 3D Metric Mesh Stage (`frontend/static/stage.js` & `scene.css`):**
   - Decode the 16-bit grayscale `depth.png` cleanly in pure JS (via `DecompressionStream("deflate")` + PNG unfiltering → `RG8` `THREE.DataTexture` with `NearestFilter` and manual bilinear decoding in GLSL for full 16-bit precision!).
   - Build a `THREE.PlaneGeometry(1, 1, 256, 128)` with custom `ShaderMaterial`:
     - **Vertex shader:** sample 16-bit inverse depth `d(u, v)` → exact metric `z = -1.0 / mix(1.0 / zMax, 1.0 / zMin, d)` → exact SHARP world coordinates `x = (u - 0.5) * imgW * (-z / focalPx)`, `y = (0.5 - v) * imgH * (-z / focalPx)`. Set `vWorldPos` and `vUV`.
     - **Fragment shader:**
       - For each porthole in `scene.json`, discard pixels inside the circular inner glass disk (`length(vWorldPos.xy - p.xy) < p.radius * 0.96 && abs(vWorldPos.z - p.z) < 0.45`) so the animated ink-and-wash stormy sea quad (`0.15 m` behind the glass, `renderOrder` behind the room mesh) shines through with true 3D rim parallax!
       - Compute smooth 3D surface normals `N` per pixel from central differences of the 16-bit depth texture (exact 3D world positions `pR, pL, pU, pD`, `N = normalize(cross(pR - pL, pU - pD))`, facing camera).
       - Apply **multiplicative 3D normal-mapped lighting** EVERY frame at 60 FPS:
         - Gentle organic warm sconce flicker (`warm_sconce` in Mess Hall) and subtle steady clinical exam lamp (Medical Bay) — smooth every single frame with ZERO lag!
         - Forward-directed porthole lightning cone beam (`gate * cone * att * N·L`) synchronized with the exterior porthole sea flash and `audio.js`'s `game:lightning` / thunder event!
       - Clamp slight grazing-angle silhouette stretching subtly if needed (or verify clean visuals at normal `1×` swell + pointer parallax).
   - **Camera motion:** keep the exact always-on `1×` ocean swell (`±2.2 cm` H, `±1.2 cm` V) + smoothly damped pointer parallax (tune pointer parallax slightly cleaner if needed, e.g. `±4.5–5.5 cm` H, `±2.2–2.5 cm` V so single-mesh edges stay razor-clean with zero rubber-band artifacts while still feeling richly 3D!), `prefers-reduced-motion: reduce`, and `?test-drift=6` for tests.
   - **Fix hover slowdown in `scene.css`:** explicitly set `filter: none;` on `.scene.eye-level-room #hotspots .hotspot:hover` (keeping crisp outline/background highlight without triggering a full-layer CSS filter pass over WebGL!).
   - Keep `renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5))`, `preserveDrawingBuffer: false`, GPU-composited `translate3d` hotspots (`0` layouts/s), `:focus-visible` & `:hover` labels, `pointer-events: auto`, double-click guard, and `fallback.webp` WebGL fallback.
4. **Update tests & verify performance:**
   - Update `tests/test_frontend_stage.py` for the `version: 2` baked mesh manifest (`albedo.webp` + `depth.png`, zero SparkJS/SPZ dependency).
   - Measure **real FPS (both idle and hovering `mess_table`), mean/p95 frame time, room load time, click latency, and total asset size** in Chrome Metal (`1440×900`, `2×` scale) for both Mess Hall v10 and Medical Bay v1.
   - Capture centre, pointer-shifted (`1×` / `3×` / `6×`), and `game:lightning` screenshots for both rooms and inspect them visually to confirm clean edges, animated waves, crisp 3D normal-mapped lighting, and zero console errors.
   - Run `uv run --with playwright pytest tests/test_frontend_stage.py` and `uv run pytest` once cleanly at the end.

## Constraints
- Edit only `frontend/static/`, `tools/build_room_3d.py`, and `tests/test_frontend_stage.py`.
- Zero external network requests, zero paid API calls (reuse cached SHARP/SAM outputs).
- No SparkJS or `.spz` files left in `frontend/static/`.
- Stop any temporary server/browser when done.

## Pass/fail checks
1. **Locked 60 FPS & instant hover/click:** steady FPS **≥ 55 FPS** (mean `< 18 ms`) in Chrome Metal at `1440×900` BOTH idle and while hovering `mess_table`; `0.0` layouts/s; room load `< 300 ms`; total room assets (`albedo.webp` + `depth.png` + `scene.json`) **< 1.5 MB/room**.
2. **Visual & 3D quality:** screenshots of Mess Hall v10 & Medical Bay v1 at centre, pointer-drift, and `game:lightning` show crisp watercolour, grounded furniture (0 floor sliding), animated porthole waves behind the brass rim, and smooth 3D normal-mapped sconce + lightning cone.
3. **Hotspots, accessibility & fallback:** all 4 Mess Hall + 4 Medical Bay objects click accurately across drift; bare-wall clicks trigger 0 actions; `:focus-visible`/hover labels work; WebGL failure restores fallback image; `prefers-reduced-motion` freezes motion & waves; 0 external requests; 0 console errors.
4. **Full offline tests pass:** `uv run --with playwright pytest tests/test_frontend_stage.py` and `uv run pytest` pass.

## Return
Write a concise report (< 350 words) with the Before (SparkJS) vs. After (SHARP-baked 3D mesh) metrics table and screenshots in `course/evidence/26-baked-mesh/report.md`.

Placement: this machine (local), the user named it.
