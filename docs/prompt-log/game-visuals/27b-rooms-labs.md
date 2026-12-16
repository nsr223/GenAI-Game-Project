# Task 27B: Wet Laboratory v1 & Dry Laboratory v1 — Master Paintings & SHARP-Baked 3D Mesh Rooms

## Goal
Produce canon-accurate, ink-and-wash master paintings (`2048 × 960`) and complete SHARP-baked 16-bit depth 3D mesh room bundles (`albedo.webp`, `depth.png`, `fallback.webp`, `scene.json`, `room-entry.json`) for:
1. **`wet_lab`** (Deck 02 — Research & Living; prompt version `v1`)
2. **`dry_lab`** (Deck 02 — Research & Living; prompt version `v1`)

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/wet_lab/v1.md` and `prompts/assets/rooms/wet_lab/v1.webp` (plus `v2.{md,webp}` ONLY if visual review requires a logged retry)
  - `prompts/assets/rooms/dry_lab/v1.md` and `prompts/assets/rooms/dry_lab/v1.webp` (plus `v2.{md,webp}` ONLY if visual review requires a logged retry)
  - `frontend/static/rooms/wet_lab/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `frontend/static/rooms/dry_lab/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `course/evidence/27-rooms-and-portraits/27b-labs-report.md` (and diagnostic overlay PNGs `course/evidence/27-rooms-and-portraits/27b-*.png`)
  - Scratch files under `/tmp/build-27b/`
- **NEVER edit** `frontend/static/rooms/rooms.json`, `frontend/scenes.json`, `frontend/static/stage.js`, `prompts/assets/CHANGELOG.md`, `docs/prompt-log/game-visuals.md`, `tools/`, or `tests/`. The coordinator merges all `room-entry.json` fragments after parallel workers finish.

## Context to Read First
- `docs/summaries/canon.md` (CRITICAL spoiler & crime-scene rules)
- `docs/summaries/visuals-audio.md` (wet lab & dry lab visual constraints)
- `docs/world_bible.md` §2.2 (ship layout & shared `lab_internal_door` + corridor viewing panels), §3.2 (Wet Lab), §3.3 (Dry Lab)
- `data/locations.yaml` (`shared_objects.lab_internal_door`, `wet_lab`, `dry_lab` exact object IDs)
- `prompts/assets/rooms/medical_bay/v1.md`, `prompts/assets/rooms/mess_hall/v10.webp`, `prompts/assets/rooms/medical_bay/v1.webp`, `prompts/assets/style/swatch/v1.webp`
- `frontend/static/rooms/rooms.json` and `tools/build_room_3d.py`
- Environment: local Apple SHARP CLI is at `/tmp/sharp-exp/.venv/bin/sharp`. Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env` (never print secret values).

## Exact Runtime Object IDs & Canon Rules (Must Match `data/locations.yaml` + `shared_objects`)

### 1. `wet_lab` (Deck 02, crime scene; no NPC stationed inside)
- **Exact runtime `object_ids` (ALL 9 must be visible, well-separated, and segmented into 3D hotspots):**
  1. `wet_lab_sampling_apparatus` — automated seawater sampling & filtration station with pump, braided hoses, rotary selector, collection weighing platform, and **broad hinged metal service cover** (closed or resting normally; do NOT draw gore or blood)
  2. `wet_lab_calibration_station` — calibration bench/rack holding tools and a **squat 2 kg stainless-steel cylindrical reference mass** nestled ordinarily with calibration tools (CRITICAL: **never** spotlight, dramatize, or make it look like a weapon!)
  3. `wet_lab_sample_bench` — stainless bench with strapped sample containers, sample rack, and controlled experimental seawater tanks
  4. `wet_lab_treatment_unit` — compact flow-through dosing-and-mixing unit with secured reagent bottles/tubing
  5. `wet_lab_workstation` — bolted local equipment status monitor/workstation (muted screen, no legible text)
  6. `wet_lab_storage_cabinet` — latched steel supplies & PPE cabinet
  7. `wet_lab_door_main` — heavy steel marine door leading to the main corridor (frame the room from an angled interior corner so this door sits clearly on one side wall, e.g. near-left!)
  8. `wet_lab_viewing_panel` — the **small glazed viewing panel** inset into `wet_lab_door_main` (segment the glazed window pane itself tightly inside the door so both door and viewing panel are clearly clickable!)
  9. `lab_internal_door` — the **shared internal marine door with a small glazed window** connecting to the Dry Lab (place on the opposite interior bulkhead, e.g. far-right wall, matching `docs/world_bible.md` §2.2!)
- **Canon & spoiler rules (MANDATORY):**
  - **NO dead body, NO blood, NO gore!** (`docs/summaries/visuals-audio.md`: *"Don't draw the body or make the mass look like a weapon in default art."*) Optionally a discreet yellow-and-black **barrier tape** stanchion/strip near the floor beside the sampling apparatus if tasteful, OR keep clean working lab without inventing any "freshly scrubbed drain" or crime-scene clue spotlight.
  - **Hull orientation (`docs/world_bible.md` §2.2):** Exterior sea porthole is permitted **ONLY on the far back hull wall (`y1`)** — **NEVER** on left/right interior bulkheads! Including one small round brass-and-steel storm porthole on the far back wall (`y1`) gives live animated sea waves & storm lightning; if space is tight, `"portholes": []` is also valid.
  - Humid, cool pale-green/slate-steel marine lab mood, studded black/dark-grey anti-slip deck, overhead cool clinical tube light + subtle greenish tank reflection, well-maintained (no brown blotches), strictly vertical walls, edge-to-edge with no paper border, no people, no legible text/digits.
  - `people: {}` (nobody is stationed inside Wet Lab).

