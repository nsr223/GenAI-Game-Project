# Task 28B: Shared Ship Hardware Kit + 3D-Guide Repaints of Bridge (v4) & Engineering Workshop (v2)

## Goal
Bring **`bridge`** (`v4`) and **`engineering_workshop`** (`v2`) up to the **exact visual & 3D spatial quality of `mess_hall/v10.webp` and `medical_bay/v1.webp`**, AND document the shared *RV Meridian* architectural kit in `prompts/assets/style/ship-kit.md` so every room feels unmistakably aboard the same real research vessel.

## Why Entry 27's Bridge & Workshop Looked Flatter Than Mess Hall / Medical Bay
All rooms used the same image generator (`gpt-image-2.6-sunburst`, `2048×960`, `quality="high"`, `swatch/v1.webp` as Image 2), BUT:
- **Mess Hall & Medical Bay** were painted over **true 3D-projected doorway guides** (`40 mm` pinhole lens, `focal_px ≈ 1568`, standing eye height `1.6 m`, strong side-wall recession, NO low ceiling slab crushing the frame, foreground furniture overlapping midground/background, and **ONE dramatic hero light pool** against cool shaded corners with exposed pale paper).
- **Entry 27 rooms** were painted over flat front-wall 2D grey-box diagrams lining everything up side-by-side against the back wall with even lighting and mismatched ship hardware.

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/style/ship-kit.md`
  - `prompts/assets/rooms/bridge/v4.md` and `prompts/assets/rooms/bridge/v4.webp` (plus `v5.{md,webp}` ONLY if visual review requires 1 logged retry)
  - `prompts/assets/rooms/engineering_workshop/v2.md` and `prompts/assets/rooms/engineering_workshop/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires 1 logged retry)
  - `course/evidence/28-polish/28b-bridge-workshop-art-report.md` and comparison sheet `course/evidence/28-polish/28b-art-compare.png`
  - Scratch scripts/guides under `/tmp/build-28b/`
- **NEVER edit** `frontend/static/rooms/`, `frontend/static/stage.js`, `frontend/scenes.json`, `tools/`, `tests/`, `prompts/assets/CHANGELOG.md`, or `docs/prompt-log/game-visuals.md`. (Do NOT run `build_room_3d.py` in this task — Stage 2 runs the upgraded builder once 28A/28B/28C all complete.)

## Context to Read First
- `prompts/assets/rooms/mess_hall/v10.webp` and `prompts/assets/rooms/medical_bay/v1.webp` (VIEW BOTH IMAGES — these are the exact visual quality, framing, line/wash hand, and shared ship-hardware benchmark!)
- `prompts/assets/rooms/mess_hall/v7.md` and `prompts/assets/rooms/medical_bay/v1.md` (exact 34-word style block + concise spatial prompt style)
- `prompts/assets/style/swatch/v1.webp` (Image 2 style technique reference)
- `docs/summaries/canon.md`, `docs/world_bible.md` §3.1 (Bridge) and §3.8 (Engineering Workshop), `data/locations.yaml` (`bridge` & `engineering_workshop` exact object IDs)
- Key `OPENAI_API_KEY` is in `.env` (never print secret values).

## Step 1: Write `prompts/assets/style/ship-kit.md` (Concise Shared *RV Meridian* Grammar)
Capture the exact recurring vessel hardware visible in `mess_hall/v10.webp` and `medical_bay/v1.webp` so all rooms belong to one ship:
- **Camera & framing:** Standing eye height (`~1.6 m`), `40 mm` natural lens (`focal_px ≈ 1568` at `2048×960`), **level camera** (zero pitch/roll so every vertical bulkhead edge is strictly vertical), **angled/layered 3D composition** with receding left/right side bulkheads and foreground-to-background overlap; **no heavy low ceiling slab** pressing down the top of the frame.
- **Bulkheads:** Painted steel plates with crisp vertical welded seams, paired small round rivet rows along seams, translucent broken watercolour washes leaving pale paper-white highlights on lit faces.
- **Overhead run:** Single clamped steel pipe and/or strapped cable tray hugging the top ~8–10% of the wall (consistent with Mess Hall & Medical Bay).
- **Deck:** Continuous matte grey oval-studded anti-slip steel deck plating, scuffed/lighter in the light pool and cooler/darker in corners.
- **Furniture & doors:** Bolted steel pedestals/flanges/skirt plates, matte painted steel cabinet panels with **recessed rectangular flush pull handles** and corner bolts; raised retention rails/straps on worktops; utilitarian marine steel doors with bolted hinges, lever handle, and compact glazed viewing panel where canon specifies.
- **Lighting & hand:** Fine irregular carbon-ink contours drawn first, thin loose watercolour inside lines (never glossy, never airbrushed, never brown rust blotches); **strong value contrast** — one clear warm/hero light pool against cool blue-grey shaded corners.

