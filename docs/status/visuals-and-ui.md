# Status & Backlog: Visuals, 3D Stage & Frontend UI

> Snapshot from 2026-12-02, based on `feature/visuals-3d-stage` (PR #8).
> Follows the team convention in `docs/status/story-and-dialogue.md` and `docs/status/investigation-split.md` (the repository currently has 0 GitHub issues/projects, so visual tasks live here alongside the story/investigation status docs).
> **Canon authority:** `docs/world_bible.md` §7, `docs/summaries/visuals-audio.md`, `prompts/assets/style/ship-kit.md`. Never put spoilers in player-facing art, labels, or UI.

---

## 1. What is done (PR #8)

- **60 FPS SHARP-baked 3D mesh stage** (`frontend/static/stage.js`, `tools/build_room_3d.py`, offline Three.js `0.180.0`): all 9 playable rooms live (`cabin_player`, `crew_quarters`, `mess_hall`, `medical_bay`, `bridge`, `wet_lab`, `dry_lab`, `editing_room`, `engineering_workshop`), each `0.97–1.24 MB`, `0` console errors, `0` external requests, clean 2D fallback (`frontend/scenes.json`), 27 passing Playwright WebGL tests.
- **Shared *RV Meridian* architectural kit** (`prompts/assets/style/ship-kit.md`) applied across Mess Hall `v10`, Medical Bay `v1`, Bridge `v4`, Workshop `v2`, Wet Lab `v2`, Dry Lab `v3`, and Editing Room `v2`.
- **All 6 living suspect dialogue portraits** (`480×525` RGBA WebP in `frontend/static/art/characters/`): Thomas, Sarah, plus finished `v2` portraits for Maya, Daniel (empty hands), Olivia (no red cross/stethoscope), and Lucas (fingertips inside frame).
- **Documented prompt trail:** Entries 14–28 in `docs/prompt-log/game-visuals.md` and `prompts/assets/CHANGELOG.md`.

---

## 2. MVP Visual Assets Backlog (Ordered by Player & Demo Impact)

| Priority | Task | Scope / Target Files | Canon / Design Notes | Status |
|---|---|---|---|---|
| **P0** | **First-Person 3D Corridors & Stairwells + `Ship Map [M]` Modal** | `frontend/static/rooms/{main_corridor,lower_corridor,upper_stairs,lower_stairs}/`, `frontend/static/art/map/ship_map.webp`, `map.js`/`map.css`, `rooms.json`, `scenes.json` | 100% first-person 3D ship traversal across all 14 MVP rooms, corridors, and stairwells (`840–908 KB` WebGL bundles, 16 clickable 3D corridor/stair exits, live storm porthole in `upper_stairs`). World §2.2 3-deck cutaway schematic opens on demand via `Ship Map [M]` masthead dialog with all 6 suspect badges. | **Done** (`feature/visuals-ui-and-map`) |
| **P0** | **Elena's Cabin (`cabin_elena`) 3D Room** | `prompts/assets/rooms/cabin_elena/v1.{md,webp}`, `frontend/static/rooms/cabin_elena/`, `rooms.json`, `scenes.json` | Marked `mvp: true` in `data/locations.yaml` and holds `EV-17` (`cabin_desk_elena` + `cabin_storage_elena`). Built over 40 mm 3D guide in `ship-kit.md` grammar (`1.075 MB` bundle, inner-bezel back-wall porthole, `"px"` desk lamp). | **Done** (`feature/visuals-ui-and-map`) |
| **P1** | **Key Evidence Inspection Plates (6 core clues)** | `frontend/static/art/evidence/{ev_09,ev_11,ev_13,ev_16,ev_17,ev_18}.webp`, wired into Journal detail & Compare spreads (`journal.js`, `journal.css`) | Taped ink-and-wash archival plates for **`EV-18`** (corridor viewing-panel still showing Maya talking to someone out of frame, Elena not visible), **`EV-13/14`** (2 kg cylindrical stainless reference mass, spoiler-free), **`EV-17`** (Elena's preserved notebook plots), **`EV-16`** (draft transfer dossier), **`EV-09`** (apparatus retry log strip), and **`EV-11`** (clean non-gore hinged-cover vs. compact-impact schematic). | **Done** (`feature/visuals-title-evidence`) |
| **P1** | **Dr. Elena Fischer Portrait** | `prompts/assets/characters/elena_fischer/v2.{md,webp}`, `frontend/static/art/characters/elena_fischer.webp` | Listed in `docs/summaries/visuals-audio.md` for the opening briefing and Journal (`EV-00`). `480×525` RGBA WebP matching the 6 suspects, wired as a framed archival card in Journal `EV-00`. | **Done** (`feature/visuals-ui-and-map`) |
| **P1** | **Title / Opening & Ending Illustrations** | `frontend/static/art/scenes/{title_storm,ending_dawn,ending_storm}.webp`, `index.html`, `case.{css,js}`, `scene.css`, `hud.js`, `player.js`, `audio.js` | Wide exterior ink-and-wash painting of *RV Meridian* pitching in a dark North Atlantic gale (`title_storm.webp`) for the fresh-session `#title-screen` (paired with `title_theme`), plus full-bleed `ending_dawn.webp` (substantiated) and `ending_storm.webp` (inconclusive/wrong) behind the `#ending` parchment record card. | **Done** (`feature/visuals-title-evidence`) |
| **P2** | **Journal Source-Type Icons** | Inline SVG ink icons (`journal.css` / `journal.js`) | 8 minimal carbon-ink icons matching `data/evidence.yaml` `source_type` values (`document`, `machine_log`, `testimony`, `analysis`, `physical`, `recording`, `statement`, `memory`) for instant visual scanning. | **Done** (`feature/visuals-ui-and-map`) |
| **P3** | **Wet Lab Crime-Scene Variant (TBD-gated)** | Optional overlay/state once `wet_lab_secured` / barrier-tape canon is finalized | Canon says default art omits the body; barrier tape around the apparatus area can be added cleanly as a state-driven layer if the team decides to show it post-authorization. | Blocked on TBD |

---

## 3. Deep Visual & UI Improvement Analysis (What Can Be Nicer)

Grounded in `frontend/static/{index.html,scene.css,dialogue.css,journal.css,case.css,stage.js}` and live walkthrough review:

### A. Visual Cohesion & Page Atmosphere (High Impact, Low Effort — CSS/HTML Only)
1. **Resolve the "bright beige webpage vs. dark stormy ship" contrast clash (`scene.css`):**
   - Currently `--paper: #f5f3eb` fills ~45% of the 1440px viewport with bright off-white surrounding dark night paintings and a dark `#1c2a31` dialogue drawer.
   - **Upgrade:** Frame the masthead and 3D stage viewport in deep maritime slate (`#111c21`–`#18262b`) with subtle brass hairline rules (`#bc9058`), keeping the right-hand **Field notes** sidebar and **Journal** as tactile warm parchment (`#f3efe2`). This makes every 3D room glow like a viewport into the ship and visually unifies the stage with the dark `#dialogue` panel.
2. **Real offline typography (`scene.css:5-7`):**
   - `scene.css` declares `"Instrument Serif"`, `"IBM Plex Mono"`, and `"Work Sans"`, none of which are loaded or vendored, so players currently see OS fallbacks (`Georgia` / system sans). Vendoring lightweight local `.woff2` subsets gives instant art-directed editorial polish with zero external network requests.
3. **Eliminate placeholder teal-grid corridors (`main_corridor`, `lower_corridor`, `upper_stairs`, `lower_stairs`) — DONE:**
   - Replaced all 4 corridor/stairwell placeholders with full first-person SHARP-baked 3D rooms matching `ship-kit.md`, keeping the 3-deck cutaway strictly as the optional `Ship Map [M]` reference modal.

### B. In-Scene 3D Interaction & Spatial UX
4. **Make in-scene NPC pins clickable & remove double presence clutter (`scene.css:102-107`, `dialogue.css:1-15`):**
   - Currently NPCs appear both as a bulky pill bar above the canvas (`#present`) and as tiny `pointer-events: none` circular thumbnails near the floor inside the 3D scene (`28d-bridge-live.png`, `28d-dry-lab-live.png`).
   - **Upgrade:** Make `.stage-pin` clickable (`pointer-events: auto` → starts conversation), position pins cleanly at standing chest/eye height with a subtle brass hover nameplate (`Capt. Sarah Morgan · Talk`), and slim down `#present` so the 3D canvas dominates the screen.
5. **Polished hotspot markers, clamped tooltips & inspected state (`scene.css:116-142`):**
   - Replace the flat translucent grey hover fill (`#e3ebe726`) with a warm brass marker ring glow; clamp hover `.hotspot-label` inside `[4%, 96%]` horizontally so near-edge objects (`wet_lab_door_main`, `cabin_player`) never clip; subtly differentiate already-inspected objects from untouched ones.
6. **Subtle room-transition crossfade (`scene.js` / `scene.css`):**
   - A `180–220 ms` dark ink fade on room change (disabled under `prefers-reduced-motion`) eliminates the abrupt WebGL teardown/mount flash between rooms.

### C. Dialogue, Journal & Accusation Craft
7. **Room-tinted dialogue portrait backdrop & thinking glow (`dialogue.css:28-32`):**
   - Tint `#portrait`'s subtle backdrop gradient to echo the current room's light (warm amber in Mess Hall/Editing Room, cool storm-slate in Bridge/Dry Lab, clinical blue-grey in Medical Bay) and add a soft warm breathing glow while the NPC is thinking (paired with the thinking-hum audio).
8. **Portrait thumbnails in Statements & Accusation picker (`journal.js`, `case.css:20-21`):**
   - Show each suspect's circular portrait beside their name in the Journal Statements list and the `#suspects` accusation radio cards so the climax feels dramatic and scannable.

### D. Dedicated Animation & Realistic Storm Water Pass (Explicitly Deferred for Focused Later Work)
9. **More realistic North Atlantic storm water on the Bridge (and portholes):**
   - Upgrade `makeStormSeaMaterial()` in `stage.js` from 3 stylized sine-wave ribbons to layered perspective ocean swells, wind-torn whitecap foam patches, dark wave troughs, storm mist, and beaded rain streaks running down the glass.
10. **Bespoke, restrained per-room object animations (designed carefully one room at a time):**
    - *Mess Hall:* faint rising steam from the strapped coffee carafe; gentle swell-synced swing on the hanging mugs.
    - *Wet Lab:* realistic bubbling & gentle roll-coupled liquid slosh inside the two experimental seawater tanks; subtle pump vibration / gauge tick.
    - *Bridge:* richer radar contact sweep + compass/heading drift; subtle rain refraction across the 4 panoramic panes.
    - *Editing Room:* slow timeline playhead / video-frame shimmer on Lucas's laptop; subtle warm dust motes in the amber desk lamp cone.
    - *Engineering Workshop:* faint ballast shimmer on the overhead fluorescent strip; small gauge tick on the pump rig.
    - *Medical Bay / Cabin / Quarters:* subtle lamp dust motes, gentle sconce warmth breathing, soft diagnostic trace on the medical terminal.

---

## 4. Suggested Execution Order

1. **Merge open PRs (#5 → #6 → #7 → #8)** into `dev` first so everyone works off one integrated baseline.
2. **P0 Navigation & Completeness:** Build the **3-deck interactive ship map** (replacing corridor/stair placeholders) + **`cabin_elena`** 3D room so 100% of `mvp: true` rooms and traversal nodes have real art.
3. **UI Atmosphere & Interaction Pass (CSS/JS, $0 API cost):** Dark maritime viewport framing, clickable in-scene NPC pins, clamped hotspot tooltips, room crossfade, accusation suspect portraits, and vendored fonts.
4. **P1 Narrative Visuals:** **Elena Fischer portrait**, **Title/Opening storm exterior + Ending vignettes**, and the **6 core evidence inspection plates** (syncing text/details with Lennart & Baran's `feature/investigation-evidence` cards).
5. **Dedicated Animation & Storm Water Pass (Deferred):** Focused branch for realistic Bridge storm water and bespoke per-room object animations.
