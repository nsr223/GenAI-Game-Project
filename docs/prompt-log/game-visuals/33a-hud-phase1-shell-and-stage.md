# Task 33A — Porthole & Margin UI · Phase 1: Full-Bleed 3D WebGL Stage, Fonts & Floating Glass HUD (`claude-opus-5-5`, `high`)

## Goal
Implement **Phase 1** of your approved **"Porthole & Margin"** UI redesign (`docs/status/ui-concept-proposal.md` §4.1–§4.9, matching the visual craft of your winning prototype `frontend/static/sketches/claude.html`) directly on top of the **LIVE 60 FPS Three.js SHARP-baked 3D WebGL stage** (`frontend/static/stage.js`)!

**CRITICAL REQUIREMENT FROM USER:**
The live 3D WebGL rooms (`albedo.webp` + `depth.png` 3D mesh, mouse/swell parallax, live storm portholes, Bridge 4-pane storm windows, synchronized lightning, `"px"` fixture lighting, and 3D device animations) MUST stay **100% live and untouched in quality** — now rendered **true full-bleed (`100vw × 100dvh`, ~97% art visible at rest)** behind the floating maritime glass HUD!

## Approved Defaults (from `docs/status/ui-concept-proposal.md` §6 — ALL 7 approved by Erik)
1. **Direction:** A+B Hybrid ("Porthole & Margin").
2. **Camera on 16:10 fullscreen:** Safe-width FOV with ≤ 6% overscan under top/bottom ink scrims in `stage.js` (`syncSize()`), while 2D fallback (`#room-image` + `scenes.json` % boxes) stays centered `16:9` letterboxed so percentage fallback boxes stay pixel-accurate!
3. **Accuse placement:** Diegetic in Capt. Sarah Morgan's conversation only (`#present-case`). No global Accuse button.
4. **Turn counter (`#turn`):** Kept in DOM (test contract!) inside the Journal header and Options Menu — NOT as a headline banner above the stage.
5. **Typography:** Vendor offline Latin `.woff2` subsets into `frontend/static/vendor/fonts/` (`Instrument Serif`, `Source Serif 4`, `IBM Plex Mono`, total ≤ ~300 KB, zero external network requests at runtime!).
6. **Idle markers default:** Subtle 40% breathing brass dots + `Space` reveal + Options Menu toggle (`Subtle` / `Always` / `Hover-only`).
7. **Session notes log:** Prepared cleanly for Phase 2 (UI-only memory, never sent to engine).

## Exact Phase 1 Scope
Touch ONLY the files needed for Phase 1 (leave the deep Observation caption rewrite, Disco dialogue rail rewrite, and two-page Journal book rewrite for Phases 2 & 3, while ensuring existing Observation/Dialogue/Journal remain 100% functional & readable during Phase 1!):
1. **Offline vendored fonts (`frontend/static/vendor/fonts/` + `@font-face` in `scene.css`):**
   - Download/vendor SIL OFL `.woff2` Latin subsets for `Instrument Serif` (400 / italic), `Source Serif 4` (variable or 400/600), and `IBM Plex Mono` (500/600) into `frontend/static/vendor/fonts/` with a short `README.md` noting license & source.
   - Verify **ZERO external network requests** when loading `/`!
2. **`frontend/static/stage.js`:**
   - Implement **safe-width camera FOV** in `syncSize()` so `1440×900` (16:10) and `1280×720` / `1920×1080` (16:9) keep the exact same horizontal coverage (~83% of `2048×960` width) with ≤ 6% vertical overscan softly masked by the top/bottom ink scrims (letterboxing in `--ink-900` beyond 6% on narrow/tall viewports).
   - Export/expose `pause()` and `resume()` (e.g. on the stage handle or via `stage.js` API) so full-screen modals (`#journal`, `#ship-map-dialog`, `#options`) pause the `requestAnimationFrame` render loop while open (saving GPU & keeping `backdrop-filter` silky smooth at 60 FPS) and resume cleanly on close!
   - Do NOT hardcode any room IDs in `stage.js` (enforced by `test_no_hardcoded_room_ids_in_stage_or_builder`!).
