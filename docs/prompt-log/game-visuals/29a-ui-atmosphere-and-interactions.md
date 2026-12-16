# Task 29A: UI Atmosphere, Clickable In-Scene NPC Pins, Clamped Tooltips & Journal/Accusation Polish ($0 API Cost)

## Goal
Elevate the overall visual polish and spatial immersion of the *Beneath the Surface* player UI using pure CSS/JS/SVG (zero image-gen API calls, zero external network requests, locked 60 FPS) while preserving 100% of existing accessibility, keyboard navigation, and Playwright test contracts.

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `frontend/static/index.html`
  - `frontend/static/scene.css`, `frontend/static/dialogue.css`, `frontend/static/journal.css`, `frontend/static/case.css`
  - `frontend/static/scene.js`, `frontend/static/stage.js`, `frontend/static/player.js`, `frontend/static/dialogue.js`, `frontend/static/journal.js`, `frontend/static/case.js`
  - `tests/test_frontend_stage.py`, `tests/test_frontend_journal_tabs.py`, `tests/test_frontend_accusation.py`
  - `course/evidence/29-ui-and-map/29a-ui-polish-report.md` and before/after verification screenshots `course/evidence/29-ui-and-map/29a-*.png`
- **NEVER edit** `frontend/static/rooms/`, `frontend/scenes.json`, `frontend/static/art/`, `frontend/static/map.js`, `frontend/static/map.css`, `prompts/`, `docs/`, `data/`, or `game/`.
- **NEVER add external network requests** (no Google Fonts `<link>`, no CDNs — enforced by `capture_external_requests` in `tests/test_frontend_stage.py`!).
- **NEVER hardcode room IDs in `frontend/static/stage.js` or `tools/build_room_3d.py`** (enforced by `test_no_hardcoded_room_ids_in_stage_or_builder`!).

## Context to Read First
- `frontend/static/index.html`
- `frontend/static/scene.css`, `dialogue.css`, `journal.css`, `case.css`
- `frontend/static/scene.js`, `stage.js`, `player.js`, `dialogue.js`, `journal.js`, `case.js`
- `tests/test_frontend_stage.py`, `tests/test_frontend_journal_tabs.py`, `tests/test_frontend_accusation.py`

## Deliverables

