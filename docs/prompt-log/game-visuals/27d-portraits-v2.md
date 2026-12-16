# Task 27D: Four Pending v2 Suspect Dialogue Portraits (Maya, Daniel, Olivia, Lucas)

## Goal
Generate the 4 finished `v2` suspect dialogue portraits from the already-reviewed prompts in `prompts/assets/characters/<id>/v2.md`, replacing the rough concept-sheet crops currently in `frontend/static/art/characters/`:
1. **`maya_chen`**
2. **`daniel_reyes`**
3. **`olivia_hart`**
4. **`lucas_weber`**

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/characters/maya_chen/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires a logged retry)
  - `prompts/assets/characters/daniel_reyes/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires a logged retry)
  - `prompts/assets/characters/olivia_hart/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires a logged retry)
  - `prompts/assets/characters/lucas_weber/v2.webp` (plus `v3.{md,webp}` ONLY if visual review requires a logged retry)
  - `frontend/static/art/characters/{maya_chen,daniel_reyes,olivia_hart,lucas_weber}.webp`
  - `course/evidence/27-rooms-and-portraits/27d-portraits-report.md` and `course/evidence/27-rooms-and-portraits/27d-portraits-sheet.png`
  - Scratch files under `/tmp/build-27d/`
- **NEVER edit** `prompts/assets/CHANGELOG.md`, `docs/prompt-log/game-visuals.md`, `frontend/static/art/characters/{thomas_blake,sarah_morgan}.webp`, or any room files.

## Context to Read First
- `prompts/assets/CHANGELOG.md` lines 51–77 (exact acceptance criteria, scale measurements against Thomas & Sarah, and why each `v2.md` prompt exists!)
- All four ready prompts:
  - `prompts/assets/characters/maya_chen/v2.md`
  - `prompts/assets/characters/daniel_reyes/v2.md`
  - `prompts/assets/characters/olivia_hart/v2.md`
  - `prompts/assets/characters/lucas_weber/v2.md`
- Source identity sheet: `prompts/assets/concepts/people/v2.webp` (2 rows × 3 columns: Top = Thomas, Sarah, **Maya**; Bottom = **Daniel**, **Olivia**, **Lucas**)
- Accepted production references for scale/framing comparison ONLY (do NOT pass Thomas or Sarah as image-edit references to OpenAI!):
  - `frontend/static/art/characters/thomas_blake.webp` (`480 × 525`, true alpha)
  - `frontend/static/art/characters/sarah_morgan.webp` (`480 × 525`, true alpha)
- Key `OPENAI_API_KEY` is in `.env` (never print secret values).

## Steps
1. **Crop the 4 individual identity references from `prompts/assets/concepts/people/v2.webp`:**
   - Save clean individual cell crops into `/tmp/build-27d/{maya_chen,daniel_reyes,olivia_hart,lucas_weber}_crop.png` (confirm each crop contains ONLY that single character with zero bleed from neighboring cells).
2. **Generate each portrait via OpenAI Image Edits (`gpt-image-2.6-sunburst`):**
   - For each of the 4 characters, call `POST https://api.openai.com/v1/images/edits` with:
     - `model="gpt-image-2.6-sunburst"`
     - `size="1024x1024"`
     - `quality="high"`
     - `background="transparent"`
     - `output_format="png"`
     - Image 1 = ONLY that character's crop from `people/v2.webp` (NEVER pass Thomas or Sarah as a visual reference!)
     - `prompt` = the EXACT verbatim text of `prompts/assets/characters/<id>/v2.md`.
   - Save the full-resolution generated image (as lossless/high-quality WebP with alpha) to `prompts/assets/characters/<id>/v2.webp`.
3. **Inspect every generated portrait visually with `read_file` against the `CHANGELOG.md` acceptance checklist:**
   - **True transparent alpha** (`RGBA` mode, clean ink edges, zero white paper box, zero halo, zero checkerboard).
   - **Exact character rules:**
     - `maya_chen`: ~33 yrs, faint tiredness under eyes, looking at listener at screen-right (NOT down at her hands!), one hand raised low explaining, no lanyard/lab coat.
     - `daniel_reyes`: **EMPTY HANDS** (CRITICAL: ZERO pipe coupling, tools, or metal objects!), light from screen-right and above (NOT sinister under-lighting!), thumb working at grease on knuckles.
     - `olivia_hart`: ~45 yrs, crossed forearms, side light, ZERO stethoscope, ZERO medical/red cross symbols.
     - `lucas_weber`: ~27 yrs, framing L-hand beside shoulder with fingertips clearly inside the frame, NO camera prop.
   - If any portrait fails a check (e.g., Daniel still holding a metal object, clipped hand, opaque background, or glaring anatomical/style mismatch), log a surgical `v3.md` fix and retry ONCE (at most 1 retry per character).
4. **Produce runtime `480 × 525` transparent WebPs matching Thomas & Sarah's scale:**
   - Measure `thomas_blake.webp` and `sarah_morgan.webp` (`480 × 525`, hair top ~2–8 px below top edge, clean waist crop reaching bottom edge ~520–525 px, figure occupying ~77–89% of width, centered cleanly).
   - Crop/scale each of the 4 new `1024 × 1024` portraits cleanly (preserving full head/hands/shoulders, aligning hair top near 4–10 px from top and waist cleanly flush with bottom edge `y = 525` — no ragged floating fade-out above the bottom border!) to **`480 × 525`** RGBA WebP (`quality=90, method=6`) and save to `frontend/static/art/characters/<id>.webp`.
5. **Create a 6-character side-by-side comparison sheet:**
   - Render `course/evidence/27-rooms-and-portraits/27d-portraits-sheet.png` showing ALL SIX runtime `480 × 525` portraits (`thomas_blake`, `sarah_morgan`, `maya_chen`, `daniel_reyes`, `olivia_hart`, `lucas_weber`) in one row over a dark dialogue-panel background (`#151c22`) AND a light checkerboard strip, with pixel bounding-box metrics printed below each character.
   - Inspect `27d-portraits-sheet.png` via `read_file` to verify uniform head scale, clean alpha edges (no white fringe on dark background!), and strong silhouette variety across all 6 suspects!
6. **Write concise report (`< 300` words) in `course/evidence/27-rooms-and-portraits/27d-portraits-report.md`:**
   - OpenAI calls & estimated cost, dimensions/KB/alpha metrics for all 4 runtime WebPs vs Thomas & Sarah, any retries made, and visual QA results.

Placement: this machine (local).
