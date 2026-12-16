# Task 29C: P0 Elena's Cabin (`cabin_elena`) 3D Room + P1 Dr. Elena Fischer Portrait

## Goal
Complete two key missing MVP visual assets from `docs/summaries/visuals-audio.md` and `data/locations.yaml`:
1. **`cabin_elena`** (`mvp: true`, holds `EV-17` `elena_preserved_notes`): paint a `2048×960` ink-and-wash master following `prompts/assets/style/ship-kit.md` over a true 40 mm 3D pinhole guide, and bake its complete SHARP 3D mesh room bundle (`< 1.3 MB`) with exact `"px"` fixture lighting and back-wall brass storm porthole.
2. **Dr. Elena Fischer portrait (`elena_fischer.webp`)**: generate a finished `480×525` RGBA WebP ink-and-wash dialogue/archival portrait matching the 6 suspects for the Journal (`EV-00`) and opening briefing.

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/cabin_elena/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if 1 logged retry needed)
  - `frontend/static/rooms/cabin_elena/{room-entry.json,albedo.webp,depth.png,fallback.webp,scene.json}`
  - `prompts/assets/characters/elena_fischer/v1.{md,webp}` (plus `v2.{md,webp}` ONLY if 1 logged retry needed)
  - `frontend/static/art/characters/elena_fischer.webp` (`480×525` RGBA WebP with true alpha)
  - `course/evidence/29-ui-and-map/29c-elena-cabin-portrait-report.md` and verification PNGs `course/evidence/29-ui-and-map/29c-cabin-elena-overlay.png` & `29c-elena-portrait-check.png`
  - Scratch files under `/tmp/build-29c/`
- **NEVER edit** `frontend/static/rooms/rooms.json`, `frontend/scenes.json`, `frontend/static/stage.js`, `tools/`, `tests/`, `prompts/assets/CHANGELOG.md`, or `docs/prompt-log/game-visuals.md`. (The coordinator merges `cabin_elena/room-entry.json` into `rooms.json` & `scenes.json` right after parallel workers finish.)

