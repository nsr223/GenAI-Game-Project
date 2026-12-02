# Task 30B: First-Person 3D Stairwells — `upper_stairs` (Deck 02↔03) & `lower_stairs` (Deck 01↔02)

## Goal
Keep the player **100% first-person inside the *RV Meridian*** by painting (`2048×960`) and SHARP-baking (`< 1.3 MB` each) two atmospheric eye-level 3D marine stairwells following `prompts/assets/style/ship-kit.md`:
1. **`upper_stairs`** (Deck 02 ↔ Deck 03 — clickable 3D exits to `bridge` and `main_corridor`, plus a calibrated back-wall brass storm porthole!)
2. **`lower_stairs`** (Deck 01 ↔ Deck 02 — clickable 3D exits to `main_corridor` and `lower_corridor`!)

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/upper_stairs/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if visual review needs 1 logged retry)
  - `prompts/assets/rooms/lower_stairs/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if visual review needs 1 logged retry)
  - `frontend/static/rooms/upper_stairs/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `frontend/static/rooms/lower_stairs/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `course/evidence/30-first-person-corridors/30b-stairs-report.md` and overlay PNGs `30b-upper-stairs-overlay.png`, `30b-lower-stairs-overlay.png`
  - Scratch files under `/tmp/build-30b/`
- **NEVER edit** `frontend/static/rooms/rooms.json`, `frontend/scenes.json`, `frontend/static/stage.js`, `frontend/static/scene.js`, `tools/`, `tests/`, `prompts/assets/CHANGELOG.md`, or `docs/prompt-log/game-visuals.md`. (The coordinator merges both `room-entry.json` fragments after 30A & 30B finish.)

## Context to Read First
- `prompts/assets/style/ship-kit.md` (MANDATORY *RV Meridian* hardware & 40 mm level-camera pinhole discipline!)
- `prompts/assets/rooms/mess_hall/v10.webp`, `prompts/assets/rooms/medical_bay/v1.webp`, `prompts/assets/rooms/bridge/v4.webp`, `prompts/assets/rooms/engineering_workshop/v2.webp` (match this exact ink-and-wash hand, rivet seams, clamped pipes, oval-studded steel deck, brass porthole, and warm-vs-cool contrast!)
- `prompts/assets/style/swatch/v1.webp` (Image 2 style reference)
- `data/locations.yaml` (`upper_stairs` lines 51–57 and `lower_stairs` lines 293–299 exact `connects_to` IDs!)
- `tools/build_room_3d.py` (supports `--rooms-config`, `--output-dir`, `"px"` auto-unprojected lights, and `portholes`!)
- Local SHARP CLI is at `/tmp/sharp-exp/.venv/bin/sharp`. Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env` (never print secret values).

## Exact 3D Layouts & Clickable Exit IDs (Must Match `data/locations.yaml`)

### 1. `upper_stairs` (Deck 02 ↔ Deck 03 — Bridge companionway!)
- **Exact `room-entry.json["upper_stairs"]["objects"]` keys (both exits from `data/locations.yaml`):**
  1. `bridge` — left/center-left ascending bolted steel companionway stairs with brushed tubular handrails climbing up to a closed heavy steel weather-sealed **Bridge hatch/door** at the upper landing (cool grey-cyan storm light spilling softly around the upper companionway!).
  2. `main_corridor` — right receding bulkhead / lower landing: closed heavy steel marine **Main corridor door** with lever handle and small glazed inset glowing softly with warm Deck 02 corridor light!
- **Back exterior hull wall (`y1`) ONLY:**
  - Include ONE chunky round brass-and-steel dog-bolt **storm porthole** (matching Mess Hall & Medical Bay!) on the upper back bulkhead between the ascending stairs and the right landing, showing dark stormy North Atlantic waves & slanting rain! Measure its **inner glazing** `[cx, cy]` and `radius_px` precisely (strictly inside the inner brass bezel, NEVER clipping the brass flange!).
