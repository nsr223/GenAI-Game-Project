# 33C · Porthole & Margin, Phase 3: Journal book, chart map, Captain's record

Branch `feature/visuals-hud-porthole`, 2026-12-08, not committed. Spec: `docs/status/ui-concept-proposal.md` §4.1–§4.9, plus the visual craft of the (now deleted) `sketches/claude.html`. The task prompt is logged in `docs/prompt-log/game-visuals/33c-hud-phase3-journal-map-record.md`.

## Result

| Check | 1440×900 | 1280×720 | 1920×1080 |
|---|---|---|---|
| Journal: centred two-page book `min(1240px, 94vw) × min(780px, 90dvh)`, backdrop `blur(6px) brightness(.45)` | ✓ (tested) | ✓ | ✓ |
| Stage paused while the Journal is open (rAF 0), running again after `J` / `Esc` | ✓ (tested) | – | – |
| `1–4` switch Evidence / Statements / Leads / Compare; `J` toggles; focus returns to the opener | ✓ (tested) | – | – |
| Compare: page A left, page B right, pickers, swap, readout | ✓ (tested) | ✓ | ✓ |
| Ship map: chart in a dark brass frame, 6 portrait pins, "You are here", `M` toggles closed | ✓ (tested) | ✓ | ✓ |
| Captain's record: summary on the left, 3 × 2 portrait cards on the right, radio names = suspect names | ✓ (tested) | ✓ | ✓ |
| No page overflow; key controls inside the viewport (explore, journal, map, record) | ✓ (tested) | ✓ (tested) | ✓ (tested) |
| `?` opens the menu, focused on Controls & help (not while typing) | ✓ (tested) | – | – |
| Console errors / external requests | 0 / 0 | 0 / 0 | 0 / 0 |

Also checked by probe, not by test: below 900 px the ribbons turn into a top tab strip (860 px: no clipping). Below 760 px the book folds into one scrolling column (420 px: no horizontal scroll). Under `prefers-contrast: more` the backdrop becomes solid ink with no blur, and paper grain, spine shading and card tilt are dropped. Under reduced motion, opening is a 120 ms fade and ribbon/card transitions are off.

## What changed

| File | Change |
|---|---|
| `index.html` | `#journal.book`: `.book-spread` with a left page (header with `RV Meridian · Turn n`, `Investigation journal`, `#close-journal` as ✕ `J` with name "Close journal", `#book-status`, `#book-index`) and a right page (`#book-scroll > #book-page`), plus `nav.book-nav.ribbons` with the same `[data-section]` buttons and `#compare-open` (`aria-keyshortcuts` 1–4). `#case-file.record`: a left page (title, lede, `#case-records`, foot) and a right page (fieldset `#suspects`, `#case-back`, `#case-next`). Help has an `id`, a focusable title, and lists `1–4` and `?`. |
| `journal.js` | Two-page rendering. Evidence: index on the left, the entry on the right (the pin button now sits below the entry, with no "← index" button). Statements: speaker index with portraits on the left, that speaker's statements on the right. Leads: the list on the left. The right page shows a "Case ledger" of plain counts (evidence, unread, statements, open leads) when nothing is open. Compare: page A and page B, each with a `<select>` picker when empty, plus "⇄ Swap pages" and a readout ("Both pages name …" only when the two pages share a listed person). Keys: `J` closes, `1–4` switch while open. Inputs and modifier keys are ignored. |
| `journal.css` | Rewritten: paper tokens and inline SVG grain, spine gradient, page stack shadow, Instrument Serif titles, Source Serif 19/29 body, Plex Mono labels, the taped archival portrait, ribbons tucked under the fore-edge, the <900 px tab strip, the <760 px single column, reduced motion and high contrast. The leftover `.masthead` and `.vessel-tools` rules are gone. |
| `case.js` | Suspects render as portrait cards (`label.suspect-card` > photo + plate with a visible radio, name and role). **Bug fix:** `observation` pointed at `.observation`, which Phase 2 removed, so returning from an ending or replacing a case would throw. It now points at `#observation .caption-actions`. |
| `case.css` | Rewritten: the record spread (ruled left page, spine at the 1 : 1.25 split), cards with the "Named" stamp, the `#decision` paper card, and `#ending` as a paper card on a dark maritime ink gradient. Removes the dead `#game-menu` rules. |
| `map.js` | Header: eyebrow "RV Meridian · General arrangement", "Ship Map", a legend, and ✕ `M` (name "Close ship map"). A foot note. `M` now also closes the map, but only while it is the only open dialog. |
| `map.css` | Dark brass frame, chart sheet with a double rule, width `min(1140px, 94vw, (90dvh − 138px) · 16/9 + 40px)` so the whole chart fits at 1280×720. Same backdrop as the Journal. Chart markers are unchanged. |
| `player.js` | Its own `M` handler now skips events already handled. Without this, it re-opened the map right after `map.js` closed it. |
| `hud.js` | `?` (explore only, no dialog, not typing) opens `#options` and focuses Controls & help. `#case-file` is added to the dialogs that pause the stage. |
| `scene.css` | Focus offset for the help title (1 rule). |
| `stage.js` | **Bug fix (pre-existing, outside the Phase 3 file list):** a `ResizeObserver` resize clears the WebGL buffer, and with reduced motion (or while paused) nothing redrew it, so the room stayed black after loading. `syncSize()` now redraws one still frame when no animation loop is running. This showed up as a black backdrop behind the Journal in the reduced-motion captures. |
| `sketches/` | Deleted (`index.html`, `claude.html`, `codex.html`, `gemini.html`). These files were untracked, so the deletion is final. The `32{a,b,c}` prompt logs are kept. |
| `tests/test_frontend_hud.py` | 5 new tests (7 cases): offline markup contract (book pages, ribbons with 1–4, a unique `[data-section]` for each section, record pages, help, no sketches, no `https://` in the Phase 3 files); Journal book geometry + pause + `1–4` + `J`/`Esc` + EV-00 portrait; Compare pickers and swap; `?` help vs typing; no overflow in explore/journal/map/record at 1440×900, 1280×720 and 1920×1080 with 0 errors and 0 external requests. |

