# Task 36 — Realistic North Atlantic Storm Water & Bespoke Per-Room 3D Animations (`codex`, `gpt-6.2-sol`, `medium`)

## Goal
Deliver the deferred **$0-API WebGL shader & atmospheric animation pass** on branch `feature/visuals-storm-animations`:
1. Upgrade `makeStormSeaMaterial()` in `frontend/static/stage.js` from 3 flat stylized sine ribbons into a **realistic, painterly North Atlantic storm ocean & rain-streaked glass shader** behind Bridge's 4 panoramic windows and every hull porthole (`mess_hall`, `medical_bay`, `wet_lab`, `dry_lab`, `cabin_player`, `cabin_elena`, `upper_stairs`), locked at **60 FPS**!
2. Upgrade existing 3D animations (`radar_sweep`, `weather_pulse`, `water_ripple`) and add **3 new schema-driven 3D animation types** (`steam_wisp`, `dust_motes`, `diagnostic_trace`) across `stage.js`, `tools/build_room_3d.py`, `frontend/static/rooms/rooms.json`, and the corresponding room `scene.json` files — strictly **ZERO hardcoded room IDs** in `stage.js` or `tools/build_room_3d.py`!

## Part 1 — Realistic North Atlantic Storm Water & Glass Rain Shader (`stage.js`)
Replace the 3 flat sine-wave stripes in `makeStormSeaMaterial(circular)` with a layered, atmospheric North Atlantic winter gale shader that harmonizes with our ink-and-wash ship paintings (look at `frontend/static/art/scenes/title_storm.webp` for palette & mood reference!):
- **Brooding multi-octave storm sky (`uv.y > horizon`):**
  - Drifting layered FBM storm cloudbanks, deep slate-indigo zenith (`#0d1822`) lightening toward cold squall mist at the horizon (`#283b49`).
  - Subtle **ship-roll horizon tilt** (`±0.025 rad` slow swell rock coupled to `uTime`, `0` when `uTime == 0` under reduced motion!) so looking through Bridge windows or portholes genuinely feels like riding heavy North Atlantic swells.
  - Dramatic diffuse sheet-lightning glow illuminating cloud fissures & horizon sky when `uLightning > 0`.
- **Perspective North Atlantic ocean (`uv.y <= horizon`):**
  - True perspective depth coordinate (`depth = 1.0 / max(horizon - y + 0.045, 0.045)`) so distant waves near the horizon compress into fine misty ripples while foreground swells roll broad, steep, and heavy!
  - Multi-directional FBM choppy ocean swells (`4–5` wave octaves) with deep shadowed wave troughs (`#09141d`), cold slate-teal slopes (`#17303e`), directional sky/lightning specular sheen across crests, and **wind-torn irregular whitecap foam patches & spindrift lanes** breaking organically along wave peaks (NO flat cartoon sine ribbons!).
  - Restrained painterly ink-and-wash crest contrast + soft horizon sea-spray haze blending ocean into sky.
- **Two-layer glass rain & storm weather:**
  - Diagonal wind-driven rain streaks outside the glass.
  - Slow-running **beaded rain rivulets / droplets trickling down the window panes** that subtly catch storm-sky light and lightning flashes!
- **STRICT compatibility & performance guards:**
  - Keep `uTime == 0` under `prefers-reduced-motion: reduce` 100% deterministic (`test_reduced_motion_freezes_camera_and_waves` requires byte-identical screenshots!).
  - Keep **Bridge storm window tests green** (`test_bridge_window_cutouts_and_instrument_animation`: lower wave band `y=[0.34..0.44]` across all 4 panes must evolve cleanly with mean pixel delta `> 0.25` over `650 ms`; lightning flash must raise blue channel by `> 8` across upper panes `y=[0.22..0.30]` and console!).
  - Keep **Mess Hall porthole test green** (`test_animated_porthole_waves_and_game_lightning_sync`: porthole diff mean `> 0.5` over `650 ms`, lightning flash raises blue channel by `> 8` in porthole and `> 4` on table!).
  - Keep GPU fragment cost lean (bounded loops, no heavy raymarching) so **60.0 FPS holds locked** at `1440×900` on Chrome ANGLE Metal!

