# Task 30A: First-Person 3D Corridors — `main_corridor` (8 Exits) & `lower_corridor` (4 Exits)

## Goal
Keep the player **100% first-person inside the *RV Meridian*** by painting (`2048×960`) and SHARP-baking (`< 1.3 MB` each) two moody eye-level 3D corridors following `prompts/assets/style/ship-kit.md`:
1. **`main_corridor`** (Deck 02 main spine — all **8** exits visibly painted & clickable directly in 3D!)
2. **`lower_corridor`** (Deck 01 engineering passage — all **4** exits visibly painted & clickable directly in 3D!)

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/main_corridor/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if visual review needs 1 logged retry)
  - `prompts/assets/rooms/lower_corridor/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if visual review needs 1 logged retry)
  - `frontend/static/rooms/main_corridor/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `frontend/static/rooms/lower_corridor/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `course/evidence/30-first-person-corridors/30a-corridors-report.md` and overlay PNGs `30a-main-corridor-overlay.png`, `30a-lower-corridor-overlay.png`
  - Scratch files under `/tmp/build-30a/`
- **NEVER edit** `frontend/static/rooms/rooms.json`, `frontend/scenes.json`, `frontend/static/stage.js`, `frontend/static/scene.js`, `tools/`, `tests/`, `prompts/assets/CHANGELOG.md`, or `docs/prompt-log/game-visuals.md`. (The coordinator merges both `room-entry.json` fragments after 30A & 30B finish.)

## Context to Read First
- `prompts/assets/style/ship-kit.md` (MANDATORY *RV Meridian* hardware & 40 mm level-camera pinhole discipline!)
- `prompts/assets/rooms/mess_hall/v10.webp`, `prompts/assets/rooms/medical_bay/v1.webp`, `prompts/assets/rooms/crew_quarters/v1.webp` (match this exact ink-and-wash hand, rivet seams, top clamped pipes/cable trays, oval-studded deck, marine doors, and warm-vs-cool contrast!)
- `prompts/assets/style/swatch/v1.webp` (Image 2 style reference)
- `data/locations.yaml` (`main_corridor` lines 60–66 and `lower_corridor` lines 302–308 exact `connects_to` IDs!)
- `tools/build_room_3d.py` (supports `--rooms-config`, `--output-dir`, `"px"` auto-unprojected lights up to 4 lights!)
- Local SHARP CLI is at `/tmp/sharp-exp/.venv/bin/sharp`. Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env` (never print secret values).

## Exact 3D Layouts & Clickable Exit IDs (Must Match `data/locations.yaml`)

### 1. `main_corridor` (Deck 02 — ALL 8 exits clickable in 3D!)
- **Exact `room-entry.json["main_corridor"]["objects"]` keys (all 8 exits from `data/locations.yaml`):**
  - Left receding bulkhead (3 generously spaced staggered recessed marine doors, near → far):
    1. `wet_lab` — near-left heavy steel lab door with small glazed viewing panel showing cool pale-green wet lab dimly inside (canon: `World §2.2` viewing panel!).
    2. `dry_lab` — mid-left matching heavy steel lab door with small glazed viewing panel showing muted blue-slate dry lab dimly inside.
    3. `mess_hall` — far-left marine door with warm amber glow spilling softly through its small glazed inset!
  - Right receding bulkhead (3 generously spaced staggered recessed marine doors, near → far):
    4. `medical_bay` — near-right clean steel marine door (NO red cross, NO glazed public view into confidential medical bay per `World §2.2`!).
    5. `crew_quarters` — mid-right warm pale-grey accommodation passage hatch/door.
    6. `editing_room` — far-right darker slate-indigo marine door.
  - Back bulkhead (`y1`, separated cleanly by a riveted central steel pillar):
    7. `upper_stairs` — back-left open steel companionway staircase with tubular handrails **ascending up** toward Deck 03 Bridge (cool grey-cyan storm light descending from above!).
    8. `lower_stairs` — back-right recessed companionway hatch & steel steps **descending down** toward Deck 01 Engineering (warm/industrial handrail & safety coaming!).
