# Task 27A: Bridge v3 & Engineering Workshop v1 — Master Paintings & SHARP-Baked 3D Mesh Rooms

## Goal
Produce canon-accurate, ink-and-wash master paintings (`2048 × 960`) and complete SHARP-baked 16-bit depth 3D mesh room bundles (`albedo.webp`, `depth.png`, `fallback.webp`, `scene.json`, `room-entry.json`) for:
1. **`bridge`** (Deck 03 — Command; new prompt version `v3`, since `v1` and `v2` already exist)
2. **`engineering_workshop`** (Deck 01 — Engineering & Working Deck; prompt version `v1`)

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/bridge/v3.md` and `prompts/assets/rooms/bridge/v3.webp` (plus `v4.{md,webp}` ONLY if visual review requires a logged retry)
  - `prompts/assets/rooms/engineering_workshop/v1.md` and `prompts/assets/rooms/engineering_workshop/v1.webp` (plus `v2.{md,webp}` ONLY if visual review requires a logged retry)
  - `frontend/static/rooms/bridge/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `frontend/static/rooms/engineering_workshop/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `course/evidence/27-rooms-and-portraits/27a-bridge-workshop-report.md` (and diagnostic overlay PNGs `course/evidence/27-rooms-and-portraits/27a-*.png`)
  - Scratch files under `/tmp/build-27a/`
- **NEVER edit** `frontend/static/rooms/rooms.json`, `frontend/scenes.json`, `frontend/static/stage.js`, `prompts/assets/CHANGELOG.md`, `docs/prompt-log/game-visuals.md`, `tools/`, or `tests/`. The coordinator merges all `room-entry.json` fragments after parallel workers finish.

## Context to Read First
- `docs/summaries/canon.md` (canon rules, no spoilers)
- `docs/world_bible.md` §3.1 (Bridge) and §3.8 (Engineering Workshop)
- `data/locations.yaml` (`bridge` and `engineering_workshop` exact object IDs)
- `prompts/assets/rooms/medical_bay/v1.md` (exact shared 34-word ink-and-wash style block and level-camera verticality discipline)
- `prompts/assets/rooms/mess_hall/v10.webp`, `prompts/assets/rooms/medical_bay/v1.webp`, `prompts/assets/style/swatch/v1.webp` (visual style targets — match this exact ink-and-wash hand!)
- `frontend/static/rooms/rooms.json` (exact schema of a room entry for `tools/build_room_3d.py`)
- `tools/build_room_3d.py` (CLI supports `--rooms-config <path>` and `--output-dir <path>`)
- Environment: local Apple SHARP CLI is already installed at `/tmp/sharp-exp/.venv/bin/sharp`. Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env` (never print secret values).

## Exact Runtime Object IDs & Canon Rules (Must Match `data/locations.yaml`)