- **Atmosphere & ship-kit rules:**
  - True 40 mm level-camera 3D pinhole guide (`/tmp/build-30b/upper_stairs_guide.png`, `2048×960`, `focal_px = 1568`, standing eye height `1.60 m`, slight yaw `~+8°`, strictly vertical bulkhead edges & door jambs, NO heavy ceiling slab crushing the top!).
  - Painted pale blue-grey riveted steel stairwell bulkheads, top clamped steel pipe & conduit, matte grey oval-studded landing deck & anti-slip stair treads, ONE warm amber caged landing sconce on the right wall near the `main_corridor` door contrasting dramatically against cool storm blue from the porthole and upper bridge stair!
  - `people: {}`, `windows: []`, empty of people, NO legible text/signs/digits, NO paper border.

### 2. `lower_stairs` (Deck 01 ↔ Deck 02 — Engineering companionway!)
- **Exact `room-entry.json["lower_stairs"]["objects"]` keys (both exits from `data/locations.yaml`):**
  1. `main_corridor` — right/upper-right ascending steel companionway stairs & tubular handrails climbing up to a closed heavy marine **Main corridor door** at the upper landing bathed in warm amber landing sconce light!
  2. `lower_corridor` — left/lower-left descending steel steps & caged industrial handrail leading down to a heavy bolted steel **Lower corridor door** in cooler slate-blue engineering light!
- **Atmosphere & ship-kit rules:**
  - True 40 mm level-camera 3D pinhole guide (`/tmp/build-30b/lower_stairs_guide.png`, `2048×960`, `focal_px = 1568`, standing eye height `1.60 m`, slight yaw `~-8°`, strictly vertical bulkhead edges & door jambs, NO low ceiling slab!).
  - Windowless internal steel stairwell (`"portholes": []`, `"windows": []`, `"people": {}`) — deeper slate-grey & zinc-blue riveted bulkhead plates, vertical clamped pipe/cable-tray riser along the stairwell wall, dark matte oval-studded anti-slip treads, ONE warm caged sconce near the upper Deck 02 door contrasting against a cool industrial bulkhead tube near the lower Deck 01 door!
  - Well-maintained (no brown rust blotches), empty of people, NO legible text/signs/digits, NO paper border.

## Pipeline Steps
1. Render true 40 mm 3D pinhole grey-box guides for both stairwells in `/tmp/build-30b/`.
2. Generate both `2048×960` masters via direct `POST https://api.openai.com/v1/images/edits` (pre-approved scratch Python `httpx` or `curl` runner under `/tmp/build-30b/`, `model="gpt-image-2.6-sunburst"`, `size="2048x960"`, `quality="high"`, Image 1 = 3D guide, Image 2 = `prompts/assets/style/swatch/v1.webp`).
   - Save prompts to `prompts/assets/rooms/{upper_stairs,lower_stairs}/v1.md` (starting with exact 34-word style block from `mess_hall/v7.md`).
   - Visually inspect BOTH paintings via `read_file`! Verify both exits in each stairwell are unmistakable, strictly vertical, match `mess_hall/v10` & `medical_bay/v1` ink-and-wash craft, zero text, zero paper border. At most 1 logged retry (`v2`) per stairwell.
   - Save chosen masters to `prompts/assets/rooms/{upper_stairs,lower_stairs}/v1.webp` (or promoted retry).
3. Write `frontend/static/rooms/{upper_stairs,lower_stairs}/room-entry.json` using `"px"` exact fixture centers for painted sconces/tubes, exact inner-glazing `"px"` + `"radius_px"` for `upper_stairs`'s back-wall porthole, and clean SAM 3 `phrases`/`hint_box` for all exits.
4. Run `tools/build_room_3d.py` sequentially for both stairwells (`--rooms-config` & `--output-dir`; if parallel SHARP MPS with 30A collides, sleep 10 s and retry once).
5. Render & visually inspect `course/evidence/30-first-person-corridors/30b-upper-stairs-overlay.png` (including a zoomed inner-glazing porthole inset!) and `30b-lower-stairs-overlay.png` verifying every exit (`2/2` and `2/2`) has a tight SAM 3 polygon (`>= 4` pts, `depth_z < -0.5`), accurate `"px"` lights, tight inner-bezel porthole fit, and bundle `< 1.4 MB`.
6. Write concise report (`< 300` words) in `course/evidence/30-first-person-corridors/30b-stairs-report.md` including API cost, bundle KB, `z_min/z_max`, and exact suggested `frontend/scenes.json` percentage boxes for both stairwells.

Placement: this machine (local).
