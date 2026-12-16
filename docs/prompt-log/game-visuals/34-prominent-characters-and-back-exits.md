# Task 34 — Prominent In-Room 3D Characters & Unmistakable "Behind You" Exits (`codex`, `gpt-6.2-sol`, `medium`)

## Goal
Implement two high-impact visual & navigation upgrades requested by Erik during the live walkthrough of `feature/visuals-hud-porthole`:
1. **Prominent waist-up painted characters standing in all 6 suspect rooms** (replacing the tiny `40–44 px` circular `.stage-pin` medallions with full-presence, transparent RGBA ink-and-wash character cutouts grounded naturally in 3D space!).
2. **Make "behind you" exits (`.stage-edge`, especially `Crew Quarters` from `Main corridor`) unmistakable**, and fix edge-clipped door markers (like `cabin_player`'s right-edge exit to `Crew Quarters`).

## Part 1 — Prominent Waist-Up Characters Standing in the 3D Rooms
Currently `makePin()` in `frontend/static/stage.js` loads each character's `480×525` transparent RGBA cutout (`/static/art/characters/<id>.webp`), and `frontend/static/scene.css` squashes `.stage-pin` into a tiny `40–44 px` circle (`border-radius: 50%`).

### Visual & Interaction Spec
- Transform `.stage-pin` in `frontend/static/scene.css` (and `stage.js` / `scene.js` as needed) into a **prominent waist-up painted character standing directly in the 3D room**:
  - **Size:** `height: clamp(190px, 28cqh, 300px)` (or `clamp(190px, 29dvh, 300px)`, aspect ratio `480 / 525`, auto width) — optionally depth-scaled gently by `-3.0 / depthZ` (clamped `[0.82, 1.12]`) in `stage.js` so closer characters look naturally larger and deeper characters slightly smaller!
  - **Zero circle / zero box frame:** `border: 0; border-radius: 0; background: transparent; box-shadow: none;` — the character's real hand-painted RGBA silhouette stands directly against the 3D room!
  - **Seamless bottom feather:** fade the waist cutoff smoothly using `mask-image: linear-gradient(to bottom, #000 0%, #000 82%, transparent 100%)` (and `-webkit-mask-image`) so the waist blends organically behind/beside tables, consoles, and benches!
  - **Atmospheric integration & hover/focus craft:**
    - At rest: subtle dark grounding drop-shadow (`filter: drop-shadow(0 12px 18px rgb(8 14 18 / .55))`), crisp presence in the room.
    - On `:hover` / `:focus-visible`: gentle lift (`scale: 1.03`), warm brass rim-light glow (`filter: drop-shadow(0 0 12px rgb(244 210 132 / .6)) drop-shadow(0 14px 20px rgb(8 14 18 / .55))`), plus the existing `.stage-pin-label` verb nameplate (`<Name> · Talk`) positioned cleanly near their head/shoulder!
    - When `Space` is held (`body.reveal-markers`), also show a subtle brass halo around `.stage-pin` + its `<Name> · Talk` nameplate.
    - When talking (`body[data-layer="talk"]`), `.stage-pin` stays hidden (`display: none` / opacity 0, already handled by Phase 2) so there is NEVER a double portrait!
  - **Hitbox / click-through safety:**
    - Keep `button.stage-pin[data-npc="<id>"]` with `aria-label="Talk to <Name>"`, `aria-haspopup="dialog"`, keyboard-focusable (`:focus-visible` clean outline), and `z-index` ordered thoughtfully (e.g. `z-index: 257` OR lower than overlapping foreground hotspots ONLY where needed — better yet, **calibrate every character's 3D `[x, y, z]` anchor in `rooms.json` and `frontend/static/rooms/<room>/scene.json`** so the character's clickable bounding box NEVER covers ANY hotspot `.symbol`, NEVER overlaps `mess_noticeboard` ±30 px in `mess_hall`, and NEVER overlaps the Bridge storm panes / radar / weather / wall / console boxes tested by `test_bridge_window_cutouts_and_instrument_animation`!).
- **Calibrate all 6 NPC room placements** in `frontend/static/rooms/rooms.json` AND each room's `frontend/static/rooms/<room>/scene.json` (`people` field — note: `scene.json` is what runtime loads, and `rooms.json` is the build source of truth; keep BOTH strictly in sync! You do NOT need to re-run SHARP or SAM 3, just update the `people` coordinates cleanly in both `rooms.json` and `<room>/scene.json`, and remember `test_room_assets_and_yaml_ids_match` checks `mess_hall` Thomas's projected `(u, v)` stays clear of `mess_noticeboard` ±30 px!):
  1. `mess_hall` → `thomas_blake`: standing prominently beside the Mess Hall table under the warm wall lamp (right-of-table open wall space, clear of `mess_table` `.symbol`, `mess_noticeboard`, and `mess_coffee_station` `.symbol`, clear of bare-wall click `x=20%, y=14%`).
  2. `bridge` → `sarah_morgan`: standing prominently on the Bridge deck, **STRICTLY CLEAR** of all `test_bridge_window_cutouts_and_instrument_animation` sample rectangles:
     - 4 panes: `x=[0.285..0.355, 0.43..0.50, 0.585..0.655, 0.75..0.82]`, `y=[0.22..0.44]`
     - `wall_under_panes`: `(0.44..0.75, 0.49..0.52)`
     - `radar`: `(0.068..0.135, 0.60..0.71)`
     - `weather`: `(0.528..0.618, 0.555..0.622)`
     - `console`: `(0.115..0.18, 0.77..0.82)`
     - AND clear of all 5 Bridge hotspot `.symbol` markers! (Inspect `frontend/static/rooms/bridge/fallback.webp` to pick a natural, commanding Bridge spot — e.g. left-center foreground around `x≈24%..34%, y≈55%..85%` or right-center gap around `x≈66%..76%, y≈58%..88%`, verified by running `test_bridge_window_cutouts_and_instrument_animation`!)
  3. `medical_bay` → `olivia_hart`: standing prominently beside the examination berth / records station, clear of all 4 hotspot `.symbol` markers across drift `-1, 0, +1` at `drift_scale=6` AND clear of bare-wall click `x=85%, y=14%`.
  4. `dry_lab` → `maya_chen`: standing prominently in the Dry Lab, clear of all 6 hotspot `.symbol` markers.
  5. `editing_room` → `lucas_weber`: standing prominently beside his editing desk / camera storage, clear of all 4 hotspot `.symbol` markers.
  6. `engineering_workshop` → `daniel_reyes`: standing prominently in the Workshop, clear of all 4 hotspot `.symbol` markers.
