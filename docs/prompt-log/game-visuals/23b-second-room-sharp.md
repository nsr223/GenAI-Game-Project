# Experiment 23B: Back-Wall Porthole Mess Hall v10 + Second Room (Medical Bay) SHARP Validation

## Goal and why
Before writing the production SHARP 3DGS stage prompt for Codex, validate two critical things:
1. **Fix Mess Hall's ship-map alignment:** in `v7-2.webp`, the sea porthole was on the left interior bulkhead (`x0`), pointing into an adjacent Deck 02 room. Move it onto the far hull wall (`y1`) to the left of the cork noticeboard so it aligns with `docs/world_bible.md` §2.2.
2. **Validate SHARP generalization on a second room (`medical_bay`):** confirm that painting a second, differently angled, clinical room from its prompt-19 bulkhead guide and running local `apple/ml-sharp` produces the same grounded 3D quality and multiplicative `dyno` lighting.

## Strict scope (parallel worker — do NOT touch other files)
- **You may create/edit ONLY:**
  - `prompts/assets/rooms/mess_hall/v10.md` and `prompts/assets/rooms/mess_hall/v10.webp`
  - `prompts/assets/rooms/medical_bay/v1.md` and `prompts/assets/rooms/medical_bay/v1.webp`
  - `frontend/static/rooms/experiments/sharp-rooms/` (`.spz` files, generation script if needed, and multi-room live viewer `index.html`)
  - `course/evidence/23-sharp-preflight/rooms-report.md` (and verification screenshots `course/evidence/23-sharp-preflight/room-*.png`)
  - Temporary files outside the repo (e.g. `/tmp/sharp-rooms/`).
- **Do NOT edit** `prompts/assets/CHANGELOG.md`, `docs/prompt-log/game-visuals.md`, `frontend/static/rooms/experiments/sharp/`, `frontend/static/stage.js`, `frontend/static/rooms/layouts.json`, `pyproject.toml`, `tools/`, or `tests/`.

## Context to read first
- `docs/summaries/canon.md` (no spoilers, canon rules)
- `docs/world_bible.md` §3.5 (Medical Bay, lines 235–254)
- `frontend/static/rooms/layouts.json` (`medical_bay` and `mess_hall`)
- `prompts/assets/rooms/mess_hall/v7.md` (style block and Mess Hall prompt)
- `frontend/static/rooms/experiments/sharp/index.html` (working SparkJS 2.4.0 + multiplicative `dyno` normal-mapped 3D lighting)
- Local SHARP CLI is ALREADY installed at `/tmp/sharp-exp/.venv/bin/sharp`! Keys `OPENAI_API_KEY` are in `.env` (never print secret values).

## Steps
1. **Mess Hall v10 (map-aligned back-wall porthole):**
   - Write `prompts/assets/rooms/mess_hall/v10.md` and run an OpenAI image edit (`gpt-image-2.6-sunburst`, `2048 × 960`, `quality: "high"`) on `prompts/assets/rooms/mess_hall/v7-2.webp`:
     - Remove the round porthole on the left side wall (`x0`) and continue the cream-painted riveted steel bulkhead smoothly.
     - Add a matching round brass-and-steel storm porthole showing dark stormy night sea on the **back hull wall (`y1`) to the left of the cork noticeboard** (between the vertical pipe on the left and the cork noticeboard, balanced visually against the warm amber bulkhead sconce on the right of the noticeboard).
     - Preserve the exact style, warm amber lighting, noticeboard, sconce, mug rail, bolted dining table, galley counter with strapped pots, and coffee station.
   - Inspect the output image visually! If the furniture shifted noticeably, loose items appeared, or the porthole is in the wrong spot, retry once with a tighter prompt (at most 2 tries). Save the chosen image to `prompts/assets/rooms/mess_hall/v10.webp`.
