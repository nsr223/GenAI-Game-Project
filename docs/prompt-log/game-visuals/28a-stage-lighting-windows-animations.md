# Task 28A: Stage Engine Upgrade — Fixture-Accurate Multi-Lights, Quad Storm Windows & 3D Device Animations

## Goal
Upgrade the pure Three.js SHARP-baked 3D stage (`frontend/static/stage.js`) and room builder (`tools/build_room_3d.py`) so every room can have:
1. **Fixture-accurate multi-lighting (up to 4 lights)** calibrated directly from painted pixel positions (`"px": [u, v]`) via SHARP depth, plus **depth-gradient normal clamping** to eliminate the 2–3 px bright lightning edge artifact on sharp silhouettes (like Mess Hall's tabletop).
2. **Quad / trapezoidal storm `windows`** (in addition to circular `portholes`) so panoramic raked windows (such as Bridge's 4 forward storm windows) show animated ink-and-wash waves, slanting rain, and synchronized `game:lightning` flashes + directional storm lightning cones flooding the room.
3. **Schema-driven 3D `animations`** (pure WebGL shader quads locked in exact 3D SHARP depth, zero drift under parallax, paused under `prefers-reduced-motion`, locked 60 FPS):
   - `radar_sweep` (subtle rotating radar arm + soft fading echo blip)
   - `weather_pulse` (gentle pulsing storm-front / isobar glow)
   - `screen_flicker` (subtle CRT/LCD scanline & soft luminance breathe)
   - `status_led` (tiny soft blinking indicator dot at `px`)
   - `water_ripple` (subtle moving caustic shimmer & rising bubbles for seawater tanks)
4. **Immediate calibration of the 4 kept rooms** (`mess_hall`, `medical_bay`, `crew_quarters`, `cabin_player`) using exact `"px"` fixture positions (plus a subtle `screen_flicker` on `medical_records_terminal`) and full test verification.

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may edit ONLY:**
  - `tools/build_room_3d.py`
  - `frontend/static/stage.js`
  - `frontend/static/rooms/rooms.json` — **ONLY** the entries for `mess_hall`, `medical_bay`, `crew_quarters`, and `cabin_player` (do NOT modify `bridge`, `wet_lab`, `dry_lab`, `editing_room`, `engineering_workshop`, which are being repainted in parallel!)
  - `frontend/static/rooms/{mess_hall,medical_bay,crew_quarters,cabin_player}/scene.json` (rebuilt via `--skip-sharp`)
  - `tests/test_frontend_stage.py`
  - `course/evidence/28-polish/28a-stage-engine-report.md` and verification screenshots `course/evidence/28-polish/28a-*.png`
- **NEVER edit** `prompts/assets/`, `docs/prompt-log/game-visuals.md`, `frontend/scenes.json`, or any assets inside `bridge`, `wet_lab`, `dry_lab`, `editing_room`, `engineering_workshop`.
- **NEVER hardcode any room ID** inside `frontend/static/stage.js` or `tools/build_room_3d.py` (enforced by `test_no_hardcoded_room_ids_in_stage_or_builder`).

## Context to Read First
- `frontend/static/stage.js` (current 60 FPS Three.js 16-bit inverse-depth mesh stage, porthole cutout, storm sea shader, lighting)
- `tools/build_room_3d.py` (current SHARP depth baker, SAM 3 hotspot builder, `build_portholes`)
- `frontend/static/rooms/rooms.json` (`mess_hall`, `medical_bay`, `crew_quarters`, `cabin_player`)
- `tests/test_frontend_stage.py`
- `prompts/assets/rooms/{mess_hall/v10,medical_bay/v1,crew_quarters/v1,cabin_player/v1}.webp` (inspect visually to measure exact `[u, v]` pixel coordinates of every painted bulb/lamp/sconce and Medical Bay's monitor!)

## Detailed Technical Spec

### 1. `tools/build_room_3d.py` (schema-driven, backwards-compatible)
- **Auto-unprojected fixture lights (`build_lights`):**
  - Each entry in `room_cfg.get("lights", [])` may specify EITHER explicit `"pos": [x, y, z]` (backwards-compatible) OR `"px": [u, v]` (pixel coordinates on `2048×960`, plus optional `"z_offset": float` defaulting to `0.08` meters toward the camera so the bulb sits cleanly in front of the wall!).
  - When `"px"` is present, sample median SHARP Gaussian depth within a `20 px` radius of `[u, v]` (fallback to overall median), unproject to Three.js `[x, y, z]`, add `z_offset` to `z` (clamped `< -0.3`), and output `"pos": [round(x, 4), round(y, 4), round(z, 4)]` in `scene.json` while preserving `color`, `radius`, `flicker`, `intensity` (optional float, default `1.0`), and `ambient_tint`.
- **Quad / trapezoid storm windows (`build_windows`):**
  - Read `room_cfg.get("windows", [])` (default `[]`). Each spec has:
    - `"quad_px": [[x0, y0], [x1, y1], [x2, y2], [x3, y3]]` (clockwise or counter-clockwise 4 corners in `2048×960` pixels: TL, TR, BR, BL)
    - `"beam_dir": [dx, dy, dz]` (normalized)
    - `"range": float` (default `5.5`)
  - Sample median SHARP depth along a thin rim band (`±18 px` outside/along the quad edges) to find `z_win`, unproject all 4 corners at `z_win` into 3D `quad: [[x,y,z], ...]`, compute `center` and `size` (`width`, `height`), and output into `scene_doc["windows"]` (always present as a list, `[]` if none).
- **3D device/surface `animations` (`build_animations`):**
  - Read `room_cfg.get("animations", [])` (default `[]`). Each spec has:
    - `"type"`: one of `"radar_sweep" | "weather_pulse" | "screen_flicker" | "status_led" | "water_ripple"`
    - Either `"quad_px": [[x0,y0],[x1,y1],[x2,y2],[x3,y3]]` (TL, TR, BR, BL) OR `"px": [u, v]` + `"radius_px": r` (for `"status_led"` or circular radar!)
    - Optional `"color": [r, g, b]`, `"speed": float` (default `1.0`), `"opacity": float` (default `0.55`).
  - Sample median SHARP depth inside the region (or `16 px` around `px`), nudge `z` slightly toward the camera (`+0.015 m`) so the overlay sits cleanly in front of the displaced mesh with zero z-fighting, unproject to 3D `quad` (4 corners) or `pos` + `radius`, and output into `scene_doc["animations"]` (always present as a list, `[]` if none).

### 2. `frontend/static/stage.js` (locked 60 FPS, zero hardcoded room IDs)
- **Up to 4 lights (`uL0..uL3`):**
  - Expand `makeRoomMeshMaterial` uniforms from 2 lights to **4 lights** (`uL0Pos/Col/Range` through `uL3Pos/Col/Range`).
  - Support `flicker` modes:
    - `"warm_sconce"`: gentle organic warm filament flicker (`±6%` subtle modulation around base strength, scaled by `cfg.intensity ?? 1.0`).
    - `"fluorescent_hum"`: subtle high-frequency cool tube micro-shimmer (`±2.5%` gentle modulation).
    - `"clinical_steady"` / `"steady"`: steady illumination (no flicker, still responds cleanly to ambient/lightning).
  - Keep base light intensity restrained (`~0.28–0.38` scaled by `cfg.intensity ?? 1.0`, `ambient_tint` near `[0.92..1.02]`) so dynamic lighting **reinforces** painted light pools without blowing out or washing out the ink-and-wash albedo!
- **Depth-gradient normal clamping (fixes lightning edge highlight):**
  - In `makeRoomMeshMaterial`'s fragment shader, when computing `N = normalize(cross(pR - pL, pU - pD))`, compute `float jump = max(abs(pR.z - pL.z), abs(pU.z - pD.z));` and blend `N` smoothly toward camera-facing `vec3(0.0, 0.0, 1.0)` when `jump` crosses a depth discontinuity (`smoothstep(0.08, 0.28, jump)`). That keeps curved surfaces and walls richly normal-mapped while eliminating bright 2–3 px edge halos across foreground object silhouettes (like Mess Hall's tabletop) during peak lightning!
- **Quad / trapezoidal storm `windows` (up to 4 windows):**
  - Pass `uWCount` and up to 4 window quads (`uW0..uW3`: center, right-axis, up-axis, half-extents, z, beam_dir, range — or 2D projected quad / 4 UV corners in image space `quad_uv` + `z`!). Using `quad_uv` (normalized `[0..1]` 4 corners of each window on the `2048×960` albedo, plus `z` tolerance `±0.55 m`) makes the point-in-convex-quad test in the fragment shader exact even for **raked / trapezoidal** Bridge windows!
  - Behind every window quad (`z - PORTHOLE_OFFSET_Z`), place a `THREE.PlaneGeometry` (oversized slightly to cover parallax parallax reveal) using `makeStormSeaMaterial()` (with a uniform `uCircular` = `0.0` for rectangular/raked windows so the circular porthole rim vignette isn't drawn inside rectangular panes!).
  - When `portholes.length > 0 || windows.length > 0`, both quiet storm lightning and `game:lightning` events illuminate the storm sea shader AND cast directional lightning beams (`portholeBeamContrib`) from every porthole and window into the room!
- **Lightweight 3D `animations` meshes:**
  - For each entry in `model.animations || []`, create a tiny 2-triangle `BufferGeometry` quad using the 4 lifted 3D corners (`quad`) — or a small billboard/plane quad from `pos` + `radius` for `"status_led"` — with a clean custom `ShaderMaterial` (`transparent: true, depthTest: true, depthWrite: false, blending: THREE.AdditiveBlending` for glowing screens/radar/LEDs, or `THREE.NormalBlending` for subtle water ripples).
  - Keep animations **tasteful and atmospheric** (never garish sci-fi neon! Subtle ink-and-wash instrument feel):
    - `radar_sweep`: faint rotating sweep line with soft trailing wedge + 1–2 muted echo dots inside circular mask.
    - `weather_pulse`: slow pulsing concentric storm-front contour wave.
    - `screen_flicker`: subtle moving scanline + gentle 3–5% CRT/LCD glow breathe.
    - `status_led`: soft radial glow dot blinking gently (with phase offset from `pos.x` so multiple LEDs don't blink in robotic lockstep).
    - `water_ripple`: soft slow undulating caustic sheen + tiny rising micro-bubbles inside the tank quad.
  - Under `prefers-reduced-motion: reduce`, freeze `uTime = 0` on all animations (matching waves & camera).

### 3. Calibrate the 4 kept rooms (`mess_hall`, `medical_bay`, `crew_quarters`, `cabin_player`)
- Visually inspect `prompts/assets/rooms/{mess_hall/v10,medical_bay/v1,crew_quarters/v1,cabin_player/v1}.webp` to measure exact `[u, v]` pixel centers of their actual painted light fixtures:
  - **`mess_hall`**: exact `"px"` of the caged amber sconce bulb (`~[1370, 175]` — verify precisely on `v10.webp`!).
  - **`medical_bay`**: exact `"px"` of the articulated lamp bulb over the pillow + subtle `"screen_flicker"` animation on the diagnostic terminal monitor (`medical_records_terminal`).
  - **`crew_quarters`**: 4 `"px"` warm doorway sconces (front-left, front-right, back-left, back-right) matching the painted corridor fixtures cleanly across depth!
  - **`cabin_player`**: exact `"px"` of the warm bulkhead sconce directly below the porthole (fixing the earlier `z = -2.9` off-wall drift so it sits cleanly on the painted lamp!).
- Rebuild all 4 rooms with `uv run python -m tools.build_room_3d <id> <master> --skip-sharp`.

### 4. Tests & Performance Verification
- Update `tests/test_frontend_stage.py`:
  - Add offline deterministic unit tests for `build_lights` (`"px"` unprojection), `build_windows` (quad lifting), and `build_animations` (quad + LED lifting) in `test_build_room_3d_deterministic_and_cached_offline`.
  - Verify existing tests + a WebGL test covering quad `windows` + `animations` (including `prefers-reduced-motion` freeze!) and zero console errors / zero external requests.
- Profile `mess_hall` and `medical_bay` in headless Chrome Metal (`1440×900`, 2× scale) to confirm **locked ~60 FPS (`>= 55 FPS`)** idle and hovering, `0.0 layouts/s`, and visually capture `course/evidence/28-polish/28a-mess-lightning.png` (confirming the tabletop lightning edge highlight is gone!) and `28a-cabin-lit.png`.
- Run BOTH `uv run pytest -q` and `uv run --with playwright pytest tests/test_frontend_stage.py -q` and ensure 100% pass.
- Write concise report (`< 350` words) in `course/evidence/28-polish/28a-stage-engine-report.md`.

Placement: this machine (local).