- **No hardcoded room IDs in `stage.js` or `build_room_3d.py`!** (`test_no_hardcoded_room_ids_in_stage_or_builder` enforces this.)

## Part 2 — Make "Behind You" Exits (Especially `Crew Quarters` in `Main corridor`) Unmistakable + Fix Clipped Edge Markers
Erik specifically reported: *"there is no way to the sleeping rooms"* when standing in `Main corridor` because the bottom `↶ Crew Quarters` pill blended too quietly into the dark bottom ink vignette!
1. **Upgrade `.stage-edge` ("behind you" exit chips) in `frontend/static/scene.css`:**
   - Give `.stage-edge` unmistakably clear, warm maritime presence above the bottom vignette:
     - Richer glass surface (`background: rgb(16 28 34 / .92)`), stronger warm brass hairline (`border: 1px solid rgb(244 210 132 / .62)`), subtle warm bottom-rim glow (`box-shadow: 0 8px 26px rgb(0 0 0 / .55), 0 0 0 1px rgb(244 210 132 / .12) inset`).
     - Add a crisp monospace directional eyebrow via CSS pseudo-element (`::before` or styled `.symbol.move` — e.g. warm brass `↶` badge + subtle uppercase `BACK` pill/label beside the engine's `.hotspot-label` text like `↶  BACK · Crew Quarters` — keep `.hotspot-label` textContent strictly equal to the engine's room name so `hotspotName()` and all tests stay 100% intact!).
     - Slightly larger hit comfort (`min-height: 42px; padding: 0 20px 0 14px; bottom: 26px`) and strong hover lift + brass glow (`border-color: var(--brass-hi)`).
     - When `Space` is held (`body.reveal-markers`), brighten `.stage-edge` with a crisp brass highlight pulse so pressing `Space` in `Main corridor` draws immediate attention to `Crew Quarters` too!
2. **Fix edge-clipped 3D door markers in `frontend/static/stage.js`:**
   - In `cabin_player` (`Your cabin`), the door to `Crew Quarters` sits on the far right edge (`x = 93%..100%`), which placed its `›` `.symbol` at `x ≈ 99.6%` (half cut off by the viewport edge!).
   - In `stage.js` `layoutHotspots()`, clamp the marker's **viewport-space position** slightly inside the visible viewport margin (e.g., at least `1.4%` — ~20 px — inside `[0%, 100%]` on left/right/top/bottom while staying inside the hotspot button's visible box!) so edge doors like `cabin_player -> crew_quarters`, `crew_quarters -> cabin_player`, and `main_corridor -> mess_hall / editing_room` ALWAYS show a clean, unclipped `›` exit marker!

## Verification (MANDATORY)
1. Run the **ENTIRE offline + Chrome ANGLE Metal Playwright suite**:
   - `uv run pytest -q`
   - `uv run --with playwright pytest -q` (ALL tests including `test_frontend_stage.py`, `test_frontend_hud.py`, `test_frontend_journal_tabs.py`, `test_frontend_accusation.py`, `test_frontend_dialogue.py` — MUST be 100% pass with `0` console errors and `0` external requests!)
2. Add a targeted test in `tests/test_frontend_hud.py` checking:
   - Prominent `.stage-pin` renders cleanly (`height >= 160`, transparent cutout, clickable to open dialogue) in `mess_hall`.
   - `cabin_player -> crew_quarters` door `.symbol` is fully inside the viewport (`box.x >= 4` and `box.x + box.width <= viewport.width - 4`).
   - `.stage-edge[data-target=crew_quarters]` in `main_corridor` is clearly visible, clickable, and navigates into `crew_quarters`.
3. Capture live `1440×900` Chrome ANGLE Metal screenshots into `course/evidence/34-characters-and-exits/`:
   - All 6 NPC rooms: `34-mess-hall.png`, `34-bridge.png`, `34-medical-bay.png`, `34-dry-lab.png`, `34-editing-room.png`, `34-workshop.png`
   - Plus `34-main-corridor.png` (showing unmistakable bottom `BACK · Crew Quarters` exit chip!) and `34-cabin-player.png` (showing unclipped right-edge exit marker!)
   - **Visually inspect EVERY SINGLE ONE of those 8 screenshots by eye** before finishing to confirm every character looks grounded, well-proportioned, well-placed, and unclipped!
4. Write a concise report to `course/evidence/34-characters-and-exits/34-report.md`. Do NOT commit yet.
