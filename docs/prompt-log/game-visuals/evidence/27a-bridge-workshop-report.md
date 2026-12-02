# 27A Report: Bridge v3 & Engineering Workshop v1

## API Calls, Timing & Bundle Sizes
- **OpenAI (`gpt-image-2.6-sunburst`, `2048x960`, `high`)**: 2 calls (`bridge/v3`, `engineering_workshop/v1`; 0 retries), est. ~$0.40.
- **FAL (`sam-3/image`)**: 17 uncached phrase queries across initial + `--skip-sharp` refinement passes, est. ~$0.05.
- **SHARP (MPS)**: `bridge` ~5m 11s (`z=[2.9759, 4.2318]`, `target_z=-3.8466`); `engineering_workshop` ~7m 31s (`z=[2.7994, 3.6763]`, `target_z=-3.225`).
- **Bundle sizes (both `< 1.5 MB`)**:
  - `bridge`: `albedo.webp` 682.9 KB + `depth.png` 522.9 KB + `scene.json` 3.8 KB = **1209.6 KB** (`fallback.webp` 619.7 KB).
  - `engineering_workshop`: `albedo.webp` 690.8 KB + `depth.png` 545.7 KB + `scene.json` 6.0 KB = **1242.6 KB** (`fallback.webp` 636.0 KB).

## Hotspots, Lights, Pins & `scenes.json` Fallback Boxes (`[x%, y%, w%, h%]`)

### `bridge` (`portholes: []`, `sarah_morgan: [-0.58, -0.27, -3.01]`, light `[1.25, 0.77, -3.27]`)
- `bridge_navigation_console`: `box=[66, 421, 547, 876]`, 14 pts, `z=-3.4068`, pct `[3.2, 43.9, 23.5, 47.4]`
- `bridge_weather_display`: `box=[881, 382, 1151, 562]`, 5 pts, `z=-4.0380`, pct `[43.0, 39.8, 13.2, 18.8]`
- `bridge_log_station`: `box=[1174, 541, 1526, 882]`, 8 pts, `z=-3.2653`, pct `[57.3, 56.4, 17.2, 35.5]`
- `bridge_comms_console`: `box=[1587, 475, 1980, 883]`, 7 pts, `z=-3.2951`, pct `[77.5, 49.5, 19.2, 42.5]`
- `bridge_noticeboard`: `box=[1644, 178, 1949, 422]`, 6 pts, `z=-3.8390`, pct `[80.3, 18.5, 14.9, 25.4]`

### `engineering_workshop` (`portholes: []`, `daniel_reyes: [-0.03, -0.25, -2.83]`, light `[0.91, 0.36, -3.18]`)
- `engineering_parts_cabinet`: `box=[76, 173, 440, 900]`, 16 pts, `z=-3.1705`, pct `[3.7, 18.0, 17.8, 75.7]`
- `engineering_safety_board`: `box=[489, 176, 856, 427]`, 6 pts, `z=-3.5639`, pct `[23.9, 18.3, 17.9, 26.1]`
- `engineering_maintenance_terminal`: `box=[508, 455, 822, 892]`, 19 pts, `z=-3.1957`, pct `[24.8, 47.4, 15.3, 45.5]`
- `engineering_workbench`: `box=[1167, 404, 1990, 920]`, 49 pts, `z=-3.0593`, pct `[57.0, 42.1, 40.2, 53.8]`

## Visual & Overlay Notes
Both masters match `mess_hall/v10` and `medical_bay/v1` ink-and-wash style, strict verticality, no legible text, and no people. `bridge/v3` shows a compact two-station bridge under raked storm windows; `engineering_workshop/v1` is windowless with a contemporary electric motor + centrifugal pump (no spoked flywheel). Overlays (`27a-bridge-overlay.png`, `27a-workshop-overlay.png`) confirm tight SAM 3 polygons, lights centered on visible fixtures, and NPC pins >150 px clear of all hotspots.
