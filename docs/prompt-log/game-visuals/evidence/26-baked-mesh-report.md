# Task 26 — SHARP-Baked 3D Mesh Stage Report

Replaced live SparkJS Gaussian Splat rasterization with a **SHARP-baked 16-bit inverse-depth 3D metric mesh** (`256×128` grid) rendered in pure Three.js (`0.180.0`, zero SparkJS/.spz at runtime).

## Changes
- **`tools/build_room_3d.py`:** Removed `.spz` encoding; added `bake_depth_map()` (scatter-min projection of opaque SHARP Gaussians `opacity > 0.25` into `1024×480`, 8-neighbor dilation, `3×3` median + `5×5` inverse-depth bilateral pass) to emit 16-bit grayscale `depth.png`, `albedo.webp` (`2048×960`, quality 92), and `version: 2` `scene.json` (`z_min`, `z_max`).
- **`frontend/static/stage.js`, `index.html`, `scene.css`:** Removed `@sparkjsdev/spark` and `spark.module.js`; added pure-JS 16-bit PNG decoder (`DecompressionStream("deflate")` → `RG8` `DataTexture` with bilinear GLSL decoding), displaced 3D metric mesh shader with porthole glass cutout, per-pixel central-difference 3D normals, per-frame warm sconce flicker, clinical lamp, and `game:lightning` cone beam; set `filter: none` on `.scene.eye-level-room #hotspots .hotspot:hover`.

## Before (SparkJS) vs. After (SHARP-Baked 3D Mesh)
*Chrome Metal, `1440×900`, `device_scale_factor=2`:*

| Metric | Mess Hall (Before) | Mess Hall (After) | Medical Bay (Before) | Medical Bay (After) |
|---|---:|---:|---:|---:|
| Room Assets | 7.04 MB SPZ | **970.8 KB** | 6.85 MB SPZ | **1039.5 KB** |
| Room Load (E2E / Assets) | 1883.7 ms | **463.9 ms** (~22 ms) | 1089.9–3003.9 ms | **328.2 ms** (~7 ms) |
| Idle FPS (Mean / p95) | 19.3–25.0 (40–52 / 59–116 ms) | **60.0 FPS (16.67 / 16.7 ms)** | 16.0–22.2 (45–63 / 75–158 ms) | **60.0 FPS (16.67 / 16.8 ms)** |
| Hover FPS (Mean / p95) | ~18.5 FPS (75 ms p95) | **60.0 FPS (16.67 / 16.8 ms)** | — | **60.0 FPS (16.67 / 16.7 ms)** |
| Click Latency | 4.1 ms | **15.4 ms** | 4.5 ms | **17.5 ms** |
| Layouts / sec | 0.0 /s | **0.0 /s** | 0.0 /s | **0.0 /s** |
| Console Errors | 0 | **0** | 0 | **0** |

## Screenshots
- Mess Hall: [centre](./mess_hall_centre.png), [lightning](./mess_hall_lightning.png), [6× drift](./mess_hall_drift_6x.png)
- Medical Bay: [centre](./medical_bay_centre.png), [lightning](./medical_bay_lightning.png), [6× drift](./medical_bay_drift_6x.png)
