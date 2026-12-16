# Task 28C: 3D-Guide Repaints of Wet Lab (v2), Dry Lab (v2) & Editing Room (v2)

## Goal
Bring **`wet_lab`** (`v2`), **`dry_lab`** (`v2`), and **`editing_room`** (`v2`) up to the **exact visual quality, 3D spatial depth, shared *RV Meridian* hardware grammar, and dramatic lighting contrast of `mess_hall/v10.webp` and `medical_bay/v1.webp`**.

## Why These Three Rooms Are Being Repainted
In Entry 27, these rooms used flat front-wall 2D grey-box diagrams that lined furniture side-by-side along the back wall under even lighting. Mess Hall (`v10`) and Medical Bay (`v1`) look far stronger because they use:
- **True 3D-projected doorway perspective** (`40 mm` pinhole camera, `focal_px ≈ 1568`, standing eye height `1.60 m`, level camera so verticals are strictly vertical, receding side bulkheads, foreground furniture overlapping midground/background, **no heavy low ceiling slab** pressing down the top of the frame).
- **Shared *RV Meridian* ship hardware**: vertical welded steel bulkhead plates with paired small round rivet rows, a continuous clamped steel pipe/cable tray hugging the top ~8–10% of the wall, matte grey oval-studded anti-slip deck plating, bolted steel cabinets with **recessed rectangular flush pull handles**, chunky brass dog-bolt storm portholes (back hull wall `y1` ONLY), and consistent heavy steel marine doors with lever handles & glazed viewing panels.
- **Dramatic ink-and-wash lighting & hand**: fine irregular carbon-ink contours drawn first, thin loose broken watercolour washes exposing pale cold-pressed paper on lit faces, and **strong local hero light pools contrasting against cool shaded corners** (never flat uniform illumination, never glossy, never brown rust blotches).

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/wet_lab/v2.md` and `prompts/assets/rooms/wet_lab/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires 1 logged retry)
  - `prompts/assets/rooms/dry_lab/v2.md` and `prompts/assets/rooms/dry_lab/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires 1 logged retry)
  - `prompts/assets/rooms/editing_room/v2.md` and `prompts/assets/rooms/editing_room/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires 1 logged retry)
  - `course/evidence/28-polish/28c-labs-editing-art-report.md` and comparison sheet `course/evidence/28-polish/28c-art-compare.png`
  - Scratch scripts/guides under `/tmp/build-28c/`
- **NEVER edit** `frontend/static/rooms/`, `frontend/static/stage.js`, `frontend/scenes.json`, `tools/`, `tests/`, `prompts/assets/style/`, `prompts/assets/CHANGELOG.md`, or `docs/prompt-log/game-visuals.md`. (Do NOT run `build_room_3d.py` in this task — Stage 2 runs the upgraded builder once 28A/28B/28C all complete.)

## Context to Read First
- `prompts/assets/rooms/mess_hall/v10.webp` and `prompts/assets/rooms/medical_bay/v1.webp` (VIEW BOTH IMAGES — match this exact ink-and-wash hand, line weight, lighting contrast, and ship hardware!)
- `prompts/assets/rooms/mess_hall/v7.md` and `prompts/assets/rooms/medical_bay/v1.md` (exact 34-word style block + concise spatial prompt style)
- `prompts/assets/style/swatch/v1.webp` (Image 2 style technique reference)
- `docs/summaries/canon.md`, `docs/summaries/visuals-audio.md`, `docs/world_bible.md` §2.2, §3.2 (Wet Lab), §3.3 (Dry Lab), §3.7 (Editing Room), `data/locations.yaml` (exact object IDs!)
- Key `OPENAI_API_KEY` is in `.env` (never print secret values).

## Step 1: Render True 3D-Projected Pinhole Grey-Box Guides (`/tmp/build-28c/`)
Write a small Python pinhole-projection script (`2048×960`, `focal_px = 1568`, standing eye height `1.60 m`, `pitch = 0` so verticals are strictly vertical, NO low ceiling slab!) to produce **rich 3D angled/layered room guides** for all 3 rooms:

