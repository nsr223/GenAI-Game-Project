# Task 32C — Interactive UI Concept Sketch: Gemini 4 Hydrogen ("Cinematic Archival Dossier")

## Goal
Build a **single, self-contained, deeply polished clickable HTML prototype** at **`frontend/static/sketches/gemini.html`** presenting a **third genuinely distinct modern detective UI concept** for *Beneath the Surface* — offering an atmospheric noir / editorial dossier direction that contrasts clearly with both Claude's "Porthole & Margin" and Codex's "Nautical Field Instrument"!

**DISJOINT FILE RULE:** Create/edit ONLY `frontend/static/sketches/gemini.html`. Do NOT touch any production frontend files, tests, or other sketch files.

## Creative Direction: "Cinematic Archival Dossier" (*Citizen Sleeper* × *Norco* × *Lorelei and the Laser Eyes* × *Shadows of Doubt*)
Read `docs/status/ui-concept-proposal.md` for context and domain constraints, then build a **bold, atmospheric, ultra-clean third aesthetic**:
- **Signature idea #1 — Edge-to-Edge Atmospheric Noir Viewport + Retractable Left Inspector's Dossier Rail:**
  - At rest, the 3D painted room fills **100% of the screen** with only a whisper-quiet typographic corner signature (`02 // MESS HALL` bottom-left, subtle vertical icon spine along the far-left or right edge: `Notes`, `Journal`, `Map`, `Sound`, `Menu`).
  - When you inspect an object, a **sleek translucent obsidian/teal-ink "Field Log" drawer slides smoothly out from the LEFT edge** (`360 px` wide, frosted glass with fine warm-amber vertical rule) showing the current observation at the top in crisp editorial typography AND keeping your **live chronological session observation stream** right below it (auto-tuckable with `Esc` or a slim grab tab so you can keep browsing effortlessly!).
- **Signature idea #2 — Full-Height Theatrical Suspect Staging in Dialogue:**
  - Talking to Thomas Blake (Mess Hall) or Capt. Sarah Morgan (Bridge) applies a cinematic subtle shallow-depth vignette to the room, slides their **large `480×525` RGBA portrait cleanly onto the left-center foreground with subtle breathing ambient light**, and presents a **clean Swiss-editorial floating dialogue column on the right** with generous whitespace, distinct typographic hierarchy for speaker vs. auditor, quick-pick numbered topic pills (`1–9`), evidence prompt button, `[Present Case]` on Sarah, and working free-text input with stubbed in-character replies!
- **Signature idea #3 — Modern Archival Caseboard / Dossier Overlay (`J`):**
  - Opening the Journal (`J`) reveals a **dark-desk + pinned cream archival index-card dossier** (inspired by *Shadows of Doubt* / *The Roottrees are Dead*): crisp category filter pills (`All`, `Evidence`, `Statements`, `Leads`, `Compare`), visual evidence cards (including Elena Fischer's archival portrait photo-card `/static/art/characters/elena_fischer.webp` on `EV-00`!), and an interactive **2-slot Evidence Compare tray** at the bottom/right where pinning any two items displays their side-by-side comparison notes!
- **Signature idea #4 — Tactile Hotspot Craft & `Space` Sonar Pulse:**
  - Quiet minimal diamond-dot anchors on objects, crisp floating typographic tags (`INSPECT // MESS TABLE`, `EXIT // MAIN CORRIDOR`, `LOCKED // WET LAB`) with subtle animated reveal on hover, visited-check state once inspected, and **hold `Space`** to pulse-reveal every interactive object and exit in the room!
- **Signature idea #5 — Top-Down 3-Deck Ship Plan (`M`), Options (`Esc`) & Present Case:**
  - Interactive chart modal using `/static/art/map/ship_map.webp` with click-to-travel to `Mess Hall`, `Main Corridor`, and `Bridge` + suspect portrait pins.
  - Clean `Esc` Options overlay (Sound toggle, Marker visibility mode, Text Scale M/L, Keyboard Shortcuts guide, and link back to `/static/sketches/`).
  - Dramatic **Accusation / Present Case** modal triggered from Sarah's conversation featuring all 6 suspect portrait cards (`thomas_blake`, `sarah_morgan`, `maya_chen`, `daniel_reyes`, `olivia_hart`, `lucas_weber`)!

## Interactive Scope & Real Local Assets (ZERO external URLs!)
Must be 100% playable offline over our running server:
- 3 switchable rooms with smooth mouse-parallax & crossfade:
  - **Mess Hall** (`/static/rooms/mess_hall/fallback.webp`, hotspots: Mess table, Galley counter, Noticeboard, Coffee station, Exit to Main Corridor, NPC: Thomas Blake)
  - **Main Corridor** (`/static/rooms/main_corridor/fallback.webp`, hotspots: doors to Mess Hall, Dry Lab, Wet Lab [locked], Medical Bay, Editing Room, Upper Stairs → Bridge, Lower Stairs, Exit behind to Crew Quarters)
  - **Bridge** (`/static/rooms/bridge/fallback.webp`, hotspots: Navigation console, Weather display, Log station, Comms console, Exit to Upper Stairs / Main Corridor, NPC: Capt. Sarah Morgan with `Present Case`)
- Map: `/static/art/map/ship_map.webp`
- Portraits (`480×525` RGBA): `/static/art/characters/{thomas_blake,sarah_morgan,elena_fischer,maya_chen,daniel_reyes,olivia_hart,lucas_weber}.webp`
- **Strict canon / no spoilers:** public premise only (Dr. Elena Fischer found dead in Wet Lab Wednesday morning during North Atlantic gale aboard *RV Meridian*; never reveal murderer, weapon, or solution).
- Verify your finished `frontend/static/sketches/gemini.html` has valid HTML/CSS/JS with zero syntax or console errors and reads cleanly at `1440×900` and `1280×720`! Report back concisely when done.