2. **Medical Bay v1 master painting:**
   - Inspect `frontend/static/rooms/medical_bay/guide.png` (from prompt 19: furniture flush against walls, angled doorway view `yaw: 11.5°`, level camera so verticals are strictly vertical) and `prompts/assets/style/swatch/v1.webp`.
   - Write `prompts/assets/rooms/medical_bay/v1.md` using the exact same ink-and-wash style block as `mess_hall/v7.md` and matching `docs/world_bible.md` §3.5 + the approved identity note (*"A tall examination lamp bends over a narrow berth and lights only the pillow; pen parallel to the desk edge. Exacting and tender"*):
     - Right wall (`x1`): bolted examination berth/station with padded mattress, one long side flush against the right bulkhead, tall articulated examination lamp bending over the pillow.
     - Back wall (`y1`, exterior hull wall): secured medical supply cabinet (left-back) and clinical diagnostic/records terminal (right-back). If space on the back hull wall allows above/beside them, a small storm-sea porthole on the **back wall (`y1`) only** — **never** on the side walls (`x0`, `x1`), which are interior bulkheads!
     - Left wall (`x0`): compact report desk bolted against the left wall, with a single pen aligned parallel to the desk edge (secured/tidy, no clutter, no people).
     - Palette & mood: cooler, quieter, clinical blue-grey/off-white steel bulkheads and pale deck, one focused warm-white pool from the examination lamp over the berth, cool shadow in corners.
     - **Canon exclusions:** NO red cross or protected medical emblems, NO people, NO legible text/labels/digits, NO loose bottles or unclipped gear, NO paper border (paint edge to edge).
   - Generate via OpenAI image edit (`gpt-image-2.6-sunburst`, `2048 × 960`, `quality: "high"`) with Image 1 = `frontend/static/rooms/medical_bay/guide.png` and Image 2 = `prompts/assets/style/swatch/v1.webp`.
   - Inspect visually! Check verticals, canon rules (no red cross, no side-wall portholes, no people/text), and consistency with Mess Hall's ink-and-wash hand. Retry once if needed (at most 2 tries). Save to `prompts/assets/rooms/medical_bay/v1.webp`.
3. **Run local Apple SHARP (`/tmp/sharp-exp/.venv/bin/sharp`) on BOTH new paintings:**
   - Generate `.ply` in `/tmp/sharp-rooms/` and convert both to SPZ v3:
     - `frontend/static/rooms/experiments/sharp-rooms/mess_hall_v10.spz`
     - `frontend/static/rooms/experiments/sharp-rooms/medical_bay.spz`
   - Record inference times, Gaussian counts, and SPZ sizes.
4. **Build a live Multi-Room SHARP Viewer at `frontend/static/rooms/experiments/sharp-rooms/index.html`:**
   - Reuse the Three.js + SparkJS 2.4.0 + **`dyno` multiplicative normal-mapped 3D lighting** engine from `frontend/static/rooms/experiments/sharp/index.html`.
   - Room switcher tabs: **Mess Hall v10 (Back-Wall Porthole)** · **Medical Bay v1** · **Mess Hall v7-2 (Old Side Porthole)** (`../sharp/mess_hall.spz`).
   - Per-room 3D light positions calibrated to each painting (Mess Hall v10: sconce on right-back + storm porthole on left-back; Medical Bay: clinical examination lamp over the right berth + subtle cool/storm ambient + 3D cursor flashlight!).
   - Controls: `1× / 3× / 6× / 10×` parallax presets, `Auto-sweep`, `Free orbit`, lighting modes (`Off`, `Room & Storm`, `Power Dip`, `3D Flashlight`, `⚡ Lightning`, `Light strength` slider), and live HUD.
5. **Verify in headless Chrome WebGL (ephemeral localhost port, NOT 7860; stop server when done):**
   - Capture screenshots of both **Mess Hall v10** and **Medical Bay v1** at centre and `6×` left/right (plus `Power Dip` lighting), confirm **0 console errors**, upright framing, and grounded 3D furniture with zero sliding.
6. **Report (< 350 words) in `course/evidence/23-sharp-preflight/rooms-report.md`:**
   - Exact OpenAI API calls & estimated cost, SHARP times & SPZ sizes, FPS, and honest visual assessment of both rooms (porthole placement, Medical Bay depth/occlusion/lighting quality, any SHARP artifacts on the angled room).

Placement: this machine (local), the user named it.
