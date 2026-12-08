# 33A · Porthole & Margin, Phase 1: full-bleed WebGL stage, fonts, floating glass HUD

Branch `feature/visuals-hud-porthole`, 2026-12-08. Spec: `docs/status/ui-concept-proposal.md` §4.1–§4.9, decisions §6 (all 7 approved).

## Result

The live SHARP-baked Three.js stage now fills the viewport (`.scene.eye-level-room` = `100vw × min(100dvh, 63vw)`). Its renderer, shaders, portholes, Bridge windows, lightning, `px` fixture lights and device animations are unchanged. Only the camera FOV and the render-loop control changed. A floating glass HUD sits over the art.

| Check | 1440×900 | 1280×720 | 1920×1080 |
|---|---|---|---|
| Canvas size = viewport | 1440×900 ✓ | 1280×720 ✓ | 1920×1080 ✓ |
| Horizontal painting coverage | 83 % (same as 16:9) | 83 % | 83 % |
| Screen showing painting at rest | ≈ 89 % (≈ 51 px ink overscan band per edge, faded) | ≈ 99 % | ≈ 99 % |
| HUD surfaces over the stage (pill, roster, dock, note card, exit chip; measured in Mess Hall) | 4.3 % | 5.9 % | 2.7 % |
| HUD overflow / HUD-on-HUD overlap | 0 / 0 | 0 / 0 | 0 / 0 |
| Hotspot markers or pins covered by HUD (`elementFromPoint`, 3 rooms) | 0 | 0 | 0 |
| Console errors / external requests | 0 / 0 | 0 / 0 | 0 / 0 |
| `requestAnimationFrame` calls/s: explore → Menu open → closed | 60 → **0** → 60 | covered by test | n/a |
| `requestAnimationFrame` calls/s with Journal open | **0** | n/a | n/a |

Fonts are served locally: Instrument Serif, Source Serif 4 and IBM Plex Mono 600 were all loaded, and no external requests were made.

## What changed

| File | Change |
|---|---|
| `frontend/static/stage.js` | **Safe-width camera.** `fovForAspect()` derives vertical FOV from the 16:9 horizontal coverage, capped at `MAX_OVERSCAN = 1.12` (≤ 6 % per edge); it is applied in `syncSize()`. **`pause()` / `resume()`** on the stage handle stop and restart the rAF loop (the canvas keeps its last frame; lightning is ignored while paused). "Behind you" exit chips are clustered at the centre (`MAX_EXIT_SPREAD`). No room IDs. |
| `frontend/static/scene.js` | `setStagePaused()` export (it is also applied to a stage that attaches while a modal is open) and three deck ticks in the room pill. |
| `frontend/static/hud.js` (new) | Options drawer (opened by `#menu-open`, or by `Esc` when no dialog is open; focus returns to the opener). Marker style `Subtle/Always/Hover-only` and text size `M/L` (`--ui-scale`), both kept in `localStorage`. Sound switch that mirrors `#sound-toggle`. Fullscreen. Session-info line. A `#turn` → Journal-header mirror. The room pill opens the map. Hold `Space` to reveal markers. Stage pause while `#journal`, `#ship-map-dialog` or `#options` is open. Journal badge pulses once. Arrival title card that settles into the pill (skipped under reduced motion). UI only, so the engine is never called. |
| `frontend/static/index.html` | `.masthead`, `.location-bar`, `.workspace`, `.legend` and `#game-menu` are removed. Added `header.hud.hud-top`: a room pill (`#deck`, ticks, `#room`), a roster (`#present`/`#people`) and `nav.hud-dock` (`#ship-map-open` M, `.journal-open` J, `#menu-open` Esc). Also added a title card, `aside#observation.observation`, the `#temporary-notice` toast, and `<dialog id="options" class="drawer">` holding `#turn`, `#new-game`, the legend and the key help. |
| `frontend/static/scene.css` | `@font-face` rules and tokens (§4.6), `.game` set to fixed/inset 0, the full-bleed vs 16:9 letterbox split, overscan-aware ink scrims (`--overscan`), glass pill/roster/dock/tooltips/badge, the exit-strip chips (`↶ Name`) inside the frame, breathing markers, the note card, the drawer, `prefers-contrast` and reduced-motion handling. |
| `frontend/static/audio.js` | `#sound-toggle` is now a glyph button (`aria-label="Sound"`, `aria-pressed`) mounted into `.hud-dock`, with a fixed-position fallback if no dock exists. |
| `frontend/static/case.js` | *Outside the listed files, needed:* it referenced the removed `.masthead` and `#game-menu`, which would throw. It now closes `#options` instead. |
| `frontend/static/journal.js` | *Outside the listed files, needed:* dock openers with `.opener-label` get `data-count` (CSS badge) instead of a `textContent` rewrite that would erase the glyph. The dialogue-header opener is unchanged ("Journal · 1"). |
| `frontend/static/dialogue.css` | Three obsolete rules removed (`.workspace`, `.legend`/`aside`, and the scene-squeeze height that would shrink the full-bleed stage while talking). |
| `frontend/static/vendor/fonts/` | 5 Latin `.woff2` files (≈ 125 KB) + `OFL-*.txt` + `README.md` with versions and SHA-256 hashes. |
| `tests/test_frontend_journal_tabs.py` | `.masthead .journal-open` → `.hud-dock .journal-open` (2 lines). |
| `tests/test_frontend_hud.py` (new) | Offline: fonts are vendored, licensed and ≤ 300 KB, with no `http(s)://` in `index.html`, `scene.css` or `hud.js`; the HUD markup keeps the §4.8 contract. Browser (1440×900 and 1280×720): the canvas equals the viewport, the exit chip is inside the bottom strip, the HUD stays on screen, `#sound-toggle` is in the dock, the roster is visible, `Esc` opens the Menu with rAF at 0 and `Esc` resumes it, with 0 errors and 0 external requests. |