- **Composition & ship-kit rules:**
  - True 40 mm level-camera 3D pinhole guide (`/tmp/build-30a/main_corridor_guide.png`, `2048×960`, `focal_px = 1568`, standing eye height `1.60 m`, zero pitch/roll so every door jamb is strictly vertical!).
  - **Do NOT let the 6 side doors squash together** — space the near, mid, and far doors cleanly along the receding corridor walls (just like `crew_quarters/v1.webp`, which has 8 easily clickable doors!), and keep `upper_stairs` (back-left) and `lower_stairs` (back-right) broad and unmistakable!
  - **Atmosphere:** Painted pale-grey/blue-slate riveted steel corridor bulkheads, continuous clamped steel pipe & strapped cable tray hugging the upper 8–10%, matte grey oval-studded anti-slip deck, 2–3 caged warm amber bulkhead sconces along the passage casting rhythmic warm pools into cool blue-grey corners (NOT flat uniform lighting!).
  - Interior corridor → `"portholes": []`, `"windows": []`, `"people": {}`.
  - Empty of people, NO red cross, NO writing/signs/door numbers/legible text, NO paper border.

### 2. `lower_corridor` (Deck 01 — ALL 4 exits clickable in 3D!)
- **Exact `room-entry.json["lower_corridor"]["objects"]` keys (all 4 exits from `data/locations.yaml`):**
  1. `engineering_workshop` — near-left heavy industrial marine steel door with subtle warm work-lamp glow in a narrow slit/frame.
  2. `engine_room` — mid-left heavy bolted acoustic steel bulkhead door with stout wheel-dog / reinforced latch & subtle muted yellow-black threshold coaming (reads immediately as hazardous/locked!).
  3. `equipment_storage` — right receding bulkhead: broad double-latched utilitarian steel storage room door with flush handles & cargo stanchion beside it.
  4. `lower_stairs` — back bulkhead (`y1`, center-right): steep bolted open-tread steel companionway staircase with brushed handrails **ascending upward** toward Deck 02 with warmer landing light from above!
- **Composition & ship-kit rules:**
  - True 40 mm level-camera 3D pinhole guide (`/tmp/build-30a/lower_corridor_guide.png`, `2048×960`, `focal_px = 1568`, standing eye height `1.60 m`, slight yaw `~-6°`, strictly vertical walls/door jambs!).
  - **Atmosphere:** Industrial Deck 01 below waterline — deeper slate-blue & zinc-grey riveted steel bulkheads, thicker clamped overhead pipe & conduit bundle hugging the top 10%, dark matte oval-studded anti-slip deck, ONE warm amber caged bulkhead sconce near the workshop/stairs contrasting against a cool overhead fluorescent strip and deep cool machinery shadows (well-maintained, no brown rust blotches!).
  - Windowless Deck 01 → `"portholes": []`, `"windows": []`, `"people": {}`.
  - Empty of people, NO legible text/signs/digits, NO paper border.

## Pipeline Steps
1. Render true 40 mm 3D pinhole grey-box guides for both corridors in `/tmp/build-30a/`.
2. Generate both `2048×960` masters via direct `POST https://api.openai.com/v1/images/edits` (pre-approved scratch Python `httpx` or `curl` runner under `/tmp/build-30a/`, `model="gpt-image-2.6-sunburst"`, `size="2048x960"`, `quality="high"`, Image 1 = 3D guide, Image 2 = `prompts/assets/style/swatch/v1.webp`).
   - Save prompts to `prompts/assets/rooms/{main_corridor,lower_corridor}/v1.md` (starting with exact 34-word style block from `mess_hall/v7.md`).
   - Visually inspect BOTH paintings via `read_file`! Verify all 8 (`main_corridor`) and 4 (`lower_corridor`) exits are distinct, vertical, canon-accurate, match `mess_hall/v10` & `medical_bay/v1` ink-and-wash hand, zero text, zero paper border. At most 1 logged retry (`v2`) per corridor.
   - Save chosen masters to `prompts/assets/rooms/{main_corridor,lower_corridor}/v1.webp` (or promoted retry).
3. Write `frontend/static/rooms/{main_corridor,lower_corridor}/room-entry.json` using `"px"` exact fixture centers for painted sconces/strips (`1–3` lights per corridor) and clean SAM 3 `phrases`/`hint_box` for every exit.
4. Run `tools/build_room_3d.py` sequentially for both corridors (`--rooms-config` & `--output-dir`; if parallel SHARP MPS with 30B collides, sleep 10 s and retry once).
5. Render & visually inspect `course/evidence/30-first-person-corridors/30a-main-corridor-overlay.png` and `30a-lower-corridor-overlay.png` verifying every single exit (`8/8` and `4/4`) has a tight SAM 3 polygon (`>= 4` pts, `depth_z < -0.5`), accurate `"px"` lights, and bundle size `< 1.4 MB`.
6. Write concise report (`< 300` words) in `course/evidence/30-first-person-corridors/30a-corridors-report.md` including API cost, bundle KB, `z_min/z_max`, and exact suggested `frontend/scenes.json` percentage boxes for all exits.

Placement: this machine (local).
