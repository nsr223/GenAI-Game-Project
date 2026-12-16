# Task 31B — Spatially Consistent 3D Corridors, Lower Stairs & Crew Quarters (`codex`, `gpt-6.2-sol`, `medium`)

## Goal
Fix every spatial inconsistency found during the Entry 30 live walkthrough by repainting and SHARP-baking **four** 3D rooms under ONE strict ship-wide coordinate system, matching `prompts/assets/style/ship-kit.md` (`2048×960`, `gpt-image-2.6-sunburst`, `quality="high"`, `swatch/v1.webp` as Image 2, local `apple/ml-sharp` + `tools/build_room_3d.py`):
1. `main_corridor` (`v3` — fixes backwards descending stairs, aligns UP=LEFT / DOWN=RIGHT, moves `crew_quarters` behind the camera as the aft wing so only 5 side doors + 2 stairwells sit cleanly ahead).
2. `lower_stairs` (`v2` — flips to match UP=LEFT / DOWN=RIGHT: `main_corridor` at TOP-LEFT, stairs descending DOWN-RIGHT cleanly to `lower_corridor` at BOTTOM-RIGHT with NO foreground handrail blocking the lower door!).
3. `lower_corridor` (`v2` — aligns `lower_stairs` to climb UP-LEFT on the left/far-left side, matching `lower_stairs` 1-for-1).
4. `crew_quarters` (`v2` — upgrades from flat beige Entry 27 room to matching `ship-kit.md` riveted steel + warm brass bulkhead sconce craft so walking between `crew_quarters` and `main_corridor` feels like one continuous ship!).

*(Note: `upper_stairs` ALREADY climbs UP-LEFT from `main_corridor` bottom-right to `bridge` top-left with a calibrated storm porthole — DO NOT touch `upper_stairs`!)*

## STRICT Ship-Wide Spatial Rule (MUST OBEY IN EVERY SINGLE ROOM)
- **Universal Stairwell Direction:** **UP ALWAYS GOES LEFT. DOWN ALWAYS GOES RIGHT.**
  - `main_corridor` (standing aft at `crew_quarters` threshold looking forward): `upper_stairs` climbs **UP-LEFT**; `lower_stairs` descends **DOWN-RIGHT** behind a safety guardrail cutout.
  - `upper_stairs` (existing, keep untouched): `main_corridor` bottom-right → climbs **UP-LEFT** → `bridge` top-left.
  - `lower_stairs`: `main_corridor` door at **TOP-LEFT** → descends **DOWN-RIGHT** → `lower_corridor` door at **BOTTOM-RIGHT**.
  - `lower_corridor` (standing aft looking forward): `lower_stairs` climbs **UP-LEFT** back up toward Deck 02!
- **Physical Descending-Stairs Perspective Rule (CRITICAL!):**
  - In `main_corridor`, the player is standing on Deck 02 floor (`1.60 m` eye height) looking forward toward the stairwell lobby.
  - For **`lower_stairs`** (right side of the far stairwell lobby), DO NOT draw front-facing step risers coming toward the camera! Instead draw a **physically accurate recessed deck stairwell opening**: a hip-high **stainless-steel safety guardrail/balustrade** wrapping around the floor opening, with the **top step edge / nosing and parallel descending handrails angling DOWNWARD to the right below the Deck 02 floor plane**, descending into a warm amber-lit lower shaft whose far bulkhead wall drops down below floor level! Anyone looking at it immediately understands "stairs go DOWN to the right below deck" without impossible Escher risers!

## Exact Composition & Hotspots for Each of the 4 Rooms
Use `prompts/assets/style/ship-kit.md` + true **40 mm level-camera 3D pinhole guides** (`1.60 m` eye height, `focal_px ≈ 1568`, strict vertical verticals, `2048×960`, NO text/numbers/labels/signs anywhere, NO people, NO exterior windows in interior corridors/lower stairs/Deck 01).