`frontend/static/sketches/` was not touched.

## Tests

- `uv run pytest -q` → **176 passed, 24 skipped** (the skips are browser tests without Playwright).
- `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_journal_tabs.py tests/test_frontend_accusation.py -q` (Chrome, ANGLE Metal) → **44 passed**. The baseline before the change was also 44 passed.
- `uv run --with playwright pytest tests/test_frontend_hud.py -q` → **4 passed**.
- Bug found and fixed along the way: `test_reduced_motion_freezes_camera_and_waves` was flaky (2 of 4 runs failed) because the canvas-region screenshot now includes HUD-level marker transitions. Hotspot marker and HUD transitions are now off under `prefers-reduced-motion`. It passed 4 of 4 runs afterwards, and the full suite passed.

## Screenshots (all inspected by eye)

`33a-phase1-mess-hall-1440.png`, `33a-phase1-corridor-1440.png`, `33a-phase1-options-1440.png` and `33a-phase1-mess-hall-1280.png` are the required set. Extras: `…-mess-hall-1920.png`, `…-title-card-1440.png`, `…-inspect-1440.png`, `…-dialogue-1440.png`, `…-journal-1440.png` and `…-map-1440.png`.

- The stage is live and full-bleed. The porthole storm waves are visible, and in the Main corridor both edge doors and every door marker are on screen. The 16:10 overscan fades into ink instead of a hard edge.
- At both 1440×900 and 1280×720 nothing in the HUD overlaps: pill and roster top-left, dock top-right, note card under the dock, exit chip bottom-centre.
- The Menu drawer is over a blurred, paused stage. Text size L fits at 1280×720 (the drawer scrolls).
- The 2D fallback (WebGL refused) shows a centred 16:9 letterbox with 45 px bars at 1440×900, and the percentage boxes stay aligned.

## Deviations and open questions (please decide)

1. **Observation card is top-right (a "margin note"), not bottom-centre or bottom-right.** Hotspot markers sit at 73–85 % height in several rooms (for example `engineering_workbench` at 83/84 %, `cabin_desk_elena` at 21/85 %, and the Sarah and Olivia pins at about 75 %). A bottom card covered them and broke `test_all_unlocked_3d_rooms_mount_and_hit_test`. The band at x > 70 %, y < 33 % holds no marker in any of the 12 rooms. Phase 2's dismissable bottom caption will need the same hit-test care.
2. **At 16:10 the painting fills ≈ 89 % of the screen, not 95 %+.** This follows from the approved safe-width camera: horizontal coverage stays at 83 % and the camera reveals about 5.6 % per edge beyond the painting, which the scrims fade to ink. At 16:9 it is ≈ 99 %. The trade-off can be tuned with `SAFE_ASPECT` / `MAX_OVERSCAN` in `stage.js` (less overscan means a little less width).
3. **`#temporary-notice` is a top-centre toast**, not hidden inside the drawer, so players still see it. The drawer shows a session-info line ("saved in this browser" / "saving is off" / "lasts until this server stops").
4. **Global font tokens.** `--serif` and `--mono` now resolve to Source Serif 4 and IBM Plex Mono, so the Journal, dialogue, case file and map pick up the new reading and label faces. Their layouts are unchanged.
5. **HUD header sits outside `<main id="investigation">`** (§4.5 put it inside). This keeps Sound and Menu reachable on the ending screen; pill, roster, Map and Journal hide there.
6. **Scope left for later phases:** `Space` reveals markers but not nameplates (Phase 2). There is no `?` shortcut yet (Phase 2/3). The dialogue is still the bottom panel over the full-bleed stage, and the stage stays live while talking (Phase 2 rail). The `.masthead` leftovers in `journal.css` are harmless (Phase 3 cleanup).
7. `course/` is excluded in this checkout (`.git/info/exclude`), so this evidence folder is local and untracked, like folders 14–31.

## Proposed next steps

1. Phase 2a: bottom caption card (object-name eyebrow, ✕/Esc dismiss, amber error state) with a hit-test-safe placement rule, then retire the margin note.
2. Phase 2b: hotspot polish (verb nameplates, `Space` nameplate reveal with collision nudge, verb cursors, safe-rect tooltip clamp) and the dialogue rail.
3. Run an FPS capture at 1440×900 with the drawer open versus closed to confirm the `backdrop-filter` cost on integrated GPUs (the rAF pause already removes stage work).