3. **`frontend/static/index.html`, `frontend/static/scene.css`, `frontend/static/scene.js`, `frontend/static/audio.js`, `frontend/static/player.js`, and new `frontend/static/hud.js`:**
   - Make `#investigation.game` full-viewport (`position: fixed; inset: 0; overflow: hidden`) with `.scene.eye-level-room` filling `100vw × 100dvh` (`border: 0; box-shadow: none`) and `.scene:not(.eye-level-room)` centered `16:9` letterbox for 2D fallback!
   - Replace `.masthead` and `.location-bar` with the **floating top-left glass room pill** (`DECK 02 ▪▪▫ · <Room Name>`, clicking opens `#ship-map-dialog`) + smooth **arrival title card** settling into the pill + compact **NPC face roster (`#present` / `#people`)** right beside the pill (`#people [data-npc]` must stay visible and clickable when NPCs are in the room!).
   - Build the **floating top-right 4-icon glass dock (`.hud-dock`)**:
     - `#sound-toggle` mounted cleanly inside `.hud-dock` by `audio.js`!
     - `#ship-map-open` (`◈ Map`, `aria-keyshortcuts="M"`)
     - `.journal-open` (`❏ Journal` with unread badge, `aria-keyshortcuts="J"`)
     - `#menu-open` (`≡ Menu`, `aria-haspopup="dialog"`, `aria-keyshortcuts="Escape"`)
   - Move `.stage-edge` ("behind you" exits like `Main corridor`, `Crew Quarters`, `Upper stairs`) **inside the bottom of the 3D frame** as crisp floating glass exit chips (`↶ <Name>`) over an 88 px bottom ink vignette! Remove `.legend` from the main screen (move its key/symbol guide into the Options/Help drawer).
   - Build **`<dialog id="options" class="drawer">`** in `hud.js`: opens on `#menu-open` or `Esc` when in explore mode (when no other modal is open); contains Resume, Sound toggle, Marker style selector (`Subtle` / `Always` / `Hover-only`), Text size (`M` / `L` via `--ui-scale`), Fullscreen toggle, Controls & Help legend, `#turn` readout, `#temporary-notice` / session info, and `#new-game` (wired to existing `#decision` confirmation!).
   - Keep **current Observation card (`aside.observation` / `#observation`)** cleanly styled as a compact floating glass card at bottom-center or bottom-right during Phase 1 so `#message`, `#recovery`, `#without-saving`, `#session-note` remain 100% readable & clickable without breaking any layout or tests (Phase 2 will give it the full caption-card + `Notes ▾` + toast polish!).
   - Keep `#dialogue`, `#journal`, `#ship-map-dialog`, `#case-file`, `#ending` working cleanly without clipping or overlapping the full-bleed stage (and call `pause()`/`resume()` when `#journal`, `#ship-map-dialog`, or `#options` open/close).
   - Keep `frontend/static/sketches/` untouched for now (will clean up in Phase 3).
4. **Test-compatibility contract & verification:**
   - Preserve ALL required DOM IDs, classes, roles, and accessible names listed in `docs/status/ui-concept-proposal.md` §4.8.
   - Update only the minimal selector changes in `tests/test_frontend_journal_tabs.py` (`.masthead .journal-open` → `.hud-dock .journal-open`) or any test affected by moving `.stage-edge` inside `.scene` or `#turn` into Journal/Options.
   - Run **BOTH**:
     1. `uv run pytest -q` (all offline tests must pass!)
     2. `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_journal_tabs.py tests/test_frontend_accusation.py -q` (using Chrome ANGLE Metal — ALL must pass with `0` console errors and `0` external requests!)
   - Capture live Phase 1 verification screenshots at `1440×900` and `1280×720` into `course/evidence/33-hud-porthole/33a-phase1-mess-hall-1440.png`, `33a-phase1-corridor-1440.png`, `33a-phase1-options-1440.png`, and `33a-phase1-mess-hall-1280.png`, and visually inspect EVERY ONE by eye to verify:
     - 3D WebGL canvas is live & full-bleed (`~95%+` visible at rest, porthole waves live, no clipped edge doors!).
     - Zero HUD overflow or overlap at both `1440×900` and `1280×720`.
     - Zero console errors and zero external requests!
   - Write a brief Phase 1 report to `course/evidence/33-hud-porthole/33a-phase1-report.md`.
