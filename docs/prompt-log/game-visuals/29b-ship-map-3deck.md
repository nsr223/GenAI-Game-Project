# Task 29B: P0 3-Deck Interactive Ship Map of RV Meridian (Art + Standalone Map Module)

## Goal
Create the missing **MVP 3-Deck Ship Map** (`docs/world_bible.md` §2.2, `docs/summaries/visuals-audio.md`) — an ink-and-wash cutaway schematic of the *RV Meridian* paired with a clean, self-contained ES module (`frontend/static/map.js` + `frontend/static/map.css`) that can both:
1. Replace the placeholder teal CSS box grid whenever the player stands in a traversal node (`main_corridor`, `lower_corridor`, `upper_stairs`, `lower_stairs`), AND
2. Open as a **"Ship Map [M]"** dialog from any room on the ship so the player always has clear spatial orientation across all 3 decks.

## Strict Scope (Parallel Worker — Disjoint File Ownership)
- **You may create/edit ONLY:**
  - `prompts/assets/map/v1.md` and `prompts/assets/map/v1.webp` (plus `v2.{md,webp}` ONLY if visual review requires 1 logged retry)
  - `frontend/static/art/map/ship_map.webp` (`1600×900` or `2048×1152` 16:9 WebP)
  - `frontend/static/map.js`
  - `frontend/static/map.css`
  - `course/evidence/29-ui-and-map/29b-map-report.md` and `course/evidence/29-ui-and-map/29b-map-overlay.png`
  - Scratch files under `/tmp/build-29b/`
- **NEVER edit** `frontend/static/index.html`, `frontend/static/player.js`, `frontend/static/scene.js`, `frontend/static/scene.css`, `frontend/static/stage.js`, `frontend/scenes.json`, `frontend/static/rooms/`, `prompts/assets/CHANGELOG.md`, `docs/prompt-log/game-visuals.md`, or `tests/`. (The coordinator integrates `map.js`/`map.css` into `index.html`, `player.js`, and `scene.js` right after 29A & 29B settle.)

## Context to Read First
- `docs/world_bible.md` §2.1–2.3 (exact 3 decks, room connections, `lab_internal_door`, cabins)
- `data/locations.yaml` (exact location IDs, `display_name`, `deck`, `kind`, `connects_to`, `mvp`)
- `prompts/assets/style/swatch/v1.webp` and `prompts/assets/style/ship-kit.md` (match the ink-and-wash hand!)
- `frontend/static/scene.css` (palette reference: maritime slate `#111c21`, parchment `#f3efe2`, brass `#bc9058`, ink `#183337`)
- Key `OPENAI_API_KEY` is in `.env` (never print secret values).

## Step 1: Paint the 3-Deck *RV Meridian* Cutaway Schematic (`2048 × 1152`, 16:9)
- First render a crisp **PIL layout guide** (`/tmp/build-29b/map_guide.png`, `2048 × 1152`, 16:9) drawing the clean side-profile silhouette of the contemporary North Atlantic research vessel *RV Meridian* in dark stormy seas with **3 clearly separated horizontal deck tiers** (so every room compartment sits at exact known percentage coordinates `(x%, y%)`!):
  - **Deck 03 — Command (top tier, ~y 14%–32%):**
    - `bridge` (compact wheelhouse with raked forward windows facing left/bow)
    - `upper_stairs` (stairwell linking Deck 03 down to Deck 02 `main_corridor`)
  - **Deck 02 — Main Research & Living (middle tier, ~y 38%–62%):**
    - `main_corridor` (central horizontal spine running across Deck 02!)
    - Compartments along Deck 02 (clearly separated bays, left to right): `wet_lab`, `dry_lab` (adjacent to `wet_lab` with visible internal doorway!), `mess_hall`, `medical_bay`, `crew_quarters` (leading to sleeping rooms / cabins), `editing_room`
    - `lower_stairs` (stairwell linking Deck 02 `main_corridor` down to Deck 01 `lower_corridor`)
  - **Deck 01 — Engineering & Working Deck (bottom tier, ~y 68%–88%):**
    - `lower_corridor` (central engineering passage)
    - Compartments: `engineering_workshop`, `engine_room`, `equipment_storage`, and open stern `aft_work_deck` (facing right/stern with stormy sea spray!)
