# Task 27C: Editing Room v1, Crew Quarters v1 & Player Cabin v1 — Master Paintings & SHARP-Baked 3D Mesh Rooms

## Goal
Produce canon-accurate, ink-and-wash master paintings (`2048 × 960`) and complete SHARP-baked 16-bit depth 3D mesh room bundles (`albedo.webp`, `depth.png`, `fallback.webp`, `scene.json`, `room-entry.json`) for:
1. **`editing_room`** (Deck 02 — Documentary Editing Room, Lucas Weber's station; prompt version `v1`)
2. **`crew_quarters`** (Deck 02 — Crew Quarters corridor connecting all 8 cabins; prompt version `v1`)
3. **`cabin_player`** (Deck 02 — Player's start room / Room B; prompt version `v1` — the very first screen players see when opening the game!)

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/editing_room/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if visual review requires a logged retry)
  - `prompts/assets/rooms/crew_quarters/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if visual review requires a logged retry)
  - `prompts/assets/rooms/cabin_player/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if visual review requires a logged retry)
  - `frontend/static/rooms/editing_room/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `frontend/static/rooms/crew_quarters/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `frontend/static/rooms/cabin_player/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `course/evidence/27-rooms-and-portraits/27c-editing-quarters-cabin-report.md` (and overlay PNGs `course/evidence/27-rooms-and-portraits/27c-*.png`)
  - Scratch files under `/tmp/build-27c/`
- **NEVER edit** `frontend/static/rooms/rooms.json`, `frontend/scenes.json`, `frontend/static/stage.js`, `prompts/assets/CHANGELOG.md`, `docs/prompt-log/game-visuals.md`, `tools/`, or `tests/`. The coordinator merges all `room-entry.json` fragments after parallel workers finish.

## Context to Read First
- `docs/summaries/canon.md` (note Room B bunk layout & Crew Quarters)
- `docs/world_bible.md` §3.6 (Crew Quarters / Cabins) and §3.7 (Documentary Editing Room)
- `data/locations.yaml` (`editing_room`, `crew_quarters`, `cabin_player` exact object & exit IDs)
- `prompts/assets/rooms/medical_bay/v1.md`, `prompts/assets/rooms/mess_hall/v10.webp`, `prompts/assets/rooms/medical_bay/v1.webp`, `prompts/assets/style/swatch/v1.webp`
- `frontend/static/rooms/rooms.json` and `tools/build_room_3d.py`
- Environment: local Apple SHARP CLI is at `/tmp/sharp-exp/.venv/bin/sharp`. Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env` (never print secret values).

## Exact Runtime Object/Exit IDs & Canon Rules (Must Match `data/locations.yaml`)

### 1. `editing_room` (Deck 02, Lucas Weber's station)
- **Exact runtime `object_ids` (ALL 4 must be clearly visible, separated, and segmented into 3D hotspots):**
  - `editing_workstation` — bolted converted survey desk with black editing laptop/monitor showing a muted timeline frame (no legible text), anchored keyboard/mouse
  - `camera_storage` — professional documentary video camera secured by a broad strap in a charging dock + large hooked **violet headphone ear cups** on a locking bulkhead hook right beside it
  - `media_drive_case` — rugged latched hard-case / organized stack of labeled-looking portable media drives (no legible text)
  - `editing_shot_list` — pinned thumbnail sketches / storyboards on the bulkhead above the desk in a warm local pool of amber task light
- **Visual identity & canon rules:**
  - **Darkest of the core rooms**, intimate pocket of slate-blue/dusty-indigo bulkheads (`#5a6776`–`#687482`) lit by ONE focused warm amber desk task lamp over the pinned sketches and laptop; deep ink accents on camera body & headphones; no brown rust blotches.
  - **NO sea porthole** (`"portholes": []`) so it stays enclosed and dark.
  - Level camera, strictly vertical walls, standing eye height, edge-to-edge with no paper border, empty of people, no legible text/digits.
  - Leave a clear standing spot beside the desk for `people: {"lucas_weber": [x, y, z]}` that does **not** overlap any hotspot by `>= 30 px`!

### 2. `crew_quarters` (Deck 02 accommodation corridor)
- **Runtime IDs:** `data/locations.yaml` has `objects: {}` and 9 exits (`main_corridor` behind camera + 8 cabin exits). Because `frontend/static/stage.js` projects ANY hotspot key matching a button's `data-target` (including `move` exit buttons!), put all **8 cabin door exits** in `room-entry.json["crew_quarters"]["objects"]` so every recessed cabin door is directly clickable in 3D:
  - Left wall, near to far: `cabin_player`, `cabin_elena`, `cabin_sarah`, `cabin_daniel`
  - Right wall, near to far: `cabin_maya`, `cabin_thomas`, `cabin_olivia`, `cabin_lucas`
  - (`main_corridor` is behind the camera and stays a clean bottom exit button automatically.)