## Part 2 — Upgraded & New Schema-Driven Bespoke Room Animations
1. **In `frontend/static/stage.js` (`makeAnimationMesh`) AND `tools/build_room_3d.py` (`build_animations`):**
   - Extend the allowed `type` vocabulary from 5 to **8** schema-driven types:
     1. `radar_sweep` *(upgraded)*: crisp rotating phosphor sweep wedge + concentric range rings + 3 fading marine radar echo blips.
     2. `weather_pulse` *(upgraded)*: animated North Atlantic low-pressure isobar contours + pulsing storm core.
     3. `screen_flicker` *(existing)*: restrained CRT/LCD scanline shimmer.
     4. `status_led` *(existing)*: subtle breathing hardware status LED.
     5. `water_ripple` *(upgraded)*: richer roll-coupled liquid surface sheen + organic rising micro-bubble streams + subtle caustic shimmer inside Wet Lab seawater tanks!
     6. **`steam_wisp` *(new)***: delicate curling translucent rising FBM steam plumes drifting upward & dissolving softly (normal/soft-additive blending, restrained opacity `0.25–0.42`, subtle!).
     7. **`dust_motes` *(new)***: quiet slow-drifting warm illuminated dust specks floating softly inside warm lamp cones (circular/quad falloff, restrained opacity `0.28–0.45`, warm brass-cream tint!).
     8. **`diagnostic_trace` *(new)***: subtle scrolling oscilloscope / telemetry trace + moving playhead cursor bar across diagnostic/editing monitors!
   - Remember: **ZERO hardcoded room IDs** in `stage.js` or `tools/build_room_3d.py` (`test_no_hardcoded_room_ids_in_stage_or_builder` enforces this!).
   - Update `tests/test_frontend_stage.py` (`test_build_room_3d_deterministic_and_cached_offline`) to also exercise at least one new animation type (`steam_wisp` / `dust_motes` / `diagnostic_trace`) so `build_animations()` stays 100% covered!

2. **Place restrained, tasteful bespoke animations across rooms** (inspect each room's `albedo.webp` / `fallback.webp` first to measure exact pixel coordinates `[u, v]` or `quad_px`, then update BOTH `frontend/static/rooms/rooms.json` AND each room's `frontend/static/rooms/<room>/scene.json` by unprojecting via each room's existing `depth.png` — DO NOT overwrite hand-tuned `main_corridor` / `lower_corridor` stair polygons or `people` anchors!):
   - **`mess_hall`:**
     - `steam_wisp` gently rising above the strapped **coffee carafe** (`mess_coffee_station`) and faintly above the **galley soup pots** (`galley_counter`)!
     - `dust_motes` drifting softly inside the warm brass wall-sconce light cone!
   - **`wet_lab`:**
     - Keep/tune both `water_ripple` tank animations (now with upgraded roll-coupled slosh & rising micro-bubbles!), plus `status_led` & `screen_flicker`.
   - **`bridge`:**
     - Keep/tune `radar_sweep` (upgraded), `weather_pulse` (upgraded), and `status_led`s (verifying `test_bridge_window_cutouts_and_instrument_animation` passes!).
   - **`editing_room`:**
     - Add `diagnostic_trace` (subtle moving video timeline playhead / waveform shimmer on Lucas's laptop screen!) + `dust_motes` in the warm amber desk-lamp cone (alongside existing `status_led`).
   - **`medical_bay`:**
     - Add `diagnostic_trace` on the medical records terminal screen + subtle `dust_motes` under the warm articulated examination berth lamp!
   - **`dry_lab`:**
     - Add `diagnostic_trace` on one analysis monitor + subtle `dust_motes` under Maya's warm desk lamp (alongside existing subtle `screen_flicker`).
   - **`engineering_workshop`:**
     - Add `diagnostic_trace` on the maintenance terminal + subtle `dust_motes` under the warm articulated workbench lamp + subtle `status_led` on the motor/pump panel!
   - **`cabin_player` & `cabin_elena`:**
     - Add subtle `dust_motes` floating softly in the warm amber desk-lamp pool!
   - **Rule of restraint:** Every single animation MUST feel *quiet, atmospheric, and painterly* (never flashy arcade neon or distracting visual noise!).

## Part 3 — Verification, FPS Measurement & Visual QA (MANDATORY)
1. Run the **ENTIRE offline + Chrome ANGLE Metal Playwright suite**:
   - `uv run pytest -q`
   - `uv run --with playwright pytest -q` (ALL 226+ tests MUST pass with `0` console errors and `0` external requests!)
2. Add a targeted Playwright test (in `tests/test_frontend_stage.py`) verifying:
   - New animation types (`steam_wisp`, `dust_motes`, `diagnostic_trace`) animate over time in `mess_hall` & `editing_room` under normal motion and freeze cleanly (`shot_a == shot_b`) under `prefers-reduced-motion: reduce`.
3. Measure live Chrome ANGLE Metal FPS at `1440×900` on **Bridge** (4 panoramic storm windows + upgraded radar/weather/LEDs) and **Mess Hall** (upgraded storm porthole + steam + dust motes) — confirm **~60 FPS** held smoothly!
4. Capture and **visually inspect by eye** live `1440×900` Chrome ANGLE Metal screenshots in `course/evidence/36-storm-animations/`:
   - `36-bridge-storm-1440.png` & `36-bridge-lightning-1440.png` (showing the new realistic North Atlantic swells, whitecaps, rain rivulets, and lightning!)
   - `36-mess-hall-1440.png` (showing upgraded porthole waves + delicate coffee steam + warm lamp dust motes!)
   - `36-wet-lab-1440.png` (showing upgraded seawater tank ripples/bubbles!)
   - `36-editing-room-1440.png` (showing laptop playhead trace + amber lamp dust motes!)
   - `36-medical-bay-1440.png` (showing diagnostic trace + warm exam-lamp dust motes!)
5. Write a concise report to `course/evidence/36-storm-animations/36-report.md` (shader changes, per-room animation inventory, measured FPS, test counts). Do NOT commit yet.
