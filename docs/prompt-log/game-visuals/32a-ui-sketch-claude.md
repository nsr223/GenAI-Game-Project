# Task 32A — Interactive UI Concept Sketch: Claude Opus 5.5 ("Porthole & Margin")

## Goal
Build a **single, self-contained, deeply polished clickable HTML prototype** at **`frontend/static/sketches/claude.html`** bringing your own **"Porthole & Margin" (A+B Hybrid)** concept from `docs/status/ui-concept-proposal.md` to vivid, interactive life over *Beneath the Surface*'s REAL art assets!

**DISJOINT FILE RULE:** Create/edit ONLY `frontend/static/sketches/claude.html`. Do NOT touch any production frontend files, tests, or other sketch files.

## Design Direction: "Porthole & Margin" (Pentiment × Disco Elysium × Obra Dinn)
Bring the exact *"Glass for the moment, paper for the record"* philosophy to life with museum-grade typography, atmospheric depth, tactile motion, and zero browser-app clutter:
- **100% full-bleed viewport (`100vw × 100dvh`)** using our real room artwork with subtle live mouse-parallax (`±14 px` smooth spring transform on the room image so it feels alive like our 3D WebGL stage!), darkened top/bottom ink scrims, and smooth `180 ms` dark ink room crossfade!
- **Top-left floating glass room pill** (`DECK 02 ▪▪▫ · Mess Hall` — click opens Ship Map) + **compact NPC face roster** beside it + subtle arrival title card that gently settles into the pill on room entry!
- **Top-right 4-glyph glass dock** (`♪ Sound`, `◈ Map [M]`, `❏ Journal [J]` with animated unread badge, `≡ Menu [Esc]`) + small subtle `← Sketches` link inside the Menu drawer (`/static/sketches/`).
- **Bottom-center inside-frame exit strip** (`↶ Main corridor` / `↶ Crew quarters` / `↶ Upper stairs`) over a soft 88 px ink vignette.
- **Hotspots & labels:** subtle breathing 9 px brass-ink dots (`40%` idle), warm region highlight + crisp verb nameplate (`🔍 Inspect · Mess table`, `→ Bridge`, `🔒 Wet Lab — Secured`) on hover, hollow ring + `"· noted"` once inspected, clickable chest-height NPC medallion pin (`Thomas Blake · Talk`), AND **hold `Space` to reveal ALL hotspot labels simultaneously**!
- **Observation caption card (`#observation`):** rises cleanly bottom-center above the exit strip with object-name eyebrow + editorial serif body + optional collapsible `Notes ▾` session history + `✕` / `Esc` / bare-stage click to dismiss (no auto-dismiss!).
- **Dialogue (Disco-style right rail + portrait standing IN the room!):** clicking Thomas (Mess Hall) or Capt. Sarah Morgan (Bridge) smoothly dims the room on the left, stages their **real `480×525` RGBA cutout portrait directly in the room with subtle room-tinted rim glow** (NO boxed card!), and slides in the tall right-hand dark-ink glass conversation column (`clamp(26rem, 31vw, 32rem)`) with upward-flowing transcript, `1–9` numbered topic chips, `[Show evidence]` picker, `[Present case]` on Sarah, and working free-text question box (mocked in-character replies!).
- **Journal (`J`):** tactile **two-page warm parchment book** (`#f3efe2`, subtle paper grain/spine shadow) floating over a `blur(6px) brightness(.45)` paused scene, with right-edge **ribbon bookmarks** (`Evidence`, `Statements`, `Leads`, `Compare` across both facing pages!) — include Elena Fischer's framed archival portrait card (`/static/art/characters/elena_fischer.webp`) on `EV-00` and 3–4 spoiler-free sample evidence/statement entries!
- **Top-Down Ship Map (`M`):** our brand-new `/static/art/map/ship_map.webp` styled as a clean nautical chart sheet on the blurred backdrop, with interactive clickable rooms (`Mess Hall`, `Main Corridor`, `Bridge`) and suspect portrait badges!
- **Options Menu (`Esc`):** sleek right-side frosted drawer with Sound toggle, Marker mode (`Subtle` / `Always` / `Hover-only`), Text size (`M` / `L`), Controls/Help cheat sheet, and link back to `/static/sketches/`.
- **Accusation / Present Case preview (from Sarah's dialogue):** tactile two-page Captain's Record spread with all 6 suspect portrait cards (`thomas_blake`, `sarah_morgan`, `maya_chen`, `daniel_reyes`, `olivia_hart`, `lucas_weber`)!

## Real Local Assets to Use (ZERO external CDN/font URLs!)
- Rooms: `/static/rooms/mess_hall/fallback.webp`, `/static/rooms/main_corridor/fallback.webp`, `/static/rooms/bridge/fallback.webp`
- Map: `/static/art/map/ship_map.webp`
- Portraits (`480×525` RGBA): `/static/art/characters/{thomas_blake,sarah_morgan,elena_fischer,maya_chen,daniel_reyes,olivia_hart,lucas_weber}.webp`
- **No spoilers anywhere** (never name the killer, weapon, or solution; stick strictly to public canon premise: Dr. Elena Fischer found dead in Wet Lab Wednesday morning during North Atlantic storm aboard *RV Meridian*).
- Verify your finished `frontend/static/sketches/claude.html` has valid HTML/JS (zero syntax errors) and check its layout carefully for `1440×900` and `1280×720`! Report back concisely when done.