## Step 2: Render True 3D-Projected Pinhole Grey-Box Guides (`/tmp/build-28b/`)
Write a small clean Python pinhole-projection script (`2048×960`, `focal_px = 1568`, eye height `1.60 m`, `yaw` angle `8°–15°`, `pitch = 0` so verticals are strictly vertical!) to render proper **3D perspective wireframe/shaded grey-box room guides** (like Prompt 19's `medical_bay/guide.png`) with strong foreground/midground/background depth separation:

### A. `bridge` (`v4`, Deck 03 — Sarah Morgan)
- **True 3D angled corner/doorway composition** (e.g. `yaw ≈ -12°`, looking diagonally across a **compact two-station bridge**, close side walls — NEVER a flat row of boxes and NEVER 9 consoles!):
  - **Left foreground / midground**, jutting along the receding left/forward bulkhead: **`bridge_navigation_console`** (compact bolted steel helm & radar/route console with two angled screens — circular radar display + route chart — throttles, handrail; clearly closer to camera than the back wall for rich 3D parallax!).
  - **Upper forward bulkhead** (angled smoothly into perspective, high enough that no heavy ceiling slab crushes the frame, single thin conduit/pipe run above): **4 sharply raked panoramic storm windows** with dark-steel mullions showing dark pitching North Atlantic gale waves & slanting rain.
  - **Center-back below the windows**, clearly separated from the nav console: **`bridge_weather_display`** (bolted weather/isobar storm monitor on a steel console/pedestal).
  - **Right-midground**, flush against the receding right bulkhead: **`bridge_log_station`** (compact bolted steel operational log desk with squared ivory log sheet clipped flat + parallel pen, matching Medical Bay's flush-handle cabinet craft).
  - **Right foreground**, flush against the receding right bulkhead closer to camera: **`bridge_comms_console`** (radio & satellite communications console with clipped handset, dials, small indicator LEDs).
  - **Upper right bulkhead** above the log/comms area: **`bridge_noticeboard`** (framed cork noticeboard with 2–3 blank pinned papers) illuminated by **ONE warm hooded/caged brass chart sconce** (matching Mess Hall's caged sconce craft!) casting a warm amber pool across the right wall, log sheet, and comms console, contrasting dramatically against the cool grey-cyan North Atlantic storm glow pouring through the raked forward windows!
  - Leave clear floor space in front of the center-left bulkhead for Sarah Morgan's pin (no chairs, no people, no circular hull portholes, no legible text/digits, no paper border).

### B. `engineering_workshop` (`v2`, Deck 01 — Daniel Reyes)
- **True 3D angled doorway composition** (e.g. `yaw ≈ +11°`, mirroring Medical Bay's dramatic foreground-right depth!):
  - **Right foreground**, long side flush against the receding right bulkhead (jutting close to camera for huge 3D parallax, just like Medical Bay's berth!): **`engineering_workbench`** — heavy bolted steel workbench with recessed flush-handle lower cabinet doors, vice/clamped tools, and a **contemporary marine electric motor + centrifugal pump assembly** under maintenance (NO Victorian spoked flywheel!). Above it on the right bulkhead, **ONE articulated warm metal workshop lamp** (matching Medical Bay's articulated lamp family, warmer industrial bulb!) casting a focused warm golden pool over the pump and workbench surface!
  - **Left foreground / midground**, flush against the receding left bulkhead: **`engineering_parts_cabinet`** — tall bolted steel stepped spare-parts drawer cabinet with flush rectangular pulls (matching ship-kit hardware) partially overlapping the back-left corner for real 3D occlusion!
  - **Back wall (`y1`), left-center**: **`engineering_maintenance_terminal`** — bolted contemporary steel maintenance & fault-log terminal console (matching Medical Bay's terminal silhouette/craft, dark muted screen, no legible text).
  - **Back wall (`y1`), upper center-left** above/beside the terminal: **`engineering_safety_board`** — framed steel/cork safety & maintenance board with pinned blank sheets.
  - **Upper wall**: continuous clamped steel pipe + strapped cable tray along the top edge (matching Mess Hall & Medical Bay; no low ceiling slab crushing the frame), plus a subtle cool recessed overhead work light casting cool steel-blue ambient over the left half while the right workbench glows warm amber-gold.
  - **Deck 01 windowless**: NO portholes or exterior windows; matte grey oval-studded anti-slip deck; clear open floor between cabinet and workbench for Daniel's pin; well-maintained (wear limited to workbench top & handled edges — no brown rust blotches); no people, no legible text/digits, no paper border.

## Step 3: Generate & Visually Verify Both Masters (`gpt-image-2.6-sunburst`, `2048×960`, `quality="high"`)
- Save prompts to `prompts/assets/rooms/bridge/v4.md` and `prompts/assets/rooms/engineering_workshop/v2.md` (start with exact 34-word style block from `mess_hall/v7.md` + `medical_bay/v1.md`).
- Call `POST https://api.openai.com/v1/images/edits` with Image 1 = 3D-projected grey-box guide and Image 2 = `prompts/assets/style/swatch/v1.webp`. (Pre-approved: use a scratch Python `httpx` or `curl` runner under `/tmp/build-28b/` directly against `/v1/images/edits` with `model="gpt-image-2.6-sunburst"`, `size="2048x960"`, `quality="high"`, reading `OPENAI_API_KEY` from `.env` without printing secret values — do not pause to ask about the imagegen CLI wrapper.)
- Visually inspect BOTH outputs via `read_file` AND build `course/evidence/28-polish/28b-art-compare.png` (2×2 grid: `mess_hall/v10`, `medical_bay/v1`, new `bridge/v4`, new `engineering_workshop/v2`) and inspect it with `read_file`!
- Quality gate (at most 1 logged retry per room if failed):
  - Does it genuinely match Mess Hall v10 & Medical Bay v1 in ink line weight, translucent broken watercolor wash, exposed pale paper, strong warm-vs-cool light contrast, and 3D foreground/midground/background depth?
  - Are all required objects clearly separated for SAM 3, strictly vertical, canon-accurate (compact 2-station bridge; contemporary pump/motor with NO spoked flywheel; NO people; NO legible text)?
- Save chosen `2048×960` masters as WebP (`quality=95, method=6`) to `prompts/assets/rooms/bridge/v4.webp` and `prompts/assets/rooms/engineering_workshop/v2.webp`.

## Step 4: Measure Exact Pixel Coordinates & Write Report
In `course/evidence/28-polish/28b-bridge-workshop-art-report.md` (`< 350` words), report:
- OpenAI API calls & estimated cost, retry count, honest side-by-side comparison vs `mess_hall/v10` & `medical_bay/v1`.
- **Exact pixel coordinates on `2048×960`** (for Stage 2 `rooms.json` calibration):
  - Every painted light fixture center `[u, v]` (Bridge chart sconce + any secondary instrument glow; Workshop articulated bench lamp bulb + overhead fixture).
  - Bridge's 4 raked storm window quads `quad_px: [[x0,y0],[x1,y1],[x2,y2],[x3,y3]]` (TL, TR, BR, BL for each glass pane inside its mullions!).
  - Exact screen/LED quads/points for subtle animations (`bridge_navigation_console` radar circle/quad, `bridge_weather_display` screen quad, `bridge_comms_console` 1–2 tiny LED `px` points, `engineering_maintenance_terminal` screen quad).

Placement: this machine (local).
