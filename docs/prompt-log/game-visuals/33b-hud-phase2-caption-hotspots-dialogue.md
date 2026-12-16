# Task 33B — Porthole & Margin UI · Phase 2: Editorial Observation Caption, 3D Hotspot Craft & Disco Dialogue Rail (`claude-opus-5-5`, `high`)

## Goal
Implement **Phase 2** of the approved **"Porthole & Margin"** UI redesign (`docs/status/ui-concept-proposal.md` §4.1–§4.9, matching the visual craft of `frontend/static/sketches/claude.html`) on top of Phase 1's live 60 FPS full-bleed Three.js 3D WebGL stage (`feature/visuals-hud-porthole`).

## Exact Phase 2 Scope
Touch ONLY the files needed for Phase 2 (`frontend/static/{index.html,scene.css,scene.js,player.js,hud.js,dialogue.css,dialogue.js}` + tests + `course/evidence/33-hud-porthole/33b-*`). Leave the two-page Journal book, Map chart restyle, Captain's Record, and `sketches/` cleanup for Phase 3 (`33C`).

### 1. Editorial Observation Caption (`#observation`) + Session Notes + New-Entry Toasts
- Retire the always-visible top-right "Field notes" card (`aside.observation`)!
- Replace it with the **rising bottom-center frosted ink-glass caption card (`#observation.caption`)** positioned above the bottom exit strip (`left: 50%; bottom: 104px; translate: -50% 0; width: min(46rem, 100vw - 2 * var(--gutter))`), styled identically to `claude.html`:
  - **Hidden at rest** on room arrival! Arrival messages like `"You go to Mess Hall."` are **suppressed visually** (kept announced cleanly via `#arrival` sr-only live region while the room title card settles into the pill), so **`#observation` is hidden during exploration** and NEVER blocks low hotspots (`engineering_workbench`, `cabin_desk_elena`, etc.) during room walkthroughs!
  - **Rises smoothly on inspect** (or locked-exit feedback, or error/recovery state `#recovery` / `#without-saving` / `#session-note` with an amber accent rule):
    - Eyebrow (`#caption-subject`): clicked object/exit display name (sourced strictly from the engine's button label — zero invented names!).
    - Serif body (`#message` in `Source Serif 4`, `20px/1.5`, `max 62ch`, keeps `role="status" aria-live="polite" aria-atomic="true"`).
    - Dismiss button `✕` (`.caption-close`), plus dismiss on `Esc` (when no modal is open, `Esc` dismisses `#observation` FIRST before opening `#options` on a second `Esc`!), plus dismiss on clicking bare stage/empty wall, plus auto-hide when moving to another room! **NO auto-dismiss timer** (WCAG 2.2.1).
  - **Optional Session Notes (`Notes ▾`):** include a compact collapsible session log inside `#observation` (and/or reachable when an observation is open) showing the last ~8 observations from this tab's UI-only memory (never sent to engine or NPC prompts!).
  - **New-Entry Toasts (`#toasts`):** when an inspect/dialogue action produces new journal entries (`result.events` or journal count increase), display a crisp top-center frosted glass toast (`Added to journal: ‹engine title› · J`) for 4 s alongside the one-shot Journal badge pulse!

### 2. 3D Hotspot Craft, Verb Cursors, Clamped Nameplates & `Space` Reveal
- Upgrade the live 3D hotspot markers & popovers in `scene.css`, `scene.js`, and `hud.js`:
  - **Idle state:** quiet 9 px brass-ink dots (`40%` opacity, subtle 4 s breathe — static under `prefers-reduced-motion`; respects Options Drawer marker preference `Subtle` / `Always` / `Hover-only`).
  - **Hover / focus-visible:** crisp region highlight via the existing `--clip-poly` polygon (`#ffe8a618` warm fill + subtle 1 px brass glow), dot scales slightly, and clamped top-layer `popover="manual"` **verb nameplate** (`🔍 Inspect · <Name>`, `→ <Name>`, `🔒 <Name> — <locked_text>`, `<Name> · Talk`) clamped strictly inside the **safe viewport rect** (excluding top 72 px HUD band and bottom 88 px exit strip, so `test_stage_tooltip_stays_within_scene` passes cleanly at `800`, `540`, and `1440` widths!).
  - **Verb cursors:** lightweight inline SVG data-URI cursors (`magnifier` on inspectables, `arrow` on exits, `speech` on NPC pins, `lock` on locked exits) with clean `pointer` fallback (zero external URLs!).
  - **Inspected state:** already-inspected objects shift to a hollow `--noted` (`#7fa697`) ring at ~30% opacity and append `" · noted"` in their nameplate (not colour-only!).
  - **NPC pins (`.stage-pin`):** crisp 40–44 px circular portrait medallions at chest height with brass ring & `Talk` verb nameplate on hover/focus (`aria-label="Talk to <Name>"`).
  - **Hold `Space` to reveal ALL hotspots AND nameplates:** holding `Space` (when focus is not in an input/textarea/button and no dialog is open) reveals every hotspot marker and every nameplate in the room simultaneously with a simple vertical collision nudge so overlapping labels separate cleanly; releasing `Space` hides them! (And Options → `Always` keeps markers + labels visible cleanly.)

### 3. Disco-Style Right Dialogue Rail + Live RGBA Portrait Standing *In The 3D Room*
- Rebuild `#dialogue` (`dialogue.css`, `dialogue.js`, `index.html`) to match `claude.html` and `docs/status/ui-concept-proposal.md` §4.2:
  - `<dialog id="dialogue" class="rail-dialog">` covers the full viewport (`inset: 0; width: 100vw; height: 100dvh; max-width: none; max-height: none; margin: 0; background: transparent; border: 0; display: grid; grid-template-columns: 1fr clamp(26rem, 31vw, 32rem)`).
  - Left column (`1fr`) stays **transparent over the live 3D room** (soft subtle gradient dim via `#dialogue::backdrop`, room stays visible & atmospheric, `.hud-dock` hides while talking), staging the speaker's **real `480×525` RGBA cutout portrait (`#portrait`) standing directly in the room** at full scale with a subtle room-tinted rim glow & thinking-hum breathing pulse — NO boxed portrait card!
  - Right column (`clamp(26rem, 31vw, 32rem)`) is the **tall frosted dark-ink glass dialogue rail**:
    - Header: role eyebrow, speaker name (`#speaker-name` in `Instrument Serif` 30 px), existing `.journal-open` button, `#present-case` button (when talking to Capt. Sarah Morgan), and `✕` Leave button.
    - Transcript (`#spoken`): flows cleanly upward with newest lines at the bottom, generous serif reading typography (`Source Serif 4`, 19–20 px) for NPC lines and crisp distinct styling for player lines.
    - Controls: **numbered (`1–9`) topic / evidence chips** (pressing keys `1–9` picks option *n* when focus is NOT in `#question`!), `[Topics]` / `[Show evidence]` toggle buttons, and the free-text question composer (`#question`, `#send`).
  - Responsive fallback `@media (max-width: 760px), (max-height: 520px)` collapses cleanly to a readable bottom sheet.
  - Keep ALL existing dialogue DOM IDs, Gradio SSE streaming (`/gradio_api/call/{talk,topic}`), `Escape` focus return to the opener (`.stage-pin` or `#people [data-npc]`), and `test_frontend_dialogue.py` / `test_frontend_stage.py` / `test_frontend_accusation.py` contracts 100% intact!

## Verification (MANDATORY)
1. Preserve ALL §4.8 test-compatibility selectors and zero external network requests.
2. Add/update Phase 2 tests in `tests/test_frontend_hud.py`:
   - Inspecting an object reveals `#observation` with object-name eyebrow and `#message`, and `Esc` dismisses `#observation` BEFORE opening `#options` on a second `Esc`.
   - Holding `Space` reveals `.hotspot-label` nameplates in the room and releasing hides them.
   - Clicking Thomas Blake opens the full-viewport right dialogue rail with the RGBA portrait staged in the left area and zero clipping at `1440×900` and `1280×720`.
3. Run **ALL tests**:
   - `uv run pytest -q`
   - `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_journal_tabs.py tests/test_frontend_accusation.py tests/test_frontend_hud.py -q` (Chrome ANGLE Metal)
   - Also check `tests/test_frontend_dialogue.py` passes cleanly!
4. Capture and **visually inspect by eye** live Chrome ANGLE Metal screenshots in `course/evidence/33-hud-porthole/`:
   - `33b-phase2-explore-1440.png` (clean room at rest — 0 field-notes card clutter!)
   - `33b-phase2-inspect-1440.png` (rising bottom-center frosted glass caption + `"· noted"` state)
   - `33b-phase2-space-reveal-1440.png` (`Space` hold revealing all verb nameplates with zero overlap)
   - `33b-phase2-dialogue-1440.png` (Thomas Blake RGBA portrait standing directly in live 3D Mess Hall + right Disco rail!)
   - `33b-phase2-dialogue-1280.png` (`1280×720` check)
5. Write a concise report to `course/evidence/33-hud-porthole/33b-phase2-report.md`. Do NOT commit yet.