### 1. `main_corridor` (`v3` — Deck 02 centerline spine, standing aft looking forward)
- **7 clickable 3D hotspots** (Note: `crew_quarters` is BEHIND the camera so it uses the bottom exit dock `↓ Crew Quarters` cleanly — do NOT put a `crew_quarters` door on the side wall!):
  - **Left (Port) wall, 3 doors (aft/near → fore/far):**
    1. `mess_hall` (near-left foreground door, warm amber glow peeking through small glazed door viewing panel!)
    2. `dry_lab` (mid-left door, cool cyan-slate glow through small glazed viewing panel)
    3. `wet_lab` (far-left door, adjacent to `dry_lab` so their shared internal door makes physical sense; dim cool teal glass viewing panel)
  - **Right (Starboard) wall, 2 doors (aft/near → fore/far — spacious, uncluttered!):**
    4. `editing_room` (near-right foreground door, solid dark steel door — no viewing panel)
    5. `medical_bay` (mid-right door, solid pale clinical-tinted steel door — NO viewing panel per World §2.3 medical privacy, NO red cross)
  - **Far Forward Stairwell Lobby (end wall, cleanly split left vs. right):**
    6. `upper_stairs` (LEFT half of far lobby): steel companionway staircase climbing **UP-LEFT** (angled slightly so you clearly see rising diamond-tread steps and stainless handrails going UP to the LEFT toward cool storm-lit Deck 03 Bridge!).
    7. `lower_stairs` (RIGHT half of far lobby): physically accurate **guarded stairwell drop going DOWN-RIGHT** — waist-high stainless safety guardrail framing the deck cutout, top edge of stairwell pit, and handrails angling **DOWNWARD to the RIGHT** below floor level into warm Deck 01 glow! (NO front-facing risers!)
- **Lighting:** 2–3 warm brass caged bulkhead sconces along upper walls (`"px"` lights in `room-entry.json`), cool storm-blue fill descending from `upper_stairs` top-left, warm industrial glow rising from `lower_stairs` shaft bottom-right.

### 2. `lower_stairs` (`v2` — Deck 02 ↔ Deck 01 interior companionway, windowless)
- **2 clickable 3D hotspots:**
  1. `main_corridor` — closed riveted steel marine door with small warm-lit glazed viewing panel on the **UPPER-LEFT landing** (`TOP-LEFT` of frame, warm brass bulkhead sconce beside it).
  2. `lower_corridor` — closed riveted industrial steel door on the **LOWER-RIGHT landing** (`BOTTOM-RIGHT` of frame, cool caged ceiling fluorescent bar above it).
- **Camera & stairs geometry (CRITICAL):**
  - Place camera at mid-height looking diagonally across the riveted stairwell shaft so the steel companionway flight runs cleanly **from TOP-LEFT (`main_corridor`) DOWN to BOTTOM-RIGHT (`lower_corridor`)**.
  - **CRITICAL:** Keep the `lower_corridor` door at bottom-right **100% unobstructed** (NO foreground handrail cutting across the `lower_corridor` door polygon — handrails stay strictly along the stair stringers terminating cleanly beside the lower landing!).
  - Windowless riveted steel bulkheads, vertical conduit pipes, matte oval-studded landings & diamond-tread stairs.

### 3. `lower_corridor` (`v2` — Deck 01 Engineering spine, standing aft looking forward, windowless)
- **4 clickable 3D hotspots:**
  1. `lower_stairs` — far end **LEFT / center-left**: steel companionway staircase climbing **UP-LEFT** back toward Deck 02 (warm amber Deck 02 light spilling down from the top-left landing! Matches `lower_stairs` 1-for-1!).
  2. `engineering_workshop` — near-left (Port) wall: riveted steel door with vertical amber-lit slit window and brass lever handle.
  3. `engine_room` — mid-left (Port) wall (further forward past workshop): heavy riveted watertight steel bulkhead door with central round **dogging wheel** and subtle yellow-black threshold stripe (closed, sturdy, non-interactive look).
  4. `equipment_storage` — right (Starboard) wall: wide double sliding steel locker doors with recessed flush pull handles.
- **Lighting:** cool caged industrial fluorescent fixture on ceiling + warm brass bulkhead sconce near workshop/stairs (`"px"` lights). Windowless Deck 01.

### 4. `crew_quarters` (`v2` — Deck 02 Aft Accommodation Wing, matching `ship-kit.md`!)
- **8 clickable 3D cabin doors (4 Port left, 4 Starboard right — exact same IDs as existing `rooms.json`):**
  - Left (Port) wall (near → far): `cabin_player`, `cabin_elena`, `cabin_sarah`, `cabin_daniel`.
  - Right (Starboard) wall (near → far): `cabin_maya`, `cabin_thomas`, `cabin_olivia`, `cabin_lucas`.
  - Far aft end bulkhead: clean riveted steel/warm-painted bulkhead with horizontal stainless-steel storm grab-rail (no door, no porthole).
  - (`main_corridor` is BEHIND the camera in the bottom exit dock, matching `rooms.json`!)
