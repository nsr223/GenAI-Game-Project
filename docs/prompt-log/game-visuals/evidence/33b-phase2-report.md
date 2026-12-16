# 33B · Porthole & Margin, Phase 2: observation caption, hotspot craft, dialogue rail

Branch `feature/visuals-hud-porthole`, 2026-12-08, not committed. Spec: `docs/status/ui-concept-proposal.md` §4.1–§4.9 and the visual craft of `frontend/static/sketches/claude.html`.

## Result

| Check | 1440×900 | 1280×720 |
|---|---|---|
| `#observation` hidden at rest (arrival text only in `#arrival`) | ✓ | ✓ |
| Caption on inspect: eyebrow = engine label, `#message` serif 20/30 | ✓ 736×125 at y 671–796 | ✓ 736×125 at y 491–616 |
| `Esc` #1 dismisses the caption, `Esc` #2 opens `#options` | ✓ | ✓ |
| Every hotspot still hit-tests to itself while the caption is open | ✓ | ✓ |
| `Space` hold: all nameplates (4 objects + 1 pin in Mess Hall), inside the safe rect, 0 overlaps; release hides them | ✓ (tested) | ✓ (probed) |
| Dialogue: dialog = viewport, rail `clamp(26rem, 31vw, 32rem)` | 446 px | 416 px |
| RGBA portrait (480×525) in the left area, not clipped | 600×656 at x 197 | 487×533 at x 188 |
| Rail parts (head, name, Journal, ✕, tabs, transcript, composer) inside the viewport, no rail overflow | ✓ | ✓ |
| Console errors / external requests | 0 / 0 | 0 / 0 |

## What changed

