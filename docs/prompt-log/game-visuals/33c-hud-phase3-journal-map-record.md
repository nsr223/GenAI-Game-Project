# Task 33C — Porthole & Margin UI · Phase 3: Two-Page Parchment Journal Book, Chart Map, Captain's Record & Sketch Cleanup (`claude-opus-5-5`, `high`)

## Goal
Complete **Phase 3** of the approved **"Porthole & Margin"** UI redesign (`docs/status/ui-concept-proposal.md` §4.1–§4.9, matching the visual craft of `frontend/static/sketches/claude.html`) on `feature/visuals-hud-porthole`, then remove the temporary `frontend/static/sketches/` mockups and verify **100% of offline + Chrome ANGLE Metal Playwright tests** pass with zero errors and zero external requests!

## Exact Phase 3 Scope

### 1. Tactile Two-Page Parchment Journal Book (`frontend/static/journal.css`, `frontend/static/journal.js`, `frontend/static/index.html`)
- Restyle `<dialog id="journal" class="book">` to match `claude.html` and `docs/status/ui-concept-proposal.md` §4.1–§4.2:
  - Centered tactile open book (`min(1240px, 94vw) × min(780px, 90dvh)`) floating over the blurred, paused 3D stage (`#journal::backdrop` `background: #0c151966; backdrop-filter: blur(6px) brightness(.45)`, stage already paused via `hud.js`!).
  - Warm archival parchment spread (`--paper: #f3efe2`, `--paper-2: #e9e2cf`, `--rule: #b9b9a6`, `--ink-text: #183337`, subtle center book-spine shadow gradient, fine brass/ink rules).
  - **Two-page layout:**
    - **Left page:** header (`RV MERIDIAN · Investigation journal`, `#turn` mirror e.g. `Turn 3`, crisp `✕ [J]` close button `#close-journal`) + clean section index list (`.index-entry` with existing inline SVG source-type icons, unread brass dot/badge, and statement portraits!).
    - **Right page:** active entry detail in generous editorial serif (`Instrument Serif` title + `Source Serif 4` 19/29 px body — keeping Elena Fischer's framed archival portrait card on `EV-00`, Observed / Questions / Related sections, and `[Add to comparison]` button!).
    - **Compare mode (`Compare` tab / `#compare-open`):** transforms the two facing pages into a **side-by-side Page A (left) vs. Page B (right)** comparison spread with clear item pickers/swap & comparison readout!
  - **Right fore-edge ribbon bookmarks:** section tabs (`Evidence`, `Statements`, `Leads`, `Compare`, keeping `[data-section=…]` & `#compare-open` exact selectors!) styled as tactile bookmaker ribbons tucked onto the right edge of the open book (falling back cleanly to a top tab strip below `900 px` width so narrow viewports never clip!).
  - **Keyboard shortcuts:** `1–4` switch between Evidence / Statements / Leads / Compare when `#journal` is open (ignoring inputs/modifiers); `J` or `Esc` closes `#journal` and returns focus cleanly to the opener!
  - Clean up any leftover `.masthead` CSS rules in `journal.css`.

### 2. Chart-Styled Top-Down Ship Map (`frontend/static/map.css`, `frontend/static/map.js` only if needed)
- Restyle `#ship-map-dialog` to harmonize seamlessly with the blurred, paused 3D stage backdrop (`blur(6px) brightness(.45)`) and the nautical parchment/brass chart aesthetic (`min(1140px, 94vw)` dark-brass frame around our top-down 3-deck `/static/art/map/ship_map.webp` chart, crisp `Instrument Serif` header + `✕ [M]` close button).
- Preserve 100% of existing `.ship-map-img`, `.ship-map-station` (6 suspect portrait pins), `.ship-map-current`, `.ship-map-exit`, cabin buttons, and `M` / `Esc` behavior (`test_ship_map_traversal_and_dialog` must stay green!).

### 3. Captain's Record Accusation Spread & Ending (`frontend/static/case.css`, `frontend/static/case.js`, `frontend/static/index.html`)
- Restyle `<dialog id="case-file" class="case-dialog record">` (entered diegetically via Capt. Sarah Morgan's `#present-case` button) as a **tactile two-page parchment Captain's Record** over the same blurred, paused 3D backdrop:
  - **Left page:** your collected investigation summary (evidence, statements, leads — linking cleanly into Journal as today, zero spoilers or readiness/strength meters!).
  - **Right page:** dramatic **3×2 grid of all 6 suspect portrait cards** (`#suspects`, preserving exact radio accessible names = suspect names!) + `#case-next` submit button.
- Restyle `#decision` (confirm dialog) and `#ending` (final case resolution card on dark maritime ink backdrop) to match the new typography (`Instrument Serif` + `Source Serif 4` + `IBM Plex Mono`) and warm parchment-on-ink craft.
- Preserve ALL selectors & flows tested by `tests/test_frontend_accusation.py`!

### 4. Help Shortcut `?`, Reduced-Motion / High-Contrast Polish & Temporary Sketch Cleanup
- Wire `?` in `hud.js` (when in explore mode, no input focused, no modal open) to open `#options` focused on the Controls & Help section (matching §4.7!).
- Verify `prefers-reduced-motion: reduce` and `prefers-contrast: more` behave cleanly across Journal, Map, and Captain's Record (glass alpha → 1.0, blur dropped under high contrast; fades only under reduced motion).
- **Delete temporary `frontend/static/sketches/` directory** (`index.html`, `claude.html`, `codex.html`, `gemini.html`) — keep the logged design specs `docs/prompt-log/game-visuals/32{a,b,c}-ui-sketch-*.md` intact for our course grading trail!

## Verification (MANDATORY)
1. Add Phase 3 Playwright tests to `tests/test_frontend_hud.py`:
   - Journal opens as two-page book over paused stage (`rAF == 0`), `1–4` keys switch sections (`Evidence`, `Statements`, `Leads`, `Compare`), `J` / `Esc` closes and resumes stage (`rAF > 0`).
   - `?` opens `#options` from explore mode.
   - Zero overflow at `1440×900`, `1280×720`, and `1920×1080` across Explore, Journal, Map, and Captain's Record, with `0` console errors and `0` external requests.
2. Run the **ENTIRE test suite**:
   - `uv run pytest -q` (offline)
   - `uv run --with playwright pytest -q` (FULL suite including ALL frontend browser tests on Chrome ANGLE Metal!)
3. Capture and **visually inspect by eye** live Chrome ANGLE Metal screenshots in `course/evidence/33-hud-porthole/`:
   - `33c-phase3-journal-1440.png` (two-page parchment Journal book showing Elena `EV-00` archival portrait + right-edge ribbon bookmarks!)
   - `33c-phase3-compare-1440.png` (side-by-side Page A vs. Page B Compare spread!)
   - `33c-phase3-map-1440.png` (top-down 3-deck Ship Map chart over blurred 3D backdrop!)
   - `33c-phase3-case-file-1440.png` (two-page Captain's Record with 6 suspect portrait cards!)
   - `33c-phase3-journal-1280.png` (`1280×720` check!)
4. Write a concise final report to `course/evidence/33-hud-porthole/33c-phase3-report.md`. Do NOT commit yet.
