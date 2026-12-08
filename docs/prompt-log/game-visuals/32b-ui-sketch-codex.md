# Task 32B — Interactive UI Concept Sketch: Codex GPT-6.2-sol ("Nautical Field Instrument")

## Goal
Build a **single, self-contained, deeply polished clickable HTML prototype** at **`frontend/static/sketches/codex.html`** presenting a **genuinely distinct, original modern detective UI concept** for *Beneath the Surface* — contrasting cleanly with Claude's "Porthole & Margin" sketch so the user can compare two real creative directions side by side!

**DISJOINT FILE RULE:** Create/edit ONLY `frontend/static/sketches/codex.html`. Do NOT touch any production frontend files, tests, or other sketch files.

## Creative Direction: "Nautical Field Instrument" (*Obra Dinn* × *Case of the Golden Idol* × *Blue Prince*)
Read `docs/status/ui-concept-proposal.md` for context and domain constraints, then push an **original, ultra-crisp, tactile nautical-instrument aesthetic** (NOT a clone of Claude's layout!):
- **Signature idea #1 — Contextual Object-Anchored Observation Slips:** Instead of a fixed bottom-center subtitle bar, clicking an object in the room unfolds a **crisp archival brass-edged field-note slip anchored near the object itself** (smartly clamped inside the viewport, with a fine hairline leader tick pointing back toward the hotspot, plus a one-click `Pin to Log` / `Dismiss` control). Inspired by *Case of the Golden Idol*'s crisp in-world inspection cards!
- **Signature idea #2 — Precision Instrument Strip (Ultra-Slim Top Hairline Bar + Corner Compass/Deck Indicator):** A razor-thin (`36 px`) translucent maritime brass-and-ink telemetry hairline along the very top edge (`RV MERIDIAN · DECK 02 · MESS HALL` with a minimal 3-deck vertical stack glyph on the left; clean keycap chips `[M] DECK PLAN`, `[J] CASEBOOK (3)`, `[SPACE] SCAN`, `[♪]`, `[ESC] MENU` on the right) — leaving ~95% full-bleed viewport completely untouched and zero bulky floating bubbles!
- **Signature idea #3 — Diegetic Bottom Turn-Around & Room Switcher:** Clean architectural chevron tabs at the bottom edge (`← Exit to Main Corridor`) + crisp brass diamond markers on hotspots, **hold `Space`** (or click `[SPACE] SCAN`) to trigger an instrument-style "Scan" pass that illuminates every hotspot & exit cleanly with staggered labels!
- **Signature idea #4 — Split-Focus Theatrical Dialogue Stage:** Clicking Thomas Blake (Mess Hall) or Capt. Sarah Morgan (Bridge) frames the conversation with a dramatic **asymmetric lower-left portrait + crisp warm-parchment interview transcript card on the right** (styled like a real marine investigator's typed interview pad with stamped speaker headers, `1–9` topic keys, evidence presentation strip, `[Present Case]` on Sarah, and working free-text input with mocked in-character replies!).
- **Signature idea #5 — Golden-Idol / Obra-Dinn Inspired Casebook (`J`) & Two-Column Compare:** Full-height archival binder over darkened/blurred stage with tabbed index (`Evidence` incl. Elena Fischer's framed portrait on `EV-00`, `Statements`, `Leads`, and a visual side-by-side **Compare** workbench where clicking any two entries places them on brass-clipped comparison cards!).
- **Signature idea #6 — Top-Down 3-Deck Deck Plan (`M`) & Options Drawer (`Esc`):** Interactive chart sheet using `/static/art/map/ship_map.webp` where clicking Mess Hall / Main Corridor / Bridge jumps rooms cleanly, plus an Options modal (`Esc`) with Sound, Marker Style, Text Scale, Shortcuts, and a link back to `/static/sketches/`, plus a **Present Case** 6-suspect portrait board accessible from Sarah!

## Interactive Scope & Real Local Assets (ZERO external URLs!)
Must be 100% playable offline over our running server:
- 3 switchable rooms with smooth mouse-parallax & crossfade:
  - **Mess Hall** (`/static/rooms/mess_hall/fallback.webp`, hotspots: Mess table, Galley counter, Noticeboard, Coffee station, Exit to Main Corridor, NPC: Thomas Blake)
  - **Main Corridor** (`/static/rooms/main_corridor/fallback.webp`, hotspots: doors to Mess Hall, Dry Lab, Wet Lab [locked], Medical Bay, Editing Room, Upper Stairs → Bridge, Lower Stairs, Exit behind to Crew Quarters)
  - **Bridge** (`/static/rooms/bridge/fallback.webp`, hotspots: Navigation console, Weather display, Log station, Comms console, Exit to Upper Stairs / Main Corridor, NPC: Capt. Sarah Morgan with `Present Case`)
- Map: `/static/art/map/ship_map.webp`
- Portraits (`480×525` RGBA): `/static/art/characters/{thomas_blake,sarah_morgan,elena_fischer,maya_chen,daniel_reyes,olivia_hart,lucas_weber}.webp`
- **Strict canon / no spoilers:** public premise only (Dr. Elena Fischer found dead in Wet Lab Wednesday morning during North Atlantic gale aboard *RV Meridian*; never reveal murderer, weapon, or solution).
- Verify in headless Chromium (or check zero JS errors) that `frontend/static/sketches/codex.html` renders cleanly at `1440×900` and `1280×720` with zero console errors or external requests! Report back concisely when done.