- **Upgrade from v1:** Replace the flat uniform beige Entry 27 style with genuine `ship-kit.md` architecture — warm cream/putty-painted riveted marine steel bulkheads, subtle overhead clamped pipe/cable tray along the corners, darker matte anti-slip marine deck floor (not plain tan carpet), recessed flush marine steel cabin doors with brushed steel lever handles, and warm brass caged bulkhead sconces casting cozy golden pools down the passage! Keep `4` distinct doors on left and `4` on right clearly separated in perspective (`1.60 m` eye height, `40 mm`, slight asymmetry in subtle details like folded towel hook or fire-extinguisher cabinet on far wall if desired, NO text/numbers on doors!).

## Pipeline, Files & Verification Rules
- **API calls:** Read `OPENAI_API_KEY` and `FAL_KEY` from `.env` (never print secrets). Call `POST https://api.openai.com/v1/images/edits` directly via scratch Python `httpx` script under `/tmp/build-31b/` with `model="gpt-image-2.6-sunburst"`, `size="2048x960"`, `quality="high"`, `image[]` = `[guide.png, prompts/assets/style/swatch/v1.webp]`.
- **Save every prompt version & output:**
  - `prompts/assets/rooms/main_corridor/v3.{md,webp}`
  - `prompts/assets/rooms/lower_stairs/v2.{md,webp}`
  - `prompts/assets/rooms/lower_corridor/v2.{md,webp}`
  - `prompts/assets/rooms/crew_quarters/v2.{md,webp}`
  - (If any image needs a retry for spatial accuracy — especially descending `lower_stairs` in `main_corridor` or unobstructed door in `lower_stairs` — log it as `v4`/`v3` rather than overwriting, and bake the passing version!)
- **SHARP + SAM 3 bake:** Run `tools/build_room_3d.py` sequentially for each of the 4 rooms, outputting into `frontend/static/rooms/<room_id>/` (`albedo.webp`, `depth.png`, `fallback.webp`, `scene.json`) + `frontend/static/rooms/<room_id>/room-entry.json`. Keep WebGL bundle (`albedo.webp + depth.png + scene.json`) well under `1.3 MB` (prefer `< 1.0 MB` WebGL, `< 1.3 MB` including fallback).
- **DISJOINT FILES:** Do NOT edit shared `frontend/static/rooms/rooms.json`, `frontend/scenes.json`, `frontend/static/*` JS/CSS, or `tests/*`! Write per-room `room-entry.json` and put suggested exact centered-16:9 `scenes.json` fallback boxes in your report.
- **Visual QA (MANDATORY):** Render verification overlays showing all SAM 3 hotspot polygons + `"px"` light centers for ALL 4 rooms to `course/evidence/31-spatial-consistency/31b-{main-corridor,lower-stairs,lower-corridor,crew-quarters}-overlay.png` and **visually inspect EVERY overlay yourself** before finishing! Verify:
  1. `main_corridor`: `upper_stairs` climbs UP-LEFT; `lower_stairs` descends DOWN-RIGHT with ZERO fake front risers; 3 doors left (`mess_hall`, `dry_lab`, `wet_lab`), 2 doors right (`editing_room`, `medical_bay`), 7/7 tight polygons.
  2. `lower_stairs`: `main_corridor` TOP-LEFT, stairs go DOWN-RIGHT, `lower_corridor` BOTTOM-RIGHT completely unobstructed by handrails, 2/2 tight polygons.
  3. `lower_corridor`: `lower_stairs` climbs UP-LEFT; `engineering_workshop` + wheel-dogged `engine_room` left; `equipment_storage` right, 4/4 tight polygons.
  4. `crew_quarters`: 8/8 clearly separated cabin doors in `ship-kit.md` warm marine architecture, tight polygons.
- Write concise report to `course/evidence/31-spatial-consistency/31b-spatial-rooms-report.md` (with bundle sizes, API cost, and exact 16:9 fallback boxes).