### 1. `bridge` (Deck 03, Sarah Morgan's station)
- **Exact object IDs (all 5 must be clearly visible, separated, and segmented into 3D hotspots):**
  - `bridge_navigation_console` (navigation/radar console with screens showing route/radar — no legible text/digits)
  - `bridge_weather_display` (distinct weather/storm conditions monitor, positioned cleanly apart from nav console)
  - `bridge_log_station` (ship's operational log desk/interface with squared ivory log sheet clipped down)
  - `bridge_comms_console` (radio and satellite communications console with handset/dials)
  - `bridge_noticeboard` (wall-mounted cork/frame noticeboard with pinned shift notices — blank/abstract paper marks, no legible text)
- **Review fixes from `prompts/assets/CHANGELOG.md` (MANDATORY):**
  - **Compact bridge**: two stations and close walls — **NOT** a sprawling row of 9 consoles and 3 chairs!
  - **Clean, well-maintained ship**: no brown rust blotches or heavy grime; only subtle ordinary wear on handled edges.
  - **Distinct viewpoint & light** (do NOT copy Mess Hall's layout): standing inside the compact bridge looking slightly diagonally across the two close console banks beneath **sharply raked forward storm windows** showing dark North Atlantic gale waves and slanting rain; grey-cyan storm daylight/night-storm glow through the forward windows plus one warm recessed instrument/chart lamp on the log/comms side.
  - **Verticals strictly vertical** (level camera, standing eye height) so SHARP recovers clean 3D walls and consoles.
  - **Empty of people** (Sarah's character pin is placed dynamically at runtime!). Leave a clear standing spot in front of/beside the navigation/log area for `people: {"sarah_morgan": [x, y, z]}` that does **not** cover any object hotspot!
  - **Portholes:** Set `"portholes": []` in `room-entry.json` because the bridge has rectangular/raked storm windows (NOT circular hull portholes — `stage.js` porthole cutouts are circular and must not punch circles into rectangular windows).

### 2. `engineering_workshop` (Deck 01, Daniel Reyes's station)
- **Exact object IDs (all 4 must be clearly visible, separated, and segmented into 3D hotspots):**
  - `engineering_maintenance_terminal` (bolted contemporary industrial maintenance/fault-log computer terminal on a console stand)
  - `engineering_parts_cabinet` (tall bolted steel cabinet with stepped labeled-style shallow spare-parts drawers — no legible text)
  - `engineering_workbench` (heavy bolted steel workbench with secured/clipped hand tools and a contemporary pump/generator housing assembly under service)
  - `engineering_safety_board` (wall-mounted safety protocol and routine maintenance noticeboard — blank/abstract paper shapes, no legible text)
- **Review fixes from `prompts/assets/CHANGELOG.md` (MANDATORY):**
  - **Contemporary marine equipment ONLY**: show a modern marine pump/generator unit or electric drive assembly — **NEVER** a Victorian/steam-age spoked flywheel!
  - **Well-maintained contemporary working workshop**: grey-zinc and muted slate-blue steel bulkheads, studded anti-slip deck, overhead cool-white fluorescent strip + warm work-lamp pool over the workbench; no brown rust blotches everywhere (keep wear strictly localized to the workbench surface and handled tool edges).
  - **Deck 01 below/near waterline**: enclosed industrial space — **NO sea porthole or exterior window** (`"portholes": []`).
  - **Level camera, strictly vertical walls**, standing eye height, edge-to-edge painting with no paper border, empty of people, no legible text/digits, no loose unclipped gear.
  - Leave a clear standing spot beside the workbench/terminal for `people: {"daniel_reyes": [x, y, z]}` that does **not** overlap any object hotspot!

## Pipeline Steps
1. **Optional fast PIL grey-box layout sketch** (recommended, matching `medical_bay/v1.md` which succeeded first try!):
   - For each room, draw a clean `2048 × 960` 3D-perspective grey-box layout guide in `/tmp/build-27a/` showing strictly vertical wall corners, floor plane, and well-separated bounding volumes for every required object so nothing overlaps and SAM 3 can segment each object cleanly.
2. **Generate master paintings (`2048 × 960`, OpenAI `gpt-image-2.6-sunburst`, `quality="high"`):**
   - Save exact prompts to `prompts/assets/rooms/bridge/v3.md` and `prompts/assets/rooms/engineering_workshop/v1.md` (start with the exact 34-word style block from `prompts/assets/rooms/medical_bay/v1.md`).
   - Call `POST https://api.openai.com/v1/images/edits` with `model="gpt-image-2.6-sunburst"`, `size="2048x960"`, `quality="high"`, passing Image 1 = grey-box guide and Image 2 = `prompts/assets/style/swatch/v1.webp` (so linework, watercolor wash, and paper grain match Mess Hall v10 and Medical Bay v1).
   - Inspect each generated painting visually with `read_file`! Verify:
     - Style matches `mess_hall/v10.webp` and `medical_bay/v1.webp` (ink-and-wash, no glossy/photorealistic rendering, no paper border).
     - All required objects are distinct, unoccluded, and canon-accurate (compact bridge with 2 stations; modern pump/generator with NO spoked flywheel in workshop; NO people; NO legible text/digits; strictly vertical edges).
     - At most 1 logged retry (`bridge/v4` or `engineering_workshop/v2`) if any check fails.
   - Save final `2048 × 960` WebP masters to `prompts/assets/rooms/bridge/v3.webp` and `prompts/assets/rooms/engineering_workshop/v1.webp` (or retry version).
3. **Create per-room config fragments & run `tools/build_room_3d.py`:**
   - Write `frontend/static/rooms/bridge/room-entry.json` (wrapped as `{"bridge": {"objects": ..., "lights": ..., "portholes": [], "people": {"sarah_morgan": [x, y, z]}}}`) and `frontend/static/rooms/engineering_workshop/room-entry.json` (`{"engineering_workshop": {...}}`).
   - Run:
     ```bash
     uv run python -m tools.build_room_3d bridge prompts/assets/rooms/bridge/v3.webp \
       --rooms-config frontend/static/rooms/bridge/room-entry.json \
       --output-dir frontend/static/rooms/bridge
     uv run python -m tools.build_room_3d engineering_workshop prompts/assets/rooms/engineering_workshop/v1.webp \
       --rooms-config frontend/static/rooms/engineering_workshop/room-entry.json \
       --output-dir frontend/static/rooms/engineering_workshop
     ```
     (If SHARP hits a transient MPS memory error because parallel workers ran simultaneously, sleep 10 s and retry once.)
4. **Verify every hotspot polygon, depth map, light position, and NPC pin visually:**
   - Render an overlay diagnostic PNG (`course/evidence/27-rooms-and-portraits/27a-bridge-overlay.png` and `27a-workshop-overlay.png`) drawing each SAM 3 polygon, object ID label, light position, and projected NPC pin position on top of `albedo.webp`, and inspect BOTH overlays with `read_file`!
   - Confirm:
     - Every single object ID from `data/locations.yaml` is in `scene.json["hotspots"]`, has `>= 4` polygon points, tight SAM 3 mask on the actual object (not a stray wall/floor), and `depth_z < -0.5`.
     - Light coordinates in `room-entry.json` match the visible lamp/window positions in 3D SHARP coordinates (unprojecting `[u, v]` using `depth.png` / `focal_px` to verify!).
     - NPC pin (`sarah_morgan`, `daniel_reyes`) projects to a natural standing floor/mid-body spot that does NOT overlap any object hotspot box by at least 30 px.
     - Total bundle size (`albedo.webp + depth.png + scene.json`) is `< 1.5 MB` per room.
   - Re-run `build_room_3d.py --skip-sharp` if you tweak `hint_box`, `phrases`, `lights`, or `people` (fast, reuses cached SHARP PLY & SAM 3 masks!).
5. **Write concise report (`< 350` words) in `course/evidence/27-rooms-and-portraits/27a-bridge-workshop-report.md`:**
   - Exact OpenAI & SAM 3 call counts + estimated cost, SHARP times, bundle KB sizes, `z_min/z_max`, every hotspot box/depth, and honest visual notes.
   - Include suggested `frontend/scenes.json` percentage boxes (for fallback mode) in the report so the coordinator can copy them cleanly when merging.

Placement: this machine (local).
