# Task 35B — 6 Core Evidence Inspection Plates in the Two-Page Journal (`codex`, `gpt-6.2-sol`, `medium`)

## Goal
Paint **6 cohesive ink-and-wash archival evidence inspection plates** (`EV-09`, `EV-11`, `EV-13`/`EV-14`, `EV-16`, `EV-17`, `EV-18`) matching `prompts/assets/style/swatch/v1.webp`, and wire them into the two-page parchment Journal (`#journal.book`) AND its facing-page **Compare (Page A vs. Page B)** spread on branch `feature/visuals-title-evidence`!

**STRICT DISJOINT FILE RULE (35A runs in parallel!):**
- Touch ONLY: `prompts/assets/evidence/*`, `frontend/static/art/evidence/*`, `frontend/static/journal.js`, `frontend/static/journal.css`, `tests/test_evidence_plates.py`, and `course/evidence/35-title-and-evidence/35b-*`.
- Do NOT touch `index.html`, `case.*`, `scene.*`, `hud.js`, `player.js`, `audio.js`, `stage.js`, or `tests/test_frontend_{stage,hud,accusation,journal_tabs}.py`.

## Part 1 — Six Spoiler-Free Ink-and-Wash Archival Plates (`gpt-image-2.6-sunburst`)
Read `OPENAI_API_KEY` from `.env` (never print secrets). Call `POST https://api.openai.com/v1/images/edits` directly via scratch Python `httpx` under `/tmp/build-35b/` with `model="gpt-image-2.6-sunburst"`, `size="1536x1024"` (or `"1024x1024"` if preferred — `1536x1024` 3:2 landscape fits the Journal right page & Compare spread super cleanly!), `quality="high"`, passing a simple clean PIL composition guide + `prompts/assets/style/swatch/v1.webp` as Image 2! *(For `EV-18`, ALSO pass `frontend/static/art/characters/maya_chen.webp` as Image 3 so Maya's face/hair/jacket match her canon portrait!)*

- Save every prompt & lossless master to `prompts/assets/evidence/<id>/v1.{md,webp}` (`ev_09`, `ev_11`, `ev_13`, `ev_16`, `ev_17`, `ev_18`; log `v2` if any plate needs a retry).
- Export optimized runtime WebPs (`640×427` or `600×400`, quality ~85, `< 120 KB` each) to `frontend/static/art/evidence/{ev_09,ev_11,ev_13,ev_16,ev_17,ev_18}.webp`.
- **CRITICAL CANON & QUALITY RULES:**
  - **ZERO baked English text, ZERO fake words, ZERO gibberish handwriting or timestamps!** Use pure visual ink-and-wash drawing, abstract ruled strokes, technical axes/ticks, and schematic shapes.
  - **ZERO spoilers, ZERO gore/blood, ZERO "weapon" framing!** Every plate must match `data/evidence.yaml` strictly:
    1. **`ev_09.webp` (`EV-09` — Apparatus cycle log):** Close-up ink-and-wash study of a marine sampling apparatus's pale paper strip-chart / monochrome telemetry printout resting on a brushed steel console, showing a clean flat baseline interrupted by one sudden sharp automated retry waveform spike and recovery — crisp fine axis gridlines, ZERO legible words or numbers.
    2. **`ev_11.webp` (`EV-11` — Medical-technical reconstruction):** Clean, clinical, non-gore ink-and-wash technical comparison sketch on cream drafting paper: left side shows a **broad flat hinged steel equipment service cover** swinging in a constrained arc; right side shows a **small compact circular contact profile** beside a subtle dotted ruler/arc comparison — restrained slate-blue and carbon ink, ZERO blood/gore/anatomical trauma, ZERO text.
    3. **`ev_13.webp` (`EV-13` Calibration station discrepancy & `EV-14` Injury and object comparison):** Ordinary, clinical ink-and-wash still life of a **2 kg cylindrical brushed stainless-steel laboratory calibration reference mass** (smooth machined cylinder with recessed lifting knob on top) sitting neatly on a stainless calibration tray beside a padded wooden storage box and fine lab tweezers under cool white lab light — **100% ordinary scientific instrument, NO blood, NO dramatic weapon lighting, NO text!**
    4. **`ev_16.webp` (`EV-16` — Draft transfer agreement):** Slightly opened dark-slate archival project folder on a steel workstation revealing folded cream engineering blueprints of an oceanic seawater mixer cylinder, technical schematic callout lines, and clipped dossier sheets with a small paperclip — ZERO readable words or company logos!
    5. **`ev_17.webp` (`EV-17` — Elena's preserved notes):** Open clothbound research field notebook on a warm wooden cabin desk beside a brass fountain pen, showing two hand-drawn ink scatter-plot graphs side by side with circled discrepancy points, small connecting arrows, and neat abstract ruled pen lines — ZERO unreadable gibberish words!
    6. **`ev_18.webp` (`EV-18` — Partial corridor recording):** **STRICT World Bible §2.3 & §3.2 framing!** Slightly muted cool-blue documentary video freeze-frame seen from a dimly lit ship corridor looking diagonally through a **small square steel-framed glazed viewing panel in a closed laboratory door**: inside the dim teal Wet Lab, **Dr. Maya Chen** (matching `maya_chen.webp`: dark hair tied back, beige field overshirt over rust-red tee) is partially framed in profile talking toward someone **completely outside the narrow window edge** — **Elena is NOT visible, NO body, NO strike/argument, NO camera HUD text or gibberish timestamps!**

## Part 2 — Wire Plates into Two-Page Journal & Compare Spread (`journal.js` & `journal.css`)
Inspect `frontend/static/journal.js` (lines 185–205, where `EV-00` currently builds `<figure class="archival-portrait">`) and `frontend/static/journal.css`:
- Generalize `evidenceBody(e)` in `frontend/static/journal.js` with a clean data-driven `evidencePlates` registry:
  - `EV-00` → keeps the existing taped `archival-portrait` (`/static/art/characters/elena_fischer.webp`, `"Dr. Elena Fischer · Lead Scientist"` — preserve `.archival-portrait` class so `tests/test_frontend_hud.py` stays 100% green!).
  - `EV-09` → `/static/art/evidence/ev_09.webp` · `"Apparatus retry trace"`
  - `EV-11` → `/static/art/evidence/ev_11.webp` · `"Cover arc vs. compact contact profile"`
  - `EV-13` → `/static/art/evidence/ev_13.webp` · `"2 kg stainless calibration reference mass"`
  - `EV-14` → `/static/art/evidence/ev_13.webp` · `"Calibration mass profile comparison"` *(reuses the spoiler-free `ev_13.webp` plate cleanly!)*
  - `EV-16` → `/static/art/evidence/ev_16.webp` · `"Draft transfer dossier"`
  - `EV-17` → `/static/art/evidence/ev_17.webp` · `"Elena's preserved notebook"`
  - `EV-18` → `/static/art/evidence/ev_18.webp` · `"Corridor viewing-panel still"`
- Style `.archival-plate` in `frontend/static/journal.css` to harmonize seamlessly with `.archival-portrait` and the tactile parchment book:
  - Warm cream archival photo/plate card with subtle paper drop shadow, translucent top masking-tape strip, fine ink border, crisp `IBM Plex Mono` uppercase caption underneath, slight gentle `transform: rotate(-0.6deg)` (flat `rotate(0)` under `prefers-reduced-motion` / `prefers-contrast: more`), fitting cleanly inside both the **Journal detail right page** AND the **Compare (Page A vs. Page B)** facing pages with **ZERO horizontal overflow** at `1440×900` and `1280×720`!
  - Include `img.addEventListener("error", () => { card.hidden = true; })` for graceful fallback.

## Part 3 — Visual Verification & Standalone Test (`tests/test_evidence_plates.py`)
- Create `tests/test_evidence_plates.py`:
  - Offline test verifying all 6 WebPs exist under `frontend/static/art/evidence/`, are valid WebP images `< 150 KB`, and are referenced cleanly in `journal.js` with zero `https?://` URLs.
  - Optional Playwright test (using `@pytest.mark.skipif` / `playwright` fixture matching `test_frontend_hud.py`) verifying that seeding a save with `EV-09`, `EV-11`, `EV-13`, `EV-14`, `EV-16`, `EV-17`, `EV-18` renders every `.archival-plate img` with `naturalWidth > 0`, works cleanly in **Compare (Page A vs. Page B)** with zero horizontal scroll (`scrollWidth <= clientWidth`) at `1440×900` and `1280×720`, and produces `0` console errors and `0` external requests!
- Render a 3×2 visual contact sheet `course/evidence/35-title-and-evidence/35b-evidence-plates-sheet.png` showing all 6 plates AND live Chrome Metal screenshots `35b-journal-ev18-1440.png` and `35b-compare-ev13-ev11-1440.png`, and **visually inspect EVERY ONE by eye** (checking especially `EV-18` has NO Elena/body, `EV-13` has NO blood/weapon framing, `EV-11` has NO gore, and ZERO plates have garbled text!).
- Run `uv run pytest tests/test_evidence_plates.py tests/test_frontend_journal.py -q` AND `uv run --with playwright pytest tests/test_evidence_plates.py tests/test_frontend_journal_tabs.py -q`!
- Write concise report to `course/evidence/35-title-and-evidence/35b-evidence-plates-report.md` (API cost, file sizes, visual checks). Do NOT commit yet.