### A. `wet_lab` (`v2`, Deck 02 — all 9 runtime objects clearly separated!)
- **True 3D layered room composition** (slight doorway angle, strong receding left & right side bulkheads — NOT a flat back-wall lineup!):
  - **Near-left receding bulkhead (`x0`)**: heavy steel corridor door **`wet_lab_door_main`** with bolted hinges, lever handle, and inset glazed **`wet_lab_viewing_panel`** (showing dim corridor steel beyond).
  - **Left-center foreground island** (standing out on the floor closer to camera, like Mess Hall's table, creating HUGE 3D parallax!): **`wet_lab_sample_bench`** — bolted stainless steel bench with strapped sample containers, sample rack, and two small illuminated controlled experimental seawater tanks casting a subtle cool sea-green glow onto the stainless worktop!
  - **Back-left wall (`y1`)**, partially framed behind the sample bench (clear upper & right half visible for SAM 3): tall latched steel PPE cabinet **`wet_lab_storage_cabinet`** (flush rectangular handles matching Medical Bay's supply cabinet) + bolted local status monitor **`wet_lab_workstation`** beside it.
  - **Center back wall (`y1`)**: **`wet_lab_sampling_apparatus`** — automated seawater sampling & filtration station on a bolted steel frame with pump, braided hoses, rotary selector, weighing platform, and **broad hinged metal service cover** (closed normally; NO body, NO blood, NO gore!).
  - **Right-midground**, angled/flush along the back-right corner: **`wet_lab_calibration_station`** (steel bench/rack with ordinary calibration tools and the **squat 2 kg stainless-steel cylindrical reference mass** nestled ordinarily among tools — NEVER spotlighted or dramatized!) and **`wet_lab_treatment_unit`** (compact flow-through sodium-hydroxide dosing & mixing unit with strapped translucent reagent bottles/tubing).
  - **Near-right receding bulkhead (`x1`)**: matching heavy steel internal marine door **`lab_internal_door`** with small glazed window showing the Dry Lab dimly beyond.
  - **Back hull wall (`y1`) ONLY**, high above the sampling/calibration station: ONE chunky round brass-and-steel dog-bolt storm porthole (matching Mess Hall & Medical Bay) showing dark stormy sea; clamped overhead pipe run hugging top edge; **hero lighting**: focused cool pale-green/white work lamp over the sampling apparatus & glowing foreground seawater tanks against cooler, deeper slate-green corners (strong value contrast!).

### B. `dry_lab` (`v2`, Deck 02 — Maya Chen's station, all 6 runtime objects clearly separated!)
- **True 3D angled doorway composition** (e.g. `yaw ≈ +10°`, matching Medical Bay's spatial drama — NOT 3 flat desks straight across the back wall!):
  - **Near-left receding bulkhead (`x0`)**: matching heavy steel internal marine door **`lab_internal_door`** with small glazed window showing the Wet Lab dimly beyond (matching Wet Lab's right-wall door!).
  - **Left-midground along the back-left wall**: **`dry_lab_analysis_terminal`** — bolted graphite-and-steel console with two ordinary contemporary monitors casting a **distinct quiet cool-blue work glow** across the desk, showing uneven real-world scatter/tabular data (NO neat sine wave! NO holograms! NO legible text!).
  - **Center-back between terminals**: **`dry_lab_experiment_index`** — compact steel podium/cabinet with open bound catalog binder & clipped experiment sheets (blank/abstract marks, no legible text).
  - **Right foreground / midground**, jutting along the receding right bulkhead (closer to camera for real 3D parallax!): **`dry_lab_shared_workstation`** — bolted steel research desk with flush rectangular cabinet pulls, one ordinary monitor + headphones + secured notebook, lit by a **focused warm-neutral articulated desk lamp** contrasting against the cool blue-grey monitor glow and shadowed corners!
  - **Back-right wall** above the workstation: **`dry_lab_document_shelf`** — sea-railed steel wall shelf holding upright ring binders & folders.
  - **Far-right receding bulkhead (`x1`)**: matching corridor door with inset glazed **`dry_lab_viewing_panel`** showing the corridor handrail beyond.
  - **Back hull wall (`y1`) ONLY**, high center-left: ONE matching brass dog-bolt storm porthole; clamped top pipe + cable tray; matte grey oval-studded deck; open floor spot in center-midground for Maya's pin; well-maintained, no people, no legible text, no paper border.

### C. `editing_room` (`v2`, Deck 02 — Lucas Weber's station, all 4 runtime objects clearly separated!)
- **True 3D angled corner/doorway composition** (e.g. `yaw ≈ -12°`, intimate dark converted survey office with strong foreground-to-background depth!):
  - **Left foreground / midground**, flush along the receding left bulkhead and angling toward the corner (close to camera for strong 3D parallax!): **`editing_workstation`** — bolted steel-and-graphite editing desk with recessed flush pulls, black editing laptop open to a muted storm-sea timeline frame, strapped mouse/pad, lit by **ONE focused warm amber articulated desk task lamp** carving a dramatic glowing warm pocket in the **darkest slate-indigo room on the ship**!
  - **Left/back wall directly in the warm amber lamp pool**: **`editing_shot_list`** — cork/metal storyboard board with pinned thumbnail storm sketches (abstract ink marks, no legible text).
  - **Center-right back bulkhead** (stepping back into cool dusty-indigo shadow): **`camera_storage`** — bolted charging dock with documentary video camera secured by a broad strap, and **large hooked violet headphone ear cups** hanging on a locking steel hook beside it (tiny subtle amber/green charging indicator dot).
  - **Right foreground**, flush against the receding right bulkhead (close to camera for strong parallax!): **`media_drive_case`** — bolted steel equipment locker/shelf topped with a rugged latched Pelican-style hard drive case and stacked organized portable drives.
  - **NO sea porthole** (stays enclosed and darkest room on Deck 02!); clamped steel conduit/pipe hugging top edge; dark oval-studded anti-slip deck; open floor gap between workstation and drive case for Lucas's pin; strong warm amber pool vs deep cool slate-indigo corners (not flat uniform grey!); no people, no legible text, no paper border.

## Step 2: Generate & Visually Verify All 3 Masters (`gpt-image-2.6-sunburst`, `2048×960`, `quality="high"`)
- Save prompts to `prompts/assets/rooms/{wet_lab,dry_lab,editing_room}/v2.md` (start with exact 34-word style block from `mess_hall/v7.md` + `medical_bay/v1.md`).
- Call `POST https://api.openai.com/v1/images/edits` with Image 1 = 3D-projected grey-box guide and Image 2 = `prompts/assets/style/swatch/v1.webp`. (Pre-approved: use a scratch Python `httpx` or `curl` runner under `/tmp/build-28c/` directly against `/v1/images/edits` with `model="gpt-image-2.6-sunburst"`, `size="2048x960"`, `quality="high"`, reading `OPENAI_API_KEY` from `.env` without printing secret values — do not pause to ask about the imagegen CLI wrapper.)
- Visually inspect ALL 3 outputs via `read_file` AND build `course/evidence/28-polish/28c-art-compare.png` (showing `mess_hall/v10`, `medical_bay/v1`, new `wet_lab/v2`, `dry_lab/v2`, `editing_room/v2`) and inspect it with `read_file`!
- Quality gate (at most 1 logged retry per room if failed):
  - Matches `mess_hall/v10` & `medical_bay/v1` ink-and-wash craft, exposed pale paper, shared *RV Meridian* hardware, true 3D depth recession, and dramatic lighting contrast!
  - Every required object (9 in `wet_lab`, 6 in `dry_lab`, 4 in `editing_room`) is clearly visible and well-separated; zero canon/spoiler violations (no body/gore, un-spotlighted 2 kg mass, no sine wave, back-wall-only portholes, no people, no legible text).
- Save chosen `2048×960` WebP masters (`quality=95, method=6`) to `prompts/assets/rooms/{wet_lab,dry_lab,editing_room}/v2.webp`.

## Step 3: Measure Exact Pixel Coordinates & Write Report
In `course/evidence/28-polish/28c-labs-editing-art-report.md` (`< 350` words), report:
- OpenAI API calls & estimated cost, retry count, honest side-by-side comparison vs `mess_hall/v10` & `medical_bay/v1`.
- **Exact pixel coordinates on `2048×960`** (for Stage 2 `rooms.json` calibration):
  - Every painted light fixture center `[u, v]` in all 3 rooms.
  - Back-wall porthole `[cx, cy]` and `radius_px` for `wet_lab` and `dry_lab`.
  - Exact screen / tank / LED quads & points for subtle animations (`wet_lab` seawater tank quads + sampling pump LED `px` + `wet_lab_workstation` screen quad; `dry_lab` 3 monitor screen quads; `editing_room` laptop screen quad + camera charging-dock LED `px`).

Placement: this machine (local).
