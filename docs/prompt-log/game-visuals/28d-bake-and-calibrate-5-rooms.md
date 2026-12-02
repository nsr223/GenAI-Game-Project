# Task 28D (Stage 2): Bake & Calibrate All 5 Repainted Rooms with Multi-Lights, Bridge Quad Storm Windows & 3D Animations

## Goal
Bake the 5 newly repainted 3D-perspective room masters (`bridge/v4.webp`, `engineering_workshop/v2.webp`, `wet_lab/v2.webp`, `dry_lab/v3.webp`, `editing_room/v2.webp`) using the upgraded `tools/build_room_3d.py`, wire every measured `"px"` light fixture, Bridge's 4 live raked storm `windows`, and all subtle 3D `animations` into `frontend/static/rooms/rooms.json` and `frontend/scenes.json`, visually inspect all 5 SAM 3 hotspot + FX overlays, and verify all unit + Chrome Metal Playwright stage tests pass at locked ~60 FPS!

## Strict Scope
- **You may edit ONLY:**
  - `frontend/static/rooms/rooms.json` (update the 5 repainted rooms: `bridge`, `engineering_workshop`, `wet_lab`, `dry_lab`, `editing_room` — leave `mess_hall`, `medical_bay`, `crew_quarters`, `cabin_player` untouched!)
  - `frontend/static/rooms/{bridge,engineering_workshop,wet_lab,dry_lab,editing_room}/{albedo.webp,depth.png,fallback.webp,scene.json}`
  - `frontend/scenes.json` (update fallback percentage boxes for those 5 rooms to match the new paintings)
  - `tests/test_frontend_stage.py` (ONLY if adding a WebGL assertion for Bridge's animated quad `windows` + `animations` or fixing a test expectation)
  - `course/evidence/28-polish/28d-bake-report.md` and diagnostic overlay PNGs `course/evidence/28-polish/28d-*.png`
- **NEVER edit** `prompts/assets/`, `docs/prompt-log/game-visuals.md`, `frontend/static/stage.js`, or `tools/build_room_3d.py` (unless you discover an actual shader/builder bug — report and fix minimally if so).

## Exact Master Images & Measured Calibration Coordinates (from 28B & 28C)
Read `course/evidence/28-polish/28b-bridge-workshop-art-report.md` and `course/evidence/28-polish/28c-labs-editing-art-report.md`, and visually inspect all 5 masters before setting `hint_box` / `phrases` / `people` coordinates:

1. **`bridge`** ← `prompts/assets/rooms/bridge/v4.webp`
   - Objects (5): `bridge_navigation_console`, `bridge_weather_display`, `bridge_log_station`, `bridge_comms_console`, `bridge_noticeboard`
   - Lights:
     - Chart sconce `px: [1842, 211]`, `z_offset: 0.12`, warm amber `[1.0, 0.62, 0.22]`, `radius: 2.9`, `intensity: 0.95`, `flicker: "warm_sconce"`, `ambient_tint: [0.90, 0.94, 1.00]`
     - Subtle cool storm window bounce `px: [1100, 320]`, `z_offset: 0.25`, cool storm cyan-blue `[0.65, 0.82, 0.96]`, `radius: 3.4`, `intensity: 0.40`, `flicker: "steady"`
   - `portholes: []`
   - `windows` (4 raked storm panes — verify each quad sits cleanly inside its mullions on `v4.webp`!):
     - Pane 1: `quad_px: [[574,183],[802,176],[831,439],[618,438]]`, `beam_dir: [0.15, -0.42, 0.89]`, `range: 5.5`
     - Pane 2: `quad_px: [[844,177],[1076,170],[1090,442],[869,440]]`, `beam_dir: [0.05, -0.42, 0.90]`, `range: 5.5`
     - Pane 3: `quad_px: [[1112,174],[1356,170],[1343,445],[1126,445]]`, `beam_dir: [-0.05, -0.42, 0.90]`, `range: 5.5`
     - Pane 4: `quad_px: [[1393,166],[1650,160],[1621,445],[1383,445]]`, `beam_dir: [-0.15, -0.42, 0.89]`, `range: 5.5`
   - `animations`:
     - `radar_sweep` on `bridge_navigation_console` circular radar: `px: [338, 628]`, `radius_px: 66`, `color: [0.45, 0.82, 0.65]`, `speed: 1.0`, `opacity: 0.65`
     - `weather_pulse` on `bridge_weather_display`: `quad_px: [[1059,528],[1247,528],[1247,611],[1047,611]]`, `color: [0.45, 0.78, 0.88]`, `speed: 0.8`, `opacity: 0.55`
     - `status_led` on `bridge_comms_console`: `px: [1941, 724]`, `radius_px: 8`, `color: [0.35, 0.95, 0.45]`, `speed: 0.9`, `opacity: 0.75`
     - `status_led` on `bridge_comms_console`: `px: [1963, 724]`, `radius_px: 8`, `color: [1.0, 0.65, 0.2]`, `speed: 1.3`, `opacity: 0.75`
   - `people`: place `sarah_morgan` cleanly in the open floor aisle between navigation console and weather display, `>= 100 px` clear of all hotspot boxes!

2. **`engineering_workshop`** ← `prompts/assets/rooms/engineering_workshop/v2.webp`
   - Objects (4): `engineering_parts_cabinet`, `engineering_safety_board`, `engineering_maintenance_terminal`, `engineering_workbench`
   - Lights:
     - Articulated bench lamp bulb `px: [1608, 257]`, `z_offset: 0.12`, warm golden `[1.0, 0.68, 0.28]`, `radius: 2.8`, `intensity: 0.95`, `flicker: "warm_sconce"`, `ambient_tint: [0.92, 0.95, 1.00]`
     - Cool overhead fluorescent tube `px: [704, 170]`, `z_offset: 0.14`, cool white-blue `[0.80, 0.90, 1.0]`, `radius: 3.0`, `intensity: 0.55`, `flicker: "fluorescent_hum"`
   - `portholes: []`, `windows: []`
   - `animations`:
     - `screen_flicker` on `engineering_maintenance_terminal`: `quad_px: [[749,482],[970,483],[984,601],[757,603]]`, `color: [0.48, 0.68, 0.72]`, `speed: 0.85`, `opacity: 0.45`
   - `people`: place `daniel_reyes` cleanly in the open floor aisle between maintenance terminal and workbench, `>= 100 px` clear of all hotspot boxes!

3. **`wet_lab`** ← `prompts/assets/rooms/wet_lab/v2.webp`
   - Objects (ALL 9): `wet_lab_sampling_apparatus`, `wet_lab_calibration_station`, `wet_lab_sample_bench`, `wet_lab_treatment_unit`, `wet_lab_workstation`, `wet_lab_storage_cabinet`, `wet_lab_door_main`, `wet_lab_viewing_panel`, `lab_internal_door`
   - Lights:
     - Work lamp over sampling apparatus `px: [998, 308]`, `z_offset: 0.12`, pale sea-green/white `[0.80, 0.98, 0.86]`, `radius: 3.0`, `intensity: 0.85`, `flicker: "fluorescent_hum"`, `ambient_tint: [0.90, 0.96, 0.94]`
     - Subtle foreground seawater tank bounce `px: [515, 535]`, `z_offset: 0.18`, sea-green `[0.42, 0.88, 0.72]`, `radius: 1.8`, `intensity: 0.45`, `flicker: "steady"`
   - `portholes`: `[{"px": [1131, 181], "radius_px": 63, "beam_dir": [-0.08, -0.45, 0.89], "range": 4.8}]`
   - `windows: []`
   - `animations`:
     - `water_ripple` left tank: `quad_px: [[381,492],[496,492],[496,562],[381,562]]`, `color: [0.55, 0.95, 0.82]`, `speed: 0.85`, `opacity: 0.55`
     - `water_ripple` right tank: `quad_px: [[547,491],[654,490],[654,562],[547,562]]`, `color: [0.55, 0.95, 0.82]`, `speed: 0.95`, `opacity: 0.55`
     - `status_led` sampling pump: `px: [1177, 483]`, `radius_px: 7`, `color: [0.35, 0.95, 0.50]`, `speed: 1.1`, `opacity: 0.7`
     - `screen_flicker` `wet_lab_workstation`: `quad_px: [[652,306],[771,305],[771,385],[652,385]]`, `color: [0.45, 0.75, 0.70]`, `speed: 0.8`, `opacity: 0.45`
   - `people: {}`

4. **`dry_lab`** ← `prompts/assets/rooms/dry_lab/v3.webp`
   - Objects (ALL 6): `dry_lab_analysis_terminal`, `dry_lab_experiment_index`, `dry_lab_shared_workstation`, `dry_lab_document_shelf`, `dry_lab_viewing_panel`, `lab_internal_door`
   - Lights:
     - Warm articulated desk lamp `px: [1548, 319]`, `z_offset: 0.12`, warm neutral `[1.0, 0.80, 0.52]`, `radius: 2.7`, `intensity: 0.90`, `flicker: "warm_sconce"`, `ambient_tint: [0.88, 0.93, 1.02]`
     - Cool blue analysis-monitor glow `px: [560, 415]`, `z_offset: 0.18`, cool data blue `[0.48, 0.76, 1.0]`, `radius: 2.4`, `intensity: 0.60`, `flicker: "steady"`
   - `portholes`: `[{"px": [742, 203], "radius_px": 66, "beam_dir": [0.15, -0.45, 0.88], "range": 4.8}]`
   - `windows: []`
   - `animations`:
     - `screen_flicker` analysis left: `quad_px: [[372,357],[550,357],[550,463],[372,466]]`, `color: [0.45, 0.75, 1.0]`, `speed: 0.9`, `opacity: 0.45`
     - `screen_flicker` analysis right: `quad_px: [[579,356],[755,356],[755,461],[579,463]]`, `color: [0.45, 0.75, 1.0]`, `speed: 1.05`, `opacity: 0.45`
     - `screen_flicker` shared workstation: `quad_px: [[1485,374],[1623,374],[1621,480],[1484,474]]`, `color: [0.55, 0.78, 0.95]`, `speed: 0.8`, `opacity: 0.45`
   - `people`: place `maya_chen` cleanly in the open floor aisle between experiment index and shared workstation, `>= 80 px` clear of all hotspot boxes!

5. **`editing_room`** ← `prompts/assets/rooms/editing_room/v2.webp`
   - Objects (4): `editing_workstation`, `editing_shot_list`, `camera_storage`, `media_drive_case`
   - Lights:
     - Warm amber desk task lamp `px: [459, 287]`, `z_offset: 0.12`, rich amber `[1.0, 0.62, 0.22]`, `radius: 2.9`, `intensity: 1.0`, `flicker: "warm_sconce"`, `ambient_tint: [0.85, 0.90, 1.04]`
   - `portholes: []`, `windows: []`
   - `animations`:
     - `screen_flicker` editing laptop: `quad_px: [[333,388],[497,386],[516,511],[351,523]]`, `color: [0.50, 0.72, 0.88]`, `speed: 0.85`, `opacity: 0.45`
     - `status_led` camera charging dock: `px: [1281, 506]`, `radius_px: 7`, `color: [0.35, 0.95, 0.45]`, `speed: 0.75`, `opacity: 0.75`
   - `people`: place `lucas_weber` cleanly in the open floor space between workstation and drive case (mid-torso height), `>= 100 px` clear of all hotspot boxes!

## Steps
1. Update `frontend/static/rooms/rooms.json` for these 5 rooms with accurate `hint_box`/`phrases` (based on inspecting the 5 new master images!), lights, portholes/windows, animations, and people.
2. Run `uv run python -m tools.build_room_3d <room_id> <master>` sequentially for all 5 rooms (local SHARP at `/tmp/sharp-exp/.venv/bin/sharp` is ~$0 and ~20–30 s per room when run sequentially!).
3. Render diagnostic overlays `course/evidence/28-polish/28d-{bridge,workshop,wet-lab,dry-lab,editing}-overlay.png` showing SAM 3 hotspot polygons, object IDs, lifted lights, portholes/window quads, animation quads/LEDs, and NPC pins — **inspect ALL 5 overlays visually** and refine `hint_box`/`phrases`/`people` (`--skip-sharp`) if any mask or pin is off!
4. Update `frontend/scenes.json` fallback percentage boxes for those 5 rooms (keeping all exits & objects mapped).
5. **Verify live in Chrome Metal (Playwright):**
   - Run `uv run pytest -q` AND `uv run --with playwright pytest tests/test_frontend_stage.py -q` — ALL tests must pass with 0 console errors and 0 external requests!
   - Capture live in-game WebGL screenshots of **Bridge** (idle + `game:lightning` flash through the 4 raked storm windows!) and **Dry Lab v3** into `course/evidence/28-polish/28d-bridge-live.png`, `28d-bridge-lightning.png`, `28d-dry-lab-live.png`, and inspect them visually to confirm:
     - Bridge's 4 raked storm windows show live animated waves + synchronized lightning flooding the consoles cleanly with zero cutout edge glitch!
     - Radar sweep, weather pulse, comms LEDs, and Dry Lab monitor shimmer render cleanly in 3D without overpowering the ink-and-wash painting.
   - Measure Bridge FPS in Chrome Metal (`1440×900`, `2×` scale) and confirm **locked ~60 FPS (`>= 55 FPS`)**.
6. Write a concise report (`< 350` words) in `course/evidence/28-polish/28d-bake-report.md` with bundle sizes (`< 1.5 MB` each), SAM 3 & SHARP timings, Bridge FPS, and honest visual verification notes.

Placement: this machine (local).
