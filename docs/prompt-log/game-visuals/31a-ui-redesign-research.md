# Task 31A — Next-Gen Detective UI & Spatial HUD Research (`claude-opus-5-5`, `high`)

## Goal
Research and design a **completely new, modern UI concept** for *Beneath the Surface* — an AI-driven first-person 3D ink-and-wash murder mystery aboard the oceanographic research vessel *RV Meridian*.

**IMPORTANT: This is a pure research + UX architecture task.** Do NOT edit any frontend code (`frontend/*`), assets, or tests yet. Deliver a thorough, concrete, implementation-ready concept document at `docs/status/ui-concept-proposal.md` so the user can review and pick a direction before we build it.

## 1. Ground yourself in the actual game first (read sparingly per `AGENTS.md`)
Read:
- `docs/summaries/canon.md`
- `docs/status/visuals-and-ui.md`
- Current frontend files: `frontend/static/index.html`, `frontend/static/scene.css`, `frontend/static/scene.js`, `frontend/static/dialogue.css`, `frontend/static/dialogue.js`, `frontend/static/journal.css`, `frontend/static/journal.js`, `frontend/static/case.css`, `frontend/static/case.js`, `frontend/static/map.css`, `frontend/static/map.js`, `frontend/static/player.js`
- Visually inspect our current live UI screenshots in `docs/prompt-log/game-visuals/img/` (`29a-mess-hall-ui.webp`, `29a-dialogue-ui.webp`, `29a-journal-ui.webp`, `29a-accusation-ui.webp`, `29d-map-dialog-ui.webp`) and a corridor overlay (`30a-main-corridor-overlay.webp`) so you see the exact look, density, and visual clashes today.

## 2. Research modern games in this genre (use web search if available, plus deep genre analysis)
Specifically investigate how modern critically acclaimed first-person / point-and-click / narrative detective games (2018–2026) cleanly combine ALL SIX interface layers on desktop/laptop screens (`1280×720` to `1920×1080`, focusing on `1440×900`) without looking like a web app or burying the artwork:
- Reference games to analyze (pick the most relevant mechanics/patterns from each):
  - *Disco Elysium* (vertical narrative column / spatial composition / visual-novel dialogue integration)
  - *Pentiment* (ink-and-wash / manuscript materiality, tactile diegetic overlays, understated corner HUD)
  - *The Case of the Golden Idol* & *The Rise of the Golden Idol* (clean observation vs. deduction workspace toggle)
  - *Return of the Obra Dinn* (full-bleed nautical first-person view + pocket ledger pulled up on demand)
  - *Lorelei and the Laser Eyes* & *Blue Prince* (minimalist floating prompt badges, spatial orientation, zero-clutter first-person viewport)
  - *The Roottrees are Dead* / *Her Story* / *Shadows of Doubt* (modern evidence linking / corkboard / tab ergonomics)
  - *Citizen Sleeper* / *Norco* / *Kentucky Route Zero* (editorial typography, quiet ambient overlays, subtle state badges)
  - *Ace Attorney* / *AI: The Somnium Files* / *Paradise Killer* (NPC portrait staging, room-to-room traversal ergonomics, examine/talk/move mode clarity)

## 3. Core questions to answer rigorously
The user specifically asked:
> *"how to combine pov, observation notes, journal, navigation buttons, labels, options buttons nowadays in a game like this"*

