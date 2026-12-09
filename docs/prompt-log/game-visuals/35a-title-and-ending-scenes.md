# Task 35A — Title / Opening Screen & Full-Bleed Ending Illustrations (`codex`, `gpt-6.2-sol`, `medium`)

## Goal
Paint three wide ink-and-wash exterior *RV Meridian* scenes (`title_storm`, `ending_dawn`, `ending_storm`) matching `prompts/assets/style/swatch/v1.webp`, and wire a cinematic **Title / Opening Screen** (`#title-screen`) plus **Full-Bleed Illustrated Endings** (`#ending`) into the *Porthole & Margin* frontend on branch `feature/visuals-title-evidence`!

**STRICT DISJOINT FILE RULE (35B runs in parallel!):**
- Touch ONLY: `prompts/assets/scenes/*`, `frontend/static/art/scenes/*`, `frontend/static/{index.html,case.css,case.js,scene.css,hud.js,player.js,audio.js}`, `tests/test_frontend_{stage,hud,accusation,journal_tabs}.py`, and `course/evidence/35-title-and-evidence/35a-*`.
- Do NOT touch `frontend/static/journal.js`, `frontend/static/journal.css`, `frontend/static/art/evidence/*`, or `prompts/assets/evidence/*`.

## Part 1 — Three Wide Ink-and-Wash Ship Exterior Paintings (`gpt-image-2.6-sunburst`)
Read `OPENAI_API_KEY` from `.env` (never print secrets). Call `POST https://api.openai.com/v1/images/edits` directly via scratch Python `httpx` under `/tmp/build-35a/` with `model="gpt-image-2.6-sunburst"`, `size="2048x1152"`, `quality="high"`, passing a clean PIL composition guide + `prompts/assets/style/swatch/v1.webp` as Image 2 (just like `prompts/assets/map/v2.md`!).
- Save every prompt & lossless master to `prompts/assets/scenes/{title_storm,ending_dawn,ending_storm}/v1.{md,webp}` (log `v2` if any image needs a retry).
- Export optimized runtime WebPs (`1600×900`, quality ~85, `< 400 KB` each) to `frontend/static/art/scenes/{title_storm,ending_dawn,ending_storm}.webp`.
- **ZERO baked text, ZERO ship-name lettering on the hull, ZERO people, ZERO spoilers in all 3 paintings!**
- Style: matches `swatch/v1.webp` — hand-drawn carbon-ink linework over atmospheric watercolour washes, modern compact oceanographic research vessel *RV Meridian* (matching the silhouette of our 3-deck vessel: forward raked 4-window bridge superstructure, research/living main deck with glowing brass portholes, stern A-frame crane on the aft work deck):
  1. **`title_storm.webp`:** Dramatic three-quarter exterior view of *RV Meridian* pitching through dark slate-indigo North Atlantic winter storm swells at night/pre-dawn; diagonal rain squalls and wind-torn whitecaps; cool steel-blue light glowing inside the forward Bridge windows and warm amber light glowing from Deck 02 portholes; darker quiet upper-left/left-center sky & sea space where the crisp title typography will sit cleanly.
  2. **`ending_dawn.webp`:** The North Atlantic gale breaking into cold pale gold-and-slate winter morning light; softer rolling dark sea with a bright pale horizon band breaking through clearing clouds behind *RV Meridian* steaming steadily eastward; hopeful, solemn, restrained mood (for a substantiated/solved accusation).
  3. **`ending_storm.webp`:** Heavy grey-indigo North Atlantic squall and thick sea fog swallowing *RV Meridian* in the distance, dim solitary stern/bridge lamps fading into storm mist; quiet, unresolved, haunting mood (for an unsubstantiated/wrong accusation).

## Part 2 — Cinematic Title / Opening Screen (`#title-screen`)
Wire a crisp, unobtrusive **Title / Opening Screen** into `index.html`, `scene.css`, `hud.js`, `player.js`, and `audio.js`:
- **When it appears:**
  - Automatically on a **fresh new session** (`turn === 0` / no prior saved game in `localStorage`, once per browser tab — track dismissed state in `sessionStorage` so refreshing mid-game or loading a seeded/resumed save `turn > 0` skips straight into the room without interrupting!).
  - Also accessible anytime via a button in `#options` Menu (`Title screen` or on `New investigation`? Keep `New investigation` starting straight into `Your cabin` as existing tests expect, and add a clean `Title screen` option in `#options` if desired — check `test_frontend_accusation.py` & `test_frontend_saves.py` so `New investigation` still starts directly in `Your cabin`!).