### 1. Dark Maritime Stage Framing + Tactile Parchment Field Notes (`scene.css`)
- Replace the glaring bright-beige full-page surround (`--paper: #f5f3eb`) with a cohesive **dark North Atlantic shipboard frame**:
  - Body/page background: deep maritime slate (`#111c21` with subtle radial vignette `#17272e → #0c1519`), crisp pale cream masthead & location-bar text (`#efe7d6`), subtle warm brass hairline dividers (`#bc9058` / `#526466`), and clean stage bezel (`box-shadow: 0 18px 42px #050b0e80; border: 1px solid #3c5154`).
  - Keep the right-hand **Field notes (`aside .observation`)** card styled as a **tactile warm parchment card** (`background: #f3efe2; color: #183337; border-top: 3px solid #bc9058; padding: 18px 20px; border-radius: 2px; box-shadow: 0 8px 24px #060e1255`) so the auditor's notes read like real paper held aboard a dark stormy vessel, while the 3D viewport glows seamlessly alongside `#dialogue` (`#1c2a31`)!
  - Refine typography spacing and letter-spacing cleanly using crisp offline system font stacks (zero external requests!).
  - Keep `#ending` readable and atmospheric (centered parchment Captain's Record dossier card over the dark maritime slate background).

### 2. Clickable In-Scene NPC Pins (`stage.js`, `scene.js`, `player.js`, `scene.css`, `dialogue.css`)
- Currently `.stage-pin` in `stage.js` is a non-interactive `<img class="stage-pin">` (`pointer-events: none`) sitting low on the floor, while `#present` duplicates the character above the stage.
- Upgrade `.stage-pin` into a **clickable, keyboard-accessible `<button type="button" class="stage-pin" data-npc="...">`** inside `#hotspots` (keeping class `stage-pin` so `page.locator(".stage-pin").count()` assertions in tests still pass!):
  - Contains `<img src="/static/art/characters/<id>.webp" alt="">` + `<span class="stage-pin-label"><name> · Talk</span>` shown cleanly on `:hover` / `:focus-visible`.
  - Clicking a `.stage-pin` opens dialogue with that NPC directly (wire cleanly through `scene.js` / `player.js`, respecting `body[data-mode="busy"]` / `readonly`!).
  - Style `.stage-pin` cleanly: `width: clamp(30px, 3.8cqw, 44px)`, crisp brass ring (`border: 2px solid #e6c68a`), soft drop shadow, subtle hover scale/glow, `cursor: pointer`, `pointer-events: auto`, `z-index: 257`.
  - Keep `#present` / `#people button` working and slimmed down cleanly (compact subtle presence strip so existing tests clicking `#people button` keep passing 100%, without visually competing with the 3D scene!).

### 3. Polished 3D Hotspot Markers, Clamped Tooltips & Inspected State (`scene.css`, `scene.js`)
- Replace the flat translucent grey hover fill (`#e3ebe726`) over hovered watercolor objects with a subtle warm brass highlight (`#ffe8a618`) + crisp glowing brass marker ring (`outline: 2px solid #f4d284; box-shadow: 0 0 12px #f4d28466; transform: translate(-50%, -50%) scale(1.12)` on `.symbol`).
- **Clamp hover `.hotspot-label` inside the viewport:** ensure near-edge hotspots (like `wet_lab_door_main`, `cabin_player`, `bridge_navigation_console`, `bridge_comms_console`) never clip their tooltip text off the left/right/top/bottom edges of `.scene`! (Hint: use CSS or compute `--label-align` / clamped offset in `stage.js` `layoutHotspots()` once on attach/resize — zero per-frame layout!)
- **Inspected-object state:** Track inspected object IDs in session memory (`scene.js`) so objects the player has already inspected get a subtle `.inspected` class (slightly muted teal-gold dot vs. bright warm brass dot on uninspected objects, never hiding or disabling them!).

### 4. Subtle Room-Transition Crossfade (`scene.js`, `scene.css`)
- When switching to a different room (`changed === true` in `scene.js`), briefly apply a lightweight `180 ms` dark ink opacity fade on a `.scene-veil` overlay (pure GPU `opacity` transition, `pointer-events: none`, completely disabled under `@media (prefers-reduced-motion: reduce)` so reduced-motion tests stay instantaneous and deterministic!).

### 5. Dialogue, Journal & Accusation Craft (`dialogue.css`, `dialogue.js`, `journal.css`, `journal.js`, `case.css`, `case.js`)
- **Dialogue portrait room mood & thinking glow:**
  - Set subtle room-atmosphere CSS custom properties via `body[data-room=...]` in `dialogue.css` (warm amber-slate for living/editing spaces, cool storm-blue for bridge/dry lab, clinical steel for medical bay/wet lab) — note: keep all room-specific styling in CSS (`dialogue.css`), NEVER in `stage.js`!
  - Add a subtle warm breathing aura behind `#portrait` while `#thinking` is visible (`#dialogue:has(#thinking:not([hidden])) #portrait`).
- **Journal visual hierarchy (`journal.js`, `journal.css`):**
  - Add clean minimal inline SVG carbon-ink icons next to evidence entries based on `source_type` (`document`, `machine_log`, `testimony`, `analysis`, `physical`, `recording`, `statement`, `memory`).
  - Show each suspect's circular portrait thumbnail (`36×36`, `object-fit: cover; object-position: 50% 0`) beside their name in the Journal **Statements** section.
- **Accusation suspect cards (`case.js`, `case.css`):**
  - Inside `#case-file #suspects label`, include each suspect's circular portrait thumbnail (`42×42`, `object-fit: cover; object-position: 50% 0`) beside their name and role so the final accusation feels like a real detective climax!

## Verification & Evidence
1. Run `uv run pytest -q` AND `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_journal_tabs.py tests/test_frontend_accusation.py -q` — ALL tests must pass with `0` console errors and `0` external network requests!
2. Add a Playwright test in `tests/test_frontend_stage.py` confirming clicking `.stage-pin` in `mess_hall` opens `#dialogue` with Thomas Blake!
3. Capture live Chrome Metal screenshots (`1440×900`) into `course/evidence/29-ui-and-map/`:
   - `29a-mess-hall-ui.png` (showing dark maritime framing, parchment Field Notes card, clickable Thomas pin, brass hover marker)
   - `29a-dialogue-ui.png` (showing dialogue with room-tinted portrait backdrop)
   - `29a-journal-ui.png` (showing inline source-type icons & statement portraits)
   - `29a-accusation-ui.png` (showing suspect portraits on accusation cards)
   Inspect ALL 4 screenshots visually!
4. Write concise report (`< 300` words) in `course/evidence/29-ui-and-map/29a-ui-polish-report.md`.

Placement: this machine (local).
