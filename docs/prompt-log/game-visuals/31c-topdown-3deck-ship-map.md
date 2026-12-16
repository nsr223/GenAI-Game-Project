# Task 31C — Top-Down 3-Deck Architectural Ship Map (`codex`, `gpt-6.2-sol`, `medium`)

## Goal
Replace the contradictory 1D side-profile ship cutaway (`frontend/static/art/map/ship_map.webp`) with a **crisp, ink-and-wash architectural 3-deck TOP-DOWN deck plan** of the *RV Meridian* that matches our 3D first-person rooms, corridors, stairwells, and 8-cabin aft `crew_quarters` wing **1-for-1**, and update `frontend/static/map.js` (and `map.css` if needed) so every room pin, route line, `You are here` badge, and 6 suspect station portraits align accurately with the new top-down deck plan!

## Exact 3-Deck Top-Down Ship Architecture (MUST MATCH 31B 1-FOR-1)
Composition: `2048×1152` (`16:9`) ink-and-wash naval architectural deck-plan sheet on warm maritime parchment/slate-tinted drafting paper, styled to match `prompts/assets/style/swatch/v1.webp` (fine carbon-ink architectural lines, restrained watercolour washes matching each room's real palette, crisp hull outlines, **ZERO text, ZERO words, ZERO letters, ZERO numbers, ZERO compass text anywhere in the painting** — all labels are rendered dynamically by `map.js`!).

Stack **three horizontal ship-hull top-down deck plans** cleanly (Bow pointing **LEFT**, Stern pointing **RIGHT**), aligned vertically along the same Bow-to-Stern X-axis so the stairwell shaft lines up vertically across all three decks!

1. **Top Band — Deck 03 (Command, forward/left ~40% of hull length):**
   - Pointed forward superstructure outline on the **left** (Bow):
     - **Bridge** (forward compartment, showing the 4 angled panoramic forward windows at the bow, two compact navigation/weather/comms consoles, cool storm-slate wash).
     - **Upper Stairs** (immediately aft/right of the Bridge bulkhead): compact stairwell compartment with a clear architectural stair symbol climbing **UP-LEFT** into the Bridge!
2. **Middle Band — Deck 02 (Research & Living, full hull length — widest band!):**
   - **Forward stairwell lobby (left/bow end of Main Corridor):**
     - `Upper Stairs` shaft (aligned directly beneath Deck 03's Upper Stairs!) + `Lower Stairs` shaft (right beside it, descending DOWN-RIGHT into Deck 01!).
   - **Port side (top half of Deck 02 hull, fore/left → aft/right):**
     - **`Wet Lab`** (forward-most Port room, cool sea-teal wash, two seawater tanks + bench, exterior hull porthole on top hull edge, **visible internal connecting doorway** directly into Dry Lab!).
     - **`Dry Lab`** (adjacent to Wet Lab on Port side, cool slate-blue wash, twin monitors, exterior porthole).
     - **`Mess Hall`** (aft of Dry Lab on Port side, warm honey-ochre wash, bolted table + bench, exterior porthole).
   - **Centerline Spine (running Bow → Stern right down the middle of Deck 02):**
     - **`Main Corridor`** (steel-grey central spine connecting Wet Lab, Dry Lab, Mess Hall on Port; Medical Bay, Editing Room on Starboard; and Upper/Lower Stairs forward).
     - Continuing seamlessly AFT (to the right) through a bulkhead threshold into **`Crew Quarters`** (warm cream/amber aft accommodation passage flanked by **8 distinct individual cabin rooms**: **4 cabins along the Port/top wall** and **4 cabins along the Starboard/bottom wall**, each with tiny bunk + desk rectangles!).
   - **Starboard side (bottom half of Deck 02 hull, fore/left → aft/right):**
     - **`Medical Bay`** (clinical pale blue-grey wash, examination berth + cabinet, exterior porthole on bottom hull edge).
     - **`Editing Room`** (deep dark indigo wash, L-shaped editing desk, no exterior porthole).
3. **Bottom Band — Deck 01 (Engineering & Working Deck, full hull length, aligned directly beneath Deck 02):**
   - **Forward stairwell lobby (aligned vertically directly under Deck 02's `Lower Stairs` shaft!):**
     - **`Lower Stairs`** landing opening into **`Lower Corridor`** (central industrial steel-grey spine).
   - **Port side (top half of Deck 01 hull):**
     - **`Engineering Workshop`** (mid-forward Port, workbench + motor/pump rig, warm steel-amber accent).
     - **`Engine Room`** (central heavy marine propulsion engine block, industrial slate-blue wash).
   - **Starboard side (bottom half of Deck 01 hull):**
     - **`Equipment Storage`** (rows of strapped crates, diving/sampling gear racks).
   - **Stern (far right open deck):**
     - **`Aft Work Deck`** (open weathered grey steel working deck with A-frame crane/winch silhouette and subtle ocean spray along the stern rail).

## Execution Steps
1. **Build a crisp PIL architectural guide (`2048×1152`)** under `/tmp/build-31c/guide.png` drawing the exact three aligned hull outlines, room partitions, doors (including Wet↔Dry internal door!), stair treads, 8-cabin aft quarters bay, and subtle room colour coding — zero text on the guide!
2. **Generate `prompts/assets/map/v2.webp`** via `POST https://api.openai.com/v1/images/edits` (`model="gpt-image-2.6-sunburst"`, `size="2048x1152"` or `"1536x1024"` if `2048x1152` rejected — note `prompts/assets/map/v1.md` used `2048x1152`, check `prompts/assets/map/v1.md` first to see exact working API params!), `quality="high"`, passing `[guide.png, prompts/assets/style/swatch/v1.webp]`. Read `OPENAI_API_KEY` from `.env` (never print secrets). Save prompt to `prompts/assets/map/v2.md` (and `v3` if a retry is needed).
3. **Resize & optimize runtime image** to `frontend/static/art/map/ship_map.webp` (`1600×900`, WebP quality ~86, `< 450 KB`). Visually inspect it to guarantee ZERO text/gibberish, aligned stairwell shafts across Decks 03/02/01, clear Wet↔Dry internal doorway, and clearly legible 8-cabin aft `crew_quarters` wing!
4. **Update `frontend/static/map.js` (and `map.css` ONLY if needed for clean pin spacing):**
   - Measure exact percentage coordinates `(x, y)` on `ship_map.webp` for every node in `SHIP_MAP_NODES` (including individual cabins or `crew_quarters` bay, plus all 3 deck label Y positions in `decks`).
   - Keep ALL existing exports (`TRAVERSAL_ROOMS`, `SHIP_MAP_NODES`, `renderTraversalMap`, `createShipMapDialog`), class names (`.ship-map-img`, `.ship-map-station`, `.ship-map-current`, `.ship-map-exit`), and keyboard shortcuts (`M`, `Escape`) 100% intact so `player.js` and `tests/test_frontend_stage.py` keep passing cleanly!
   - Render a pin verification overlay PNG at `course/evidence/31-spatial-consistency/31c-topdown-map-overlay.png` showing every `SHIP_MAP_NODES` point, deck label, and all 6 suspect station badges overlaid on `ship_map.webp`, and visually inspect it to verify zero overlap and razor-sharp alignment!
5. **Write concise report** to `course/evidence/31-spatial-consistency/31c-topdown-map-report.md` (API cost, file size, visual check, updated node table).

## DISJOINT FILES RULE
- Touch ONLY: `prompts/assets/map/v2*` (and `v3*` if retry), `frontend/static/art/map/ship_map.webp`, `frontend/static/map.js`, `frontend/static/map.css`, and `course/evidence/31-spatial-consistency/31c-*`.
- Do NOT touch `frontend/static/rooms/*`, `rooms.json`, `scenes.json`, `scene.js`, `player.js`, or `tests/*`.