| File | Change |
|---|---|
| `index.html` | `aside.observation` replaced by `section#observation.caption` (hidden; `#caption-subject`, ✕ `.caption-close`, `#message`, `#session-note`, `#recovery`, `#without-saving`, `Notes ▾` + `#notes`). Added the `#toasts` popover region. `#dialogue.rail-dialog`: `.talk-stage` with `#portrait` on the left, a `.rail` on the right (header with role, name, `.journal-open`, ✕ `#leave`, `#present-case`; transcript; footer with tabs, `#choices`, composer, key hint). Every existing dialogue id is kept. Help lists `Space` names and `1–9`. |
| `scene.js` | Nameplate system: hover/focus shows one verb plate; `setReveal()` (Space) or Menu → *Always* shows all of them. Plates are clamped to a safe rect (below the 72 px HUD band, above the 88 px exit strip, inside `.scene`), get a vertical collision nudge, and follow the swell via rAF only while shown. A 1 px brass SVG edge traces the hovered region's `--clip-poly`. Locked text is passed to the plate (`data-locked`). New exports: `hotspotName()` and `refreshLabels()`. |
| `hud.js` | `caption` controller: show/hide, warn/locked tone, re-announces `#message` when it becomes visible, focus goes back to the opener, no timer, and session notes (last 8, kept only in memory in this tab). `Esc` closes a dismissable caption before the menu opens. A click on bare room dismisses. Toasts for `evidence_collected`, `lead_added` and `claim_recorded` show for 4 s in a top-layer popover. `Space` calls `setReveal`. Sets `body[data-layer=explore\|inspect\|talk]`. An open dialog hides the plates. |
| `player.js` | Caption rules: inspect → object name. Locked exit → exit name with an amber rule. Room change → hidden, unless the engine appended lines such as "New topic for …", which then show under the room name. Error/recovery/readonly → amber caption, with ✕ hidden while a recovery button is offered. "Saving is off" → shown once. `render()` now takes `{action, target}` instead of `inspectedTarget`. |
| `dialogue.js` | Numbered chips (`.chip`, `.chip-n` with `aria-hidden`, `aria-keyshortcuts`). Keys `1–9` pick option *n* while the list is open, unless focus is in a text field or another dialog is on top. |
| `scene.css` | 9 px brass dots, ink chevron dots for doors, lock dots for locked doors. Hollow `--noted` ring at 30 % plus a "· noted" plate suffix. 4 s staggered breathe (static under reduced motion). Hover scale 1.25 with a warm fill. Verb plates (`🔍 Inspect ·`, `→`, `🔒 … — locked text`, `· Talk`) via CSS pseudo-elements, so label text stays the engine name. Inline SVG data-URI cursors (magnifier, arrow, speech, lock) with a `pointer` fallback. Pins are 40–44 px. Caption and toast styling. Talk layer hides pins, hotspots, caption, roster, title card and dock. |
| `dialogue.css` | Rewritten for the rail: transparent left column over the live canvas, gradient `::backdrop`, the portrait with a room-tinted rim light (on a wrapper, so the fade mask doesn't crop the glow) and a thinking hum. Glass rail, transcript anchored to the bottom, Instrument Serif 30 px name, Source Serif 19.5 px NPC lines, distinct player lines, notice pills, chips, composer. Bottom-sheet fallback at `max-width: 760px` / `max-height: 520px`. |
| `tests/test_frontend_hud.py` | 6 new tests (offline markup contract; inspect → caption → `Esc` order, click-through, notes, bare-wall dismiss, toast, room change; `Space` reveal with no overlap and safe rect; Thomas rail at 1440×900 and 1280×720 incl. portrait placement, no clipping, `1` key picks a topic, `1` types into `#question`, focus returns to the pin). The Phase 1 test now expects the caption to be hidden at rest. The `https?://` check skips the SVG namespace string and now also covers `dialogue.css`. |

`stage.js`, `journal.*`, `map.*`, `case.*` and `sketches/` were not touched in this phase.

## Tests

- `uv run pytest -q` → **177 passed, 29 skipped** (the skips are browser tests without Playwright).
- `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_journal_tabs.py tests/test_frontend_accusation.py tests/test_frontend_hud.py tests/test_frontend_dialogue.py -q` (Chrome, ANGLE Metal) → **63 passed**.
- `uv run --with playwright pytest -q` (everything) → **206 passed**.

## Screenshots (all inspected by eye)

Required: `33b-phase2-explore-1440.png`, `…-inspect-1440.png`, `…-space-reveal-1440.png`, `…-dialogue-1440.png`, `…-dialogue-1280.png`. Extras: `…-notes-{1440,1280}.png`, `…-explore/inspect/space-reveal-1280.png`, `…-locked-exit-1440.png`, `…-corridor-space-reveal-1440.png`.

- **Explore:** no card at rest. There are four faint dots and the Thomas medallion, and the exit chip sits in the strip.
- **Inspect:** a "MESS TABLE · FIELD NOTE" caption above the exit strip. Hovering the table shows the brass region edge and "🔍 INSPECT · Mess table · *noted*"; the noticeboard dot is a hollow ring.
- **Space reveal:** five plates with no overlap. In the Main corridor all seven door plates show, including "🔒 Wet Laboratory — The captain has secured…".
- **Dialogue:** Thomas stands in the live, lightly dimmed Mess Hall with a warm rim light. The rail shows the transcript (topic, statement pill, free-text question, NPC line), the numbered evidence chip, the composer and the key hint. At 1280×720 the layout holds with a 416 px rail.

Dialogue screenshots used the real server (`python -m frontend.server`, `LLM_PROVIDER=fake`), because the Gradio queue routes exist only after `Server.launch` (see 4).

## Deviations and open questions (please decide)

1. **The caption can still cover a low hotspot visually.** Its body passes clicks through (`pointer-events: none`, controls excepted), so nothing becomes unclickable and the hit tests pass. But when it is open in the Main corridor it hides the Lower stairs marker until dismissed. An alternative would be to move the caption up when the clicked object sits in its band.
2. **`#spoken` stays the screen-reader log**, as before. The visible transcript is `.transcript` / `#lines`. The task text called the transcript `#spoken`, but changing that would move the live region.
3. **`1–9` work only while Topics/Evidence is open** (§4.7). With the list closed, digits do nothing.
4. **Pre-existing:** under the raw-uvicorn test fixture `/gradio_api/call/{talk,topic}` returns 404, because `gr.Server` builds them in `launch()`. No browser test sends a real question. The new rail test intercepts the topic call with `page.route`.
5. **Toast wording:** `claim_recorded` has no player-safe title, so it reads "Added to journal: a new statement · J". Leads use their engine text, cut off with an ellipsis. The toast stack sits just below the HUD row (top + 56 px) so it doesn't collide with the roster at 1280.
6. **`#leave`** is now a ✕ glyph with the accessible name "Leave conversation" (previously "Leave"). No test relied on the old name.
7. **Not done:** the busy spinner on the clicked marker (only the existing `#elapsed` label shows), the `?` help shortcut, and an FPS capture with the rail open. The stage keeps rendering while talking, by design.

## Proposed next steps

1. Decide on (1): keep the fixed bottom caption, or lift it when the clicked object sits in its band.
2. Phase 3 (33C): the two-page Journal book, the Map chart restyle, the Captain's Record, and `sketches/` cleanup.
3. Add a busy-state ring on the clicked marker, and measure FPS with the rail and toasts open at 1440×900.