### 2. `dry_lab` (Deck 02, Maya Chen's station)
- **Exact runtime `object_ids` (ALL 6 must be visible, well-separated, and segmented into 3D hotspots):**
  1. `dry_lab_analysis_terminal` — bolted data-analysis computer terminal with ordinary multi-panel scientific monitors showing **uneven, messy real-world data plots/tables** (NO neat sine wave! NO holograms! NO legible text!)
  2. `dry_lab_experiment_index` — bound ring-binder catalog / clipped reference log station on the counter next to the terminal
  3. `dry_lab_shared_workstation` — broader bolted graphite/steel shared research bench/workstation with second ordinary monitor and secured gear
  4. `dry_lab_document_shelf` — railed steel wall shelf holding protocols, ring binders, and tabbed folders (retained by a sea-rail bar)
  5. `dry_lab_viewing_panel` — small glazed viewing panel inset in the corridor door (visible on one side wall, e.g. right wall)
  6. `lab_internal_door` — the **shared internal marine door with a small glazed window** connecting to the Wet Lab (visible on the opposite side wall, e.g. left wall, matching the Wet Lab's right-wall internal door!)
- **Review fixes from `prompts/assets/CHANGELOG.md` (MANDATORY):**
  - **NO neat sine wave display!** Use ordinary contemporary monitors with muted uneven data traces/charts, plus the canon workstations, binders, and railed document shelf from World §3.3.
  - Quiet, climate-controlled, muted cool-blue/slate-grey bulkheads and graphite worktops, diffuse cool overhead work light + soft monitor glow, well-maintained (no brown rust blotches).
  - **Hull orientation:** Any round brass-and-steel storm porthole may appear **ONLY on the far back hull wall (`y1`)** — **NEVER** on interior side walls!
  - Strictly vertical walls, standing eye height, edge-to-edge with no paper border, empty of people, no legible text/digits.
  - Leave a clear standing spot near the shared workstation/center floor for `people: {"maya_chen": [x, y, z]}` that does **not** overlap any object hotspot by at least 30 px!

## Pipeline Steps
1. **Draw clean `2048 × 960` PIL grey-box layout sketches** in `/tmp/build-27b/` placing all 9 Wet Lab objects and all 6 Dry Lab objects in clearly separated, non-overlapping regions with strictly vertical walls. (For `wet_lab_viewing_panel` inside `wet_lab_door_main`, make sure the door frame is large enough that the glazed pane has a clean distinct SAM 3 mask and the door below/around it is also distinct.)
2. **Generate master paintings (`2048 × 960`, OpenAI `gpt-image-2.6-sunburst`, `quality="high"`):**
   - Save exact prompts to `prompts/assets/rooms/wet_lab/v1.md` and `prompts/assets/rooms/dry_lab/v1.md` starting with the exact 34-word style block from `prompts/assets/rooms/medical_bay/v1.md`.
   - Call `POST https://api.openai.com/v1/images/edits` with Image 1 = grey-box guide and Image 2 = `prompts/assets/style/swatch/v1.webp`.
   - Visually inspect both outputs via `read_file`! Verify style match to Mess Hall v10 / Medical Bay v1, all objects clearly visible and separated, zero canon/spoiler violations (no body, no spotlighted weapon, no sine wave, no side-wall portholes, no people, no legible text). At most 1 logged retry per room if needed.
   - Save final `2048 × 960` WebPs to `prompts/assets/rooms/wet_lab/v1.webp` and `prompts/assets/rooms/dry_lab/v1.webp`.
3. **Create `room-entry.json` fragments & run `tools/build_room_3d.py`:**
   - Write `frontend/static/rooms/wet_lab/room-entry.json` and `frontend/static/rooms/dry_lab/room-entry.json`.
   - If a room includes a back-wall round porthole, measure its exact `[cx, cy]` pixel center and `radius_px` on the `2048 × 960` master image and include it in `"portholes"` (with `beam_dir` aimed down/inward into the room); otherwise set `"portholes": []`.
   - Run `tools/build_room_3d.py` with `--rooms-config` and `--output-dir` for each room (sleep 10 s and retry once if parallel MPS runs collide).
4. **Verify overlays visually (`read_file`):**
   - Render `course/evidence/27-rooms-and-portraits/27b-wet-lab-overlay.png` and `27b-dry-lab-overlay.png` showing every SAM 3 polygon, object ID, porthole circle (if any), light position, and Maya's projected pin.
   - Confirm ALL 9 Wet Lab IDs and ALL 6 Dry Lab IDs are present in `scene.json["hotspots"]` with accurate tight masks (`>= 4` polygon pts, `depth_z < -0.5`), Maya's pin is clear of all hotspot boxes by `>= 30 px`, and each room's bundle (`albedo.webp + depth.png + scene.json`) is `< 1.5 MB`.
5. **Write concise report (`< 350` words) in `course/evidence/27-rooms-and-portraits/27b-labs-report.md`:**
   - API calls & estimated cost, SHARP times, bundle KB sizes, `z_min/z_max`, hotspot verification summary, and suggested `frontend/scenes.json` percentage fallback boxes for both rooms (including exits `main_corridor`, `dry_lab`/`wet_lab`).

Placement: this machine (local).