- **Review fixes from `prompts/assets/CHANGELOG.md` (MANDATORY):**
  - **NEVER two flat regular rows of doors!** Draw **4 closed cabin doors on the left** and **4 closed cabin doors on the right** set inside **explicitly staggered bulkhead recesses** with sawtooth shadow pockets, small warm amber low recess lights, and generous perspective separation so even the distant pair of doors are clearly clickable and distinct!
  - **Blank painted bulkhead at the far end** (NO door at the far end!).
  - Warm private living-space palette: cream/biscuit painted steel walls, pale warm-grey doors, warm ochre-grey anti-slip deck, well-maintained (no brown blotches).
  - **NO sea porthole** (`"portholes": []`), `people: {}`, strictly vertical door jambs, level camera, no legible text/numbers on doors, edge-to-edge painting with no paper border.

### 3. `cabin_player` (Deck 02 — Player's start room / Room B!)
- **Exact runtime IDs to segment in `room-entry.json["cabin_player"]["objects"]`:**
  - `player_desk` — bolted compact steel-and-wood ship cabin desk with a closed leather-bound auditor's case notebook and clipped pen under a warm small desk sconce (tidy, secured, no loose clutter)
  - `crew_quarters` — closed marine cabin door with steel handle on the side wall leading back out to the Crew Quarters corridor! (Putting `crew_quarters` in `objects` makes the cabin door itself clickable in 3D so players click the door to step into the corridor!)
- **Canon & visual identity (`docs/summaries/canon.md` Room B):**
  - Compact, warm, cozy ship sleeping cabin (Deck 02, Room B): bolted stacked twin steel-framed bunk beds with neatly tucked grey-navy blankets on one side, warm cream painted steel bulkheads, bolted `player_desk` on the opposite side, closed cabin door (`crew_quarters`) on the near-right or far-left interior bulkhead.
  - **Back exterior hull wall (`y1`) ONLY**: include ONE round brass-and-steel storm porthole showing dark stormy North Atlantic waves and rain! Measure its exact `[cx, cy]` and `radius_px` on the `2048 × 960` master image and put it in `"portholes"` so the **very first room of the game** has live animated waves, rolling swell, warm desk lamp glow, and coordinated storm lightning! (Never place a porthole on left/right interior walls.)
  - `people: {}`, strictly vertical walls, level camera, well-maintained, no people, no legible text/digits, edge-to-edge painting with no paper border.

## Pipeline Steps
1. **Draw clean `2048 × 960` PIL grey-box layout sketches** in `/tmp/build-27c/` for all 3 rooms with strictly vertical wall corners and well-separated objects/doors. (For `crew_quarters`, make the staggered door recesses and generous spacing explicit in the grey-box geometry so all 8 doors are cleanly segmentable!)
2. **Generate master paintings (`2048 × 960`, OpenAI `gpt-image-2.6-sunburst`, `quality="high"`):**
   - Save exact prompts to `prompts/assets/rooms/{editing_room,crew_quarters,cabin_player}/v1.md`, starting with the exact 34-word style block from `prompts/assets/rooms/medical_bay/v1.md`.
   - Call `POST https://api.openai.com/v1/images/edits` with Image 1 = grey-box guide and Image 2 = `prompts/assets/style/swatch/v1.webp`.
   - Visually inspect all 3 outputs via `read_file`! Verify style consistency with `mess_hall/v10.webp` and `medical_bay/v1.webp`, canon accuracy, strictly vertical edges, no people, no legible text, no paper border. At most 1 logged retry per room if needed.
   - Save final `2048 × 960` WebPs to `prompts/assets/rooms/<id>/v1.webp` (or retry version).
3. **Create `room-entry.json` fragments & run `tools/build_room_3d.py`:**
   - Write `frontend/static/rooms/<id>/room-entry.json` for all 3 rooms and run `tools/build_room_3d.py` with `--rooms-config` and `--output-dir` (sleep 10 s and retry once if parallel SHARP MPS collides).
   - For `cabin_player`, verify the porthole's `[cx, cy]` and `radius_px` precisely on `v1.webp` and include `beam_dir` aimed down/inward across the cabin desk/bunk.
4. **Verify overlays visually (`read_file`):**
   - Render `course/evidence/27-rooms-and-portraits/27c-editing-overlay.png`, `27c-quarters-overlay.png`, and `27c-cabin-overlay.png` with every SAM 3 polygon, hotspot ID, porthole circle (for `cabin_player`), light position, and Lucas's pin (`editing_room`).
   - Inspect all 3 overlays with `read_file`: verify every required hotspot has a clean tight mask (`>= 4` pts, `depth_z < -0.5`), Lucas's pin is clear of all hotspots by `>= 30 px`, and each bundle (`albedo.webp + depth.png + scene.json`) is `< 1.5 MB`.
5. **Write concise report (`< 350` words) in `course/evidence/27-rooms-and-portraits/27c-editing-quarters-cabin-report.md`:**
   - API calls & estimated cost, SHARP times, bundle KB sizes, `z_min/z_max`, hotspot verification summary, and suggested `frontend/scenes.json` percentage fallback boxes for all 3 rooms.

Placement: this machine (local).