## Context to Read First
- `docs/summaries/canon.md` (Room A bunk layout: Olivia above Maya, Lucas above Elena; Elena Fischer's role as lead scientist)
- `data/locations.yaml` (`cabin_elena` lines 215–225: `objects: [cabin_desk_elena, cabin_storage_elena]`, `connects_to: [crew_quarters]`)
- `prompts/assets/style/ship-kit.md` (MANDATORY *RV Meridian* hardware & 40 mm pinhole 3D perspective discipline!)
- `prompts/assets/rooms/mess_hall/v10.webp`, `prompts/assets/rooms/medical_bay/v1.webp`, `prompts/assets/rooms/cabin_player/v1.webp` (visual benchmark — match this exact ink-and-wash hand and ship hardware!)
- `prompts/assets/style/swatch/v1.webp` (Image 2 style technique reference for the room)
- `prompts/assets/characters/maya_chen/v2.md` and `frontend/static/art/characters/{thomas_blake,sarah_morgan,maya_chen}.webp` (scale, framing, and ink-and-wash portrait benchmark)
- `tools/build_room_3d.py` (supports `--rooms-config` and `--output-dir`, `"px"` auto-unprojected lights, and `portholes`!)
- Local SHARP CLI is at `/tmp/sharp-exp/.venv/bin/sharp`. Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env` (never print secret values).

## Deliverable 1: `cabin_elena` (Deck 02 — Elena's Space / Room A)
- **Exact runtime targets to segment into 3D hotspots (`room-entry.json` `objects`):**
  1. `cabin_desk_elena` — Elena's bolted compact steel-and-wood research desk with flush rectangular drawer pulls, a bound dark field notebook, neat stacked paper folders, and clipped pen under a warm articulated/bulkhead desk lamp (methodical, tidy scientist's workspace — no readable text!).
  2. `cabin_storage_elena` — Elena's bolted personal steel storage locker/cabinet with recessed flush pull handles and stowed marine waterproof case/bag secured inside/on top (matching Medical Bay's flush-handle steel cabinet craft!).
  3. `crew_quarters` — closed heavy marine cabin door with bolted hinges and lever handle on the receding side bulkhead leading back to the Crew Quarters corridor (making the exit clickable in 3D just like `cabin_player`!).
- **Composition & `ship-kit.md` rules (MANDATORY):**
  - Render a true **40 mm pinhole 3D doorway guide** (`/tmp/build-29c/cabin_elena_guide.png`, `2048×960`, `focal_px = 1568`, standing eye height `1.60 m`, slight yaw `~+10°`, level camera so verticals are strictly vertical, NO low ceiling slab crushing the top!).
  - Foreground-to-background depth: bolted bunk bed (neatly made, empty, muted navy/grey blanket) flush along the left bulkhead, `cabin_desk_elena` protruding into foreground/midground-center-left or right, tall `cabin_storage_elena` cabinet flush on the back wall, closed marine door `crew_quarters` on the receding right bulkhead, top clamped steel pipe hugging upper 8–10%, matte grey oval-studded anti-slip deck!
  - **Back exterior hull wall (`y1`) ONLY**: ONE chunky brass-and-steel dog-bolt storm porthole showing dark North Atlantic storm sea (never on side walls!). Measure its **inner glazing** `[cx, cy]` and `radius_px` precisely (so the cutout stays strictly inside the inner brass bezel and NEVER clips the brass ring!).
  - **Dramatic warm-vs-cool lighting:** ONE warm focused desk lamp illuminating Elena's notebook and desk against cool slate-blue/cream quiet cabin corners (quieter, slightly cooler/more contemplative than Mess Hall, distinct from `cabin_player`'s centered layout!).
  - Empty of people, no blood/gore/spoilers, no legible text/digits, no paper border.
- **Generate & Bake:**
  - Direct `POST https://api.openai.com/v1/images/edits` (pre-approved scratch Python `httpx` or `curl` runner under `/tmp/build-29c/`, `model="gpt-image-2.6-sunburst"`, `size="2048x960"`, `quality="high"`, Image 1 = 3D guide, Image 2 = `prompts/assets/style/swatch/v1.webp`). Visually inspect via `read_file` (at most 1 logged retry `v2`).
  - Save master to `prompts/assets/rooms/cabin_elena/v1.webp` (or promoted retry) and prompt to `v1.md`.
  - Write `frontend/static/rooms/cabin_elena/room-entry.json` using `"px"` exact fixture coordinates for the warm desk lamp, exact inner-glazing `"px"` + `"radius_px"` for the back-wall porthole, and clean SAM 3 `phrases`/`hint_box` for `cabin_desk_elena`, `cabin_storage_elena`, and `crew_quarters`.
  - Run:
    ```bash
    uv run python -m tools.build_room_3d cabin_elena prompts/assets/rooms/cabin_elena/v1.webp \
      --rooms-config frontend/static/rooms/cabin_elena/room-entry.json \
      --output-dir frontend/static/rooms/cabin_elena
    ```
  - Render `course/evidence/29-ui-and-map/29c-cabin-elena-overlay.png` showing all 3 SAM 3 polygons, lifted light bulb marker, and **zoomed inner-glazing porthole circle** — inspect visually with `read_file` to verify tight masks, clean inner-bezel porthole fit, and bundle `< 1.3 MB`!

## Deliverable 2: Dr. Elena Fischer Portrait (`480 × 525` RGBA WebP)
- Write `prompts/assets/characters/elena_fischer/v1.md` starting with the **exact 34-word ink-and-wash style block** from `prompts/assets/characters/maya_chen/v2.md`:
  - **Identity:** Dr. Elena Fischer, lead marine scientist aboard RV Meridian, early 40s (about 42): poised, thoughtful, sharp-eyed European woman, dark blonde/light brown hair gathered loosely back with a few stray strands, faint laugh lines and quiet determination, wearing a dark sea-navy wool crewneck sweater under a light olive-grey weatherproof field vest (distinct silhouette & palette from all 6 living suspects: Sarah's slate zip jacket, Maya's rust/stone overshirt, Olivia's plum cardigan!).
  - **Pose & Light:** Calm three-quarter portrait facing slightly screen-left, head lifted with steady, direct, slightly serious gaze, shoulders relaxed, hands resting calmly out of frame or loosely folded low. Soft cool North Atlantic daylight from above-left with restrained muted watercolour washes (clean archival clarity suitable for an investigation dossier / opening memory).
  - **Framing & Alpha:** Square canvas, single waist-up figure, hair just below top edge, head ~26% width, clean horizontal waist crop at bottom edge, empty transparent background with true alpha up to hair and fabric, clean ink edges. Exclude: lanyard, lab coat, glasses, props, lettering, logos, cast shadow, halo.
- Generate via direct `POST https://api.openai.com/v1/images/generations` (or `edits` with `swatch/v1.webp` if needed — note `images/generations` with `model="gpt-image-2.6-sunburst"`, `size="1024x1024"`, `quality="high"`, `background="transparent"`, `output_format="png"` works cleanly without needing a concept-sheet crop!). Visually inspect via `read_file` (at most 1 logged retry `v2`).
- Save full-res RGBA WebP to `prompts/assets/characters/elena_fischer/v1.webp` and scale/crop cleanly to **`480 × 525` RGBA WebP** (`quality=90, method=6`) matching Thomas/Sarah/Maya's head scale & bottom-edge waist crop at `frontend/static/art/characters/elena_fischer.webp`.
- Render `course/evidence/29-ui-and-map/29c-elena-portrait-check.png` placing `elena_fischer.webp` side-by-side next to `sarah_morgan.webp` and `maya_chen.webp` on both `#151c22` dark background and checkerboard, and inspect visually via `read_file`!

## Step 3: Write Report (`< 300` words)
Save `course/evidence/29-ui-and-map/29c-elena-cabin-portrait-report.md` with API calls & estimated cost, `cabin_elena` bundle KB, `z_min/z_max`, verified porthole & light pixels, suggested `frontend/scenes.json` fallback boxes, and Elena portrait metrics.

Placement: this machine (local).