- Generate the finished painting via direct `POST https://api.openai.com/v1/images/edits` (pre-approved: use a scratch Python `httpx` or `curl` runner under `/tmp/build-29b/` with `model="gpt-image-2.6-sunburst"`, `size="2048x1152"` — if API requires `1536x1024` or `2048x960`, check valid 16:9 / wide sizes and resize cleanly to `1600×900` 16:9 — `quality="high"`, Image 1 = PIL cutaway guide, Image 2 = `prompts/assets/style/swatch/v1.webp`).
- **Style & Canon Rules (MANDATORY):**
  - Same **fine irregular carbon-ink contours, selective hatching, and translucent watercolour washes on pale cold-pressed parchment/architectural-blueprint paper** as the rooms and portraits (`swatch/v1.webp`).
  - Subtle dark-indigo stormy sea around the hull waterline, warm amber glow inside Mess Hall & Crew Quarters, cool blue-slate in Bridge/Labs/Workshop — each bay subtly hints at its character!
  - **ZERO writing, ZERO room labels, ZERO deck numbers, ZERO legible text or digits anywhere in the painting!** (All crisp readable room names, deck headers, lock icons, "You are here" marker, and suspect badges are rendered cleanly in HTML/CSS on top!)
  - Visually inspect the generated schematic via `read_file`! At most 1 logged retry (`v2`) if any compartment layout drifts or text leaks in.
  - Save full-res master to `prompts/assets/map/v1.webp` and optimized runtime `1600×900` WebP (`quality=88, method=6`, `< 450 KB`) to `frontend/static/art/map/ship_map.webp`.

## Step 2: Build Self-Contained `frontend/static/map.js` & `frontend/static/map.css`
Measure the exact `(x%, y%)` center of every room/corridor/stair bay on `ship_map.webp`, draw `course/evidence/29-ui-and-map/29b-map-overlay.png` with every node pin labeled, and inspect it visually with `read_file`!

Export a clean, zero-dependency ES module API in `frontend/static/map.js`:
1. **`TRAVERSAL_ROOMS = new Set(["main_corridor", "lower_corridor", "upper_stairs", "lower_stairs"])`** — exported constant so `scene.js` knows which locations use the embedded ship-map traversal view instead of placeholder boxes.
2. **`SHIP_MAP_NODES`** — exact `{ [locationId]: { x, y, deck, label } }` percentages calibrated to `ship_map.webp`, covering all locations in `data/locations.yaml` (group `cabin_*` cleanly at/near `crew_quarters` when in cabin view, with an explicit `crew_quarters` node).
3. **`renderTraversalMap(container, view, onMove)`**:
   - Renders the interactive 16:9 *RV Meridian* cutaway map directly inside `container` (`#hotspots` / `.scene` overlay) when the player is in a traversal node (`main_corridor`, `lower_corridor`, `upper_stairs`, `lower_stairs`).
   - Shows:
     - Background `<img class="ship-map-img" src="/static/art/map/ship_map.webp" alt="RV Meridian three-deck cutaway schematic">`
     - Deck labels (`Deck 03 · Command`, `Deck 02 · Main`, `Deck 01 · Lower`)
     - Subtle SVG connection lines highlighting valid routes from `view.location.id`
     - **"You are here"** warm brass pulsing beacon on `view.location.id` (static under `prefers-reduced-motion`)
     - Clickable `<button type="button" class="hotspot move ...">` (keeping `button[data-target="<id>"]` & `class="hotspot move"` + `locked` class for inaccessible exits so ALL existing Playwright tests like `move(page, "mess_hall")` and `move(page, "upper_stairs")` work **100% seamlessly**!) positioned cleanly at each connected destination's exact ship bay!
     - Subtle non-interactive muted context pins for non-adjacent rooms so the player sees the whole vessel layout at a glance.
4. **`createShipMapDialog({ onMove })`**:
   - Creates/manages a clean `<dialog id="ship-map-dialog">` modal (opened by a header button or `[M]` shortcut) with an `update(view)` method showing the full 3-deck schematic, current room beacon, all known suspect station badges (using `/static/art/characters/<id>.webp` mini circles, spoiler-free: Sarah on Bridge, Olivia in Medical Bay, Thomas in Mess Hall, Maya in Dry Lab, Lucas in Editing Room, Daniel in Workshop), and clickable direct exits when adjacent (or clear non-clickable labels when on another deck, respecting `World §2.3` movement rule — never allowing teleportation!).
   - Clean keyboard support (`Escape` closes, `:focus-visible` brass outline, full ARIA labels).

## Step 3: Write Report (`< 300` words)
Save `course/evidence/29-ui-and-map/29b-map-report.md` with API call count/cost, `ship_map.webp` dimensions/KB, verified node coordinates, and exact 5-line integration snippets for the coordinator (`index.html`, `scene.js`, `player.js`).

Placement: this machine (local).