- **Visual design (matching *Porthole & Margin* craft):**
  - Full-bleed `position: fixed; inset: 0; z-index: 340` dark maritime layer showing `/static/art/scenes/title_storm.webp` (`object-fit: cover`) with a subtle editorial dark-ink left/bottom gradient scrim (`linear-gradient(100deg, rgb(10 18 22 / .86) 0%, rgb(10 18 22 / .55) 45%, rgb(10 18 22 / .25) 100%)`).
  - Left-aligned editorial block:
    - Eyebrow (`IBM Plex Mono`, brass): `RV MERIDIAN · 53°N, 16°W · MID-DECEMBER`
    - Display title (`Instrument Serif`, `clamp(48px, 6vw, 76px)`): `Beneath the Surface`
    - Short spoiler-free premise (2 crisp lines in `Source Serif 4`, warm `#efe7d6`): *"Dr. Elena Fischer was found dead in the wet laboratory before dawn. Seven others are aboard, and the North Atlantic gale will not break for hours."*
    - Primary brass-framed CTA button `#title-begin`: **`Begin investigation`** (warm brass border, focus-visible ring, smooth `280 ms` fade-out on click — instant under `prefers-reduced-motion`).
    - Compact **Sound** toggle button right beside it (syncs with `#sound-toggle`; clicking `#title-begin` also unlocks audio cleanly so `title_theme` plays seamlessly!).
  - **Pause 3D WebGL stage while `#title-screen` is visible** via `setStagePaused(true)` and resume cleanly when dismissed!
  - **Hide `.hud` top bar while `#title-screen` is visible** (`body[data-layer="title"]` or `#title-screen:not([hidden])`) so the title art is 100% pure & uncluttered!

## Part 3 — Full-Bleed Illustrated `#ending` Screen
Upgrade `#ending` in `index.html`, `case.css`, and `case.js`:
- Render `#ending` over a full-bleed background illustration (`<img id="ending-art" class="ending-art" alt="">` or CSS background layer) that switches cleanly based on `outcome`:
  - `outcome === "substantiated"` → `/static/art/scenes/ending_dawn.webp`
  - any other outcome → `/static/art/scenes/ending_storm.webp`
- Apply a soft dark-ink vignette overlay (`rgb(10 18 22 / .52)`) over the illustration so the centered tactile warm-parchment resolution card (`#ending .ending-card`) reads with crystal contrast while the *RV Meridian* dawn/storm painting shines around it!
- Keep ALL existing `#ending` DOM IDs (`#ending`, `#ending-title`, `#ending-body`, `#ending-new`, `dataset.outcome`) and `audio.js` ending music hooks 100% intact!

## Part 4 — Test Compatibility & Verification (MANDATORY)
- Because fresh sessions now open on `#title-screen`, update the fresh-launch browser test helpers cleanly in `tests/test_frontend_stage.py`, `tests/test_frontend_hud.py`, `tests/test_frontend_accusation.py`, and `tests/test_frontend_journal_tabs.py` (e.g., dismiss `#title-begin` if `#title-screen` is visible after `page.goto(...)`) — do NOT hack app code with `navigator.webdriver`!
- Add dedicated browser + offline tests in `tests/test_frontend_hud.py` verifying:
  - All 3 scene WebPs exist (`< 450 KB` each) and load with `naturalWidth > 0`.
  - `#title-screen` renders full-bleed on a fresh session, pauses 3D stage rAF (`0`), dismisses smoothly on clicking `#title-begin`, resumes 3D stage (`> 0`), and does NOT reappear when resuming a saved `turn > 0` session.
  - `#ending` displays `ending_dawn.webp` on `substantiated` and `ending_storm.webp` on unsubstantiated outcome, with zero overflow at `1440×900` and `1280×720`.
- Run BOTH `uv run pytest -q` AND `uv run --with playwright pytest tests/test_frontend_stage.py tests/test_frontend_hud.py tests/test_frontend_accusation.py tests/test_frontend_journal_tabs.py -q` (Chrome ANGLE Metal) — 100% pass, `0` console errors, `0` external requests!
- Capture and **visually inspect by eye** 4 live screenshots in `course/evidence/35-title-and-evidence/`:
  - `35a-title-1440.png`, `35a-title-1280.png`, `35a-ending-dawn-1440.png`, `35a-ending-storm-1440.png`
- Write concise report to `course/evidence/35-title-and-evidence/35a-title-ending-report.md` (with API cost, image sizes, test counts). Do NOT commit yet.
