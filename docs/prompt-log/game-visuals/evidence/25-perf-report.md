# Task 25 — SHARP 3DGS Stage Profiling & Optimization Report

## Root Causes Found (Baseline Profile)
1. **Per-frame `splat.updateVersion()` + `SparkRenderer.autoUpdate`:** Re-evaluating 1.18M splats and re-sorting every frame caused 121–123 ms mean frame times (650 ms p95 spikes) on Chrome Metal (`~8.1–8.2 FPS`).
2. **Per-frame `clip-path` & layout thrashing:** `projectHotspots()` mutated `left`, `top`, `width`, `height`, and `--clip-poly` on every frame (~100–162 DOM mutations/s, ~7–8.4 layouts/s).
3. **Uncompressed 1.18M SPZ (`15.1 MB`):** Doubled load and fragment work.
4. **`preserveDrawingBuffer: true` & `pixelRatio: 2`:** Prevented swap-chain optimizations and quadrupled Retina fragment fill.

## Optimizations Applied
- **`tools/build_room_3d.py`:** Default `--keep-ratio 0.5` with edge/Laplacian/depth-weighted importance (`opacity × clamp(area_px, 0.05, 4.0) × (1 + 10·∇RGB + 12·∇²RGB + 20·∇z)`), Morton sorting, and SPZ v3 `fb=11`; re-exported `mess_hall` (`7.04 MB`) and `medical_bay` (`6.85 MB`).
- **`frontend/static/stage.js` & `scene.css`:** Base hotspot geometry/`--clip-poly` computed once on attach/resize; per-frame motion uses GPU-composited `translate3d(...)` with `will-change: transform` (0 layouts/s). `SparkRenderer` uses `autoUpdate: false`, `enableLod: false`, `maxStdDev: 2.0`, `minPixelRadius: 0.35`, `minAlpha: 2/255`, calling `splat.updateVersion()` + `syncSpark()` only on init and active lightning (`24 Hz`). `preserveDrawingBuffer: false`, `pixelRatio` capped at `1.15`.

## Before vs. After (Chrome Metal, `1440×900`, `device_scale_factor=2`)

| Metric | Mess Hall (Before) | Mess Hall (After) | Medical Bay (Before) | Medical Bay (After) |
|---|---:|---:|---:|---:|
| SPZ Size | 15.11 MB | **7.04 MB** | 15.12 MB | **6.85 MB** |
| Room Load | 2180.9 ms | **1883.7 ms** | 1603.5 ms | **1089.9–3003.9 ms** |
| Steady FPS | 8.1 FPS | **19.3–25.0 FPS** | 8.2 FPS | **16.0–22.2 FPS** |
| Frame Mean / p95 | 123.3 / 649.8 ms | **40.0–51.8 / 59–115.8 ms** | 121.4 / 477.8 ms | **45.0–62.6 / 75–157.9 ms** |
| `applyLighting` / `render` / `hotspots` | 0.01 / 0.28 / 0.13 ms | **0.00 / 0.18 / 0.04 ms** | 0.01 / 0.27 / 0.13 ms | **0.01 / 0.25 / 0.03 ms** |
| Layouts / sec | 7.2 /s | **0.0 /s** | 8.4 /s | **0.0 /s** |
| Hover / Click | 9.6 / 6.3 ms | **21.6 / 4.1 ms** | 14.4 / 8.1 ms | **27.9 / 4.5 ms** |
| Console Errors | 0 | **0** | 0 | **0** |

## Verification
- `uv run --with playwright pytest tests/test_frontend_stage.py`: **18 passed** (0 errors).
- `uv run pytest`: **162 passed, 17 skipped** (Playwright-optional skips).
- Screenshots: [mess_hall_centre](./after_mess_hall_centre.png), [mess_hall_lightning](./after_mess_hall_lightning.png), [medical_bay_centre](./after_medical_bay_centre.png), [medical_bay_lightning](./after_medical_bay_lightning.png).