## Tests

- `uv run pytest -q` → **178 passed, 35 skipped** (the skips are browser tests without Playwright).
- `uv run --with playwright pytest -q` (Chrome, ANGLE Metal) → **213 passed**.
  - The first full run had 1 failure: `test_two_tabs_double_open_one_entry`. `.book-spread` carried a `data-section` attribute, so `[data-section=evidence]` matched two elements. It was renamed to `data-view`, the markup test now guards this, and the rerun is green.

## Screenshots (all inspected by eye, Chrome ANGLE Metal, reduced motion, seeded mid-game save)

- `33c-phase3-journal-1440.png`: the open book. The left page holds the index with source icons, "New" and brass-dot "Unread" marks; the current entry is highlighted. The right page shows Elena's warning (`EV-00`) with her taped archival portrait, Observed, Questions and "Add to comparison". The four ribbons sit on the fore-edge.
- `33c-phase3-compare-1440.png`: page A is Elena's warning (with the portrait), page B is Olivia's preliminary observations. It shows Swap and the readout, and the ribbon reads `Compare (2/2)`.
- `33c-phase3-map-1440.png`: the 3-deck chart in its brass frame over the blurred Mess Hall, with the legend, ✕ `M`, "You are here" and the six portrait pins.
- `33c-phase3-case-file-1440.png`: the Captain's record on the bridge. The left page lists evidence, statements and leads, with links into the Journal. The right page has six portrait cards, 3 × 2, and no card is selected (so the evidence does not suggest an answer).
- `33c-phase3-journal-1280.png`: the same spread at 1280×720. Nothing is clipped and the ribbons stay inside the viewport.

## Deviations and open questions

1. **Statements are grouped by speaker.** The left page indexes speakers and the right page shows one speaker's statements, with the first speaker selected by default. The spec only said "index left, entry right".
2. **"Case ledger"** (plain counts) is my addition for an empty right page. It is not a readiness meter and shows nothing the HUD doesn't already show. Remove it if it feels like scoring.
3. **The Compare readout** names only people listed on both pages, by exact text match, and says nothing when there is no match. It never says "no overlap", because names may be spelled differently between entries.
4. **The Captain's record pauses the stage** as well. The spec lists Journal, Map and Menu; the task asked for the record to sit "over the same paused backdrop".
5. **The `stage.js` fix** is outside the Phase 3 file list. It is small and affects every reduced-motion player, so please review it.
6. **The `#ending` full-bleed illustration** still waits for the P1 art. For now the ending is a paper card on an ink gradient.

## Proposed next steps

1. Review and commit Phase 3, then open the `feature/visuals-hud-porthole` → `dev` PR (3 phases, one review).
2. Decide on (1)–(3) above, especially whether to keep the ledger and the readout.
3. Add the full-bleed ending illustration when it lands, and record an FPS figure with the Journal open (paused) and closed at 1440×900.