Address EVERY ONE of these six elements and how they interact together:
1. **First-person 3D POV stage:** Should it be true full-bleed (`100vw × 100vh`) or near-full-bleed cinema-framed (`90%+` of viewport)? How do we preserve the `16:9` / `2048×960` Three.js parallax stage without awkward sidebars squeezing the canvas?
2. **Observation notes / inspection feedback:** Right now a permanent right-hand "Field notes" card eats ~26% of horizontal width at all times, even when idle, and pushes text far away from the object you clicked! How do modern games show inspection observations cleanly? (e.g., transient bottom-center / side narrative caption card, collapsible slide-out field notebook, toast + readable log drawer, or Disco-style narrow floating frosted/parchment column that appears when reading and tucks away while exploring?)
3. **Journal (Evidence, Compare, Statements, Map/Notes):** How should the Journal feel like a real tactile investigator's folio / binder opened smoothly over the 3D scene (blurred/dimmed viewport behind it, instant `[J]`/`[Tab]` toggle, unread-clue badge pulse) instead of a generic web modal?
4. **Navigation buttons & spatial orientation:** We now have 100% first-person 3D rooms, corridors, and stairwells (with clickable 3D doors/stairs in corridors, plus a bottom exit dock for the "behind you" door, plus an optional `Ship Map [M]` top-down 3-deck deck plan). How do modern games unify **diegetic in-world exits**, **"step back / exit behind you" affordances**, **compact room/deck breadcrumb**, and **quick-access Ship Map** without a clunky row of HTML buttons?
5. **In-scene labels, hotspots, & NPC pins:** How should hover labels, inspect vs. move vs. talk visual distinction, already-inspected dimming, cursor feedback, and an optional "reveal all hotspots `[Space]`/`[Alt]`" assist (classic modern adventure UX!) work so the painting breathes cleanly when exploring yet never causes pixel-hunting?
6. **Options & utility buttons:** Where do Sound/Audio controls, Ship Map, Journal, Accuse/Case File, Help/Controls, and New Game live cleanly in a modern game HUD? (e.g., ultra-lightweight corner icon/pill clusters + compact Escape/Options menu drawer rather than a busy top webpage navbar!).

## 4. Required output structure in `docs/status/ui-concept-proposal.md`
Write a crisp, high-signal, visually clear design proposal containing:
1. **Audit of Current UI (Honest Diagnosis):** 5–7 specific things that make the current layout feel like a browser app rather than a modern indie detective game (referencing exact selectors/files & screenshots).
2. **Modern Detective UI Patterns Synthesis:** Concrete takeaways from contemporary titles mapped directly onto *Beneath the Surface*'s ink-and-wash shipboard tone and our 6 UI layers.
3. **Three Distinct Concept Directions** (each with an ASCII layout wireframe at `1440×900`, screen-space budget breakdown, interaction flows for *Explore → Inspect → Talk → Journal → Navigate → Accuse*, and pros/cons):
   - **Concept A — Full-Bleed Cinema Viewport + Diegetic Floating HUD** (100% full-bleed 3D stage, ultra-minimal floating top-left room/deck pill, bottom-center editorial observation caption ribbon that expands/dismisses smoothly, floating corner Folio/Map/Options dock, `[Space]` hotspot reveal).
   - **Concept B — Full-Bleed Stage + Retractable Inspector's Rail (Disco/Pentiment Hybrid)** (full-bleed 3D stage with a narrow, translucent/parchment right-hand sliding narrative folio that glides open on inspect/talk and collapses to a slim tab during exploration, keeping both long observations and full dialogue super legible).
   - **Concept C — Tactile Physical Desk / Diegetic Captain's Folio Frame** (rich dark maritime border with corner brass/ink instruments, bottom-edge docked leather notebook strip that unfolds upward into Observation / Dialogue / Journal tabs without ever covering the full scene).
   *(Or propose an even stronger concept if your research uncovers one!)*
4. **Recommended Architecture & Exact Component Spec:** Pick ONE recommended direction (or best hybrid), justify why it wins for *Beneath the Surface* (and for a 15-minute course demo!), and provide:
   - Exact CSS/DOM architecture compatible with our zero-build vanilla HTML/CSS/JS frontend and existing backend API (`/state`, `/action`, `/chat`, `/journal`, `/accuse`).
   - Exact typography recommendation (vendored offline `.woff2` pairing), color/surface tokens, motion/reduced-motion rules, keyboard shortcuts (`M`, `J`, `Space`, `Esc`, `1-9`), and accessibility plan (`aria-live`, keyboard focus, `data-target` compatibility so our 44 Playwright tests migrate cleanly!).
   - Concrete **phased implementation plan** (Phase 1: Core Viewport & HUD Shell; Phase 2: Observation, Dialogue & Hotspot Polish; Phase 3: Journal Folio, Map & Accusation Climax).

## Rules
- Follow `AGENTS.md`: no spoilers in player-facing UI proposals, no invented rooms/characters/evidence, respect engine ownership of state.
- Do NOT modify any code files (`frontend/*`, `tests/*`, `engine/*`) during this research task.
- When finished, report back concisely with the path `docs/status/ui-concept-proposal.md`, your top recommended concept, and the 3 biggest UX upgrades it unlocks.
