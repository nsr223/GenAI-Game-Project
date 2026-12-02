# UI Concept Proposal: Next-Gen Detective HUD for *Beneath the Surface*

> Status: **proposal for review**, 2026-12-03 (task 31A). No code, assets or tests were changed.
> Grounded in `frontend/static/*` on `feature/visuals-ui-and-map`, the live screenshots in `docs/prompt-log/game-visuals/img/` (29a, 29d, 30a), `docs/summaries/canon.md`, `docs/summaries/frontend.md` and `docs/status/visuals-and-ui.md`.
> Canon guard: every surface below shows only engine-provided names and text. Nothing here adds rooms, people, evidence, or win-condition hints.

**TL;DR.** The recommendation is a **hybrid of A and B (§4)**. The 3D stage goes **true full-bleed** and the HUD floats over it. Short inspection results appear as a **bottom-centre caption**. Conversations open a **right-hand dialogue rail** (Disco Elysium style), with the RGBA portrait standing in the room. The Journal becomes a **paper book over a blurred, paused scene**. It is built in three PRs and keeps every DOM id the 46 frontend tests rely on.

---

## 0. Brief corrections (found while grounding)

| Brief says | Code says | Effect on this proposal |
|---|---|---|
| Backend API `/state`, `/action`, `/chat`, `/journal`, `/accuse` | Only **`POST /action`** exists (`frontend/server.py:203`). It carries `new / resume / sync / move / inspect / review / accuse`. Dialogue runs through the Gradio queue: `POST /gradio_api/call/{talk,topic}` plus SSE (`dialogue.js:12-31`). | The proposal changes no endpoints. Every surface reads the same `result` object that `player.js:render()` already distributes. |
| "44 Playwright tests" | There are **46** `def test_` in `tests/test_frontend_*.py` (stage 17, accusation 6, dialogue 6, journal 5, saves 5, route 5, journal_tabs 2). | §4.8 lists the selectors that must survive. |
| Stage is 16:9 | The **art** is `2048×960` (2.13:1). The **camera** fixes vertical FOV from image height (`stage.js:639-640`) and follows the container aspect (`stage.js:857`). At today's 16:9 box the player sees the **centre 83 %** of the painting's width. | Full-bleed changes the aspect. §3.1 handles it. |
| `[J]/[Tab]` for the journal | `Tab` is the browser's focus-navigation key. Hijacking it breaks keyboard play (WCAG 2.1.1/2.4.3). | The proposal uses `J` only. |

---

## 1. Audit: why it reads as a browser app today

Measured at 1440×900 from `29a-mess-hall-ui.webp` and `scene.css`.

```
1440 ────────────────────────────────────────────────────────────────────────────────────────
│ (≋) Beneath the Surface                         RV MERIDIAN [Ship Map][Journal·1] ▸Menu │  72 px masthead
│─────────────────────────────────────────────────────────────────────────────────────────│
│ DECK 02                                                                                  │
│ Mess Hall  (54 px h1)                                                         TURN 3     │ ~120 px location bar
│ [Saved progress lasts only until this server stops.                          Dismiss]    │  40 px banner
│ IN THIS ROOM (Thomas Blake TALK)                                                         │  40 px roster
│ ┌──────────────────── 3D stage 1000×562 ───────────────────┐  ┌─ FIELD NOTES ─────────┐ │
│ │                                                          │  │ Observation (38 px h2)│ │
│ │                       (painting)                         │  │ ─────────────         │ │
│ │                                                          │  │ You go to Mess Hall.  │ │
│ │                                                          │  └───────────────────────┘ │
│ │                                                          │      (≈ 320 px of empty    │
│ └──────────────────────────────────────────────────────────┘       dark page)           │
│ [            → Main corridor  (exit dock 36 px)            ]                 [Sound on] │
│ ○ INSPECT  → EXIT  🔒 LOCKED   ← legend clipped by the fold                              │
```

The stage gets **≈ 43 % of the viewport** (562 k of 1.30 M px). About 31 % of the height is chrome above the art.

1. **Page chrome sits above the art, not over it.** `.masthead` (72 px), `.location-bar` with a `clamp(34px, 3.6vw, 54px)` h1, the `#temporary-notice` banner and the `#present` roster stack up to **≈ 280 px before the canvas starts** (`scene.css:18-38`, `index.html:25-45`). That is website hierarchy: brand bar, page title, body. Games put the world first and the label second.
2. **A permanent "Field notes" column steals the right quarter.** `.workspace` is a fixed `3.1fr / 1fr` grid (`scene.css:39`). `aside > .observation` takes ≈ 322 px (24 % of content width) even when it holds only "You go to Mess Hall.", which merely repeats the h1. The text lands up to 900 px from the object that was clicked. The big "Observation" h2 is a form label, not a voice.
3. **The art is boxed in a card with a drop shadow.** `.scene { border; box-shadow }` (`scene.css:41-48`) sits inside a 94vw centred column. Dark page margins frame it like an embedded video player, not a viewport into the ship.
4. **The exit dock and legend hang below the canvas.** `.eye-level-room:has(.stage-edge)` adds a 36 px bar under the art (`scene.css:111-115`). The `.legend` row (Inspect / Exit / Locked) is web-form help text and falls below the fold at 900 px (visible clipped in `29a-mess-hall-ui`). In `30a-main-corridor-overlay` the corridor has **8 diegetic doors and stairs**, yet "behind you" is still an HTML button outside the world.
5. **Talking squeezes the world into a letterbox strip.** `body:has(#dialogue[open]) .scene { height: max(40vh, calc(100dvh - 195px)) }` plus the fixed bottom `#dialogue` (`dialogue.css:19-29`) leave a **215 px band of ceiling pipes** (`29a-dialogue-ui`). The portrait sits in a boxed gradient card, and the RGBA cut-out is never placed in the room light it was painted for. The masthead, h1 and banner stay on screen during a conversation. A second "Journal · 1" button is duplicated inside the dialogue header.
6. **Overlays are generic web modals.** The Journal (`journal.css:10-16`) is an opaque full-screen page with a teal header band, an underlined tab bar and 76 rem of mostly empty beige (`29a-journal-ui`): a CMS article, not a casebook. The accusation (`case.css`) is a cream form modal with radio cards. The Ship Map (`29d-map-dialog-ui`) is the strongest overlay because the art carries it, but its title bar and **Close** button are web dialog chrome.
7. **Utilities are scattered across three corners.** "Ship Map", "Journal · 1" and a `<details>` "▸ Menu" sit top-right. A floating "Sound on" button is bottom-right and collides with the dialogue drawer (visible half-hidden in `29a-dialogue-ui`). "New investigation" hides in a disclosure widget. There is no Esc/Options menu, no Help, and no fullscreen.

Smaller items: the turn counter "TURN 3" is engine bookkeeping shown at headline weight. Hotspot markers are 10–19 px "+" discs at full opacity at all times, so the painting never fully rests. The fonts are OS fallbacks (Georgia / system-ui).

---

## 2. Research synthesis: how modern detective games layer six UI jobs

### 2.1 What the reference games do

| Game | Pattern worth stealing | Maps to our layer |
|---|---|---|
| ***Disco Elysium*** (2019) | Dialogue lives in a **tall right-hand column** where text flows upward like a feed. Kurvitz cited Twitter as the model and the bottom-right as where eyes rest ([Kotaku][de-kotaku], [GameSpot][de-gamespot]). The world stays visible on the left. **Hold Tab** highlights all interactables. | Dialogue rail; hotspot reveal |
| ***Pentiment*** (2022) | Material honesty: custom period fonts by Lettermatic, text **inked stroke-by-stroke**, a diary styled as the protagonist's physical book, almost no HUD ([PC Gamer][pent-pcg], [Lettermatic][pent-lm]). | Journal as a paper object; typography as voice |
| ***The Case of the Golden Idol*** / *Rise of…* (2022/24) | **Two explicit modes**: *Exploring* (click the scene, collect words) and *Thinking* (fill-in-the-blank deduction), toggled by one control ([Thinky Games][gi-thinky], [Game Developer][gi-gd]). Inspection pops a small card **at the object**; collected clue words glow. | Observe vs. deduce = Stage vs. Journal toggle |
| ***Return of the Obra Dinn*** (2018) | Full-bleed first-person ship with **zero HUD**. Everything lives in one **logbook** pulled up on demand, holding crew list, chapters and **deck plans of the ship**. | Full-bleed stage; Map as a page of the record |
| ***Lorelei and the Laser Eyes*** / ***Blue Prince*** (2024/25) | Tiny contextual prompts appear only near interactables. Orientation comes from a separate map/plan screen, never a minimap. Corner HUD is a few quiet glyphs. | Floating prompt badges; Map on `M`; minimal corner dock |
| ***Her Story*** / ***The Roottrees are Dead*** / ***Shadows of Doubt*** | Evidence is **manipulated, not listed**: search terms, a family-tree board to fill, a corkboard with strings. One deliberate "board" screen, separate from exploration. | Journal Compare as a two-page spread |
| ***Citizen Sleeper*** / ***Kentucky Route Zero*** / ***Norco*** | Editorial typography. Text appears in **one floating panel** over still art and disappears when done. State is shown as small typographic badges, never as widgets. | Caption card; glass panels; badges |
| ***Ace Attorney*** / ***AI: The Somnium Files*** / ***Paradise Killer*** | **Verb clarity** (Examine / Move / Talk / Present). Characters are **staged as large portraits in the location**. The climax is a dedicated, theatrical "present evidence" scene. | Cursor verbs; portrait staging; accusation as a scene |

### 2.2 Ten takeaways for an ink-and-wash research vessel

1. **The world is the screen.** Every genre leader from 2018 on gives the scene 100 % of the frame and floats the HUD on top. Our 2.13:1 painting can fill a 16:9/16:10 viewport (§3.1).
2. **Separate the moment from the record.** Transient feedback (an inspect result, "new entry") appears briefly near the action. The permanent record (Journal) is opened deliberately (Golden Idol, Obra Dinn). We have the inverse: a permanent card for transient text.
3. **Text surfaces match text shape.** Short observations suit a subtitle-like caption (Obra Dinn, Lorelei). Long back-and-forth conversation suits a vertical column (Disco). Using one container for both is a compromise either way.
4. **Make reading surfaces material.** Paper for the record, ink-dark glass for the moment (Pentiment, KRZ). Today's bright beige `aside` on a dark night ship is the opposite pairing.
5. **Verbs belong in the cursor and nameplate, not in a legend.** Ace Attorney uses explicit verbs, and modern point-and-clicks put the verb in the cursor glyph and label ("Inspect · Mess table").
6. **No pixel hunting, no clutter.** Show subtle idle markers, a strong hover state, and a **hold-to-reveal-all** key (Disco Tab, Deponia Space; [MobyGames][moby-hl], [Game Accessibility Guidelines][gag]).
7. **Orientation is a breadcrumb plus a plan, not a button row.** A quiet "Deck 02 · Mess Hall" label and an on-demand deck plan (Obra Dinn, Blue Prince). Exits are doors in the art, with only "behind you" needing a screen-edge affordance (the classic bottom-edge turn-around).
8. **Utilities collapse to 3–4 corner glyphs plus an Esc menu.** Sound, New game, Help and Fullscreen live in Options. Only Journal and Map earn a glyph, plus Sound for the live demo.
9. **The accusation is a scene, not a form.** It is presented to a person and staged with portraits (Ace Attorney, Paradise Killer). Ours already enters through Captain Morgan's conversation, which is good and should stay.
10. **Never leak the solution through UI.** No "case strength" meters, no 4-slot condition trackers, no labels that name a weapon. Golden Idol can show "2 incorrect" because it is a puzzle game; our win flags (`canon.md` §Winning) must stay invisible.

---

## 3. Three concept directions

Wireframes are drawn at **1440×900**: 1 column ≈ 16 px, 1 row ≈ 45 px. `░` marks painted art; `▓` marks a UI surface over art.

### 3.1 Shared foundation: full-bleed camera policy (applies to A, B and the recommendation)

| Viewport | Aspect | Painting width visible (current fixed-height FOV) |
|---|---|---|
| 1280×720, 1920×1080 | 1.78 | 83 % (same as today) |
| 1440×900 browser window (≈1440×800 usable) | ≈1.8 | 84 % |
| 1440×900 fullscreen | 1.6 | **75 %** (doors near the left/right edge start clipping) |

**Recommended camera policy: "safe-width".** Lock horizontal coverage to today's 16:9 composition (83 % of width). On taller viewports, let the vertical FOV grow by up to **6 % overscan** per edge. That overscan runs past the painted mesh and is covered by the **top HUD scrim and bottom exit-strip vignette**, which are ink gradients that read as wash bleeding into darkness. Beyond 6 %, letterbox in `--ink-900`. This is a ~10-line change in `stage.js` `syncSize()`, where fovY is derived from the safe width instead of `imgH`. **The 2D fallback (`#room-image` + `scenes.json` % boxes) must stay a centred 16:9 letterbox**, because its hotspot boxes are percentages of a 16:9 image and `object-fit: cover` would misalign them.

### Concept A: Full-bleed cinema viewport + floating HUD + caption ribbon

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ ▓DECK 02 · Mess Hall▓ ◦◦◦ (Thomas)                                        ▓♪  ◈M  ❏J² ≡▓│ ← 48 px scrim
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│░░░░░(porthole)░░░░░░░░░░░(notice board ·)░░░░░(lamp)░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░(Thomas ◉)░░░(coffee ·)░░░░│
│░░░░(pots ·)░░░░░░░░░░░░░░░░░░░░[ Inspect · Mess table ]░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░•░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░▓ MESS TABLE ──────────────────────────────── ✕ ▓░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░▓ Bolted steel, scrubbed but ringed with old     ▓░░░░░░░░░░░░░░░░░░│ ← caption 720×~130
│░░░░░░░░░░░░░░░░░░░░░▓ coffee stains. Four places are still set…      ▓░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░[ ↶  Main corridor ]░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│ ← exit strip
└────────────────────────────────────────────────────────────────────────────────────────┘
TALK (A): lower-third subtitle drawer, 38 % height
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ room continues ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│ ┌portrait┐▓ INVESTOR REPRESENTATIVE · Thomas Blake                      [Topics][Leave]▓│
│ │ (RGBA) │▓ "…" (last 2–3 lines only, history scrolls)                                  ▓│
│ └────────┘▓ [ Ask a question…                                               ] [Send]   ▓│
```

| Budget (1440×900) | Explore | Inspect | Talk | Journal / Map |
|---|---|---|---|---|
| Art visible | **≈ 97 %** (HUD glyphs ≈ 2.5 %) | ≈ 90 % | ≈ 60 % | blurred behind |

**Flow.** *Explore:* the room title card fades into the pill and idle dots breathe. *Inspect:* click an object and the caption rises. *Talk:* click a pin or the roster face and the lower-third drawer rises. *Journal:* `J`. *Navigate:* click a door, `↶`, or `M`. *Accuse:* from Sarah's drawer.

- ✅ Maximum art, cinematic, lowest build cost, and reads well on a projector.
- ❌ The chat transcript is cramped in a lower third. Free-text LLM replies run 3–6 sentences, so history is barely visible, and the drawer covers the floor where exits and some props sit.

### Concept B: Full-bleed stage + retractable inspector's rail (Disco / Pentiment)

```
┌──────────────────────────────────────────────────────────────────────┬───────────────┐
│ ▓DECK 02 · Mess Hall▓ (Thomas)                         ▓♪ ◈M ❏J² ≡▓ │▓ FIELD NOTE   ▓│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│▓ Mess table   ▓│
│░░░░░(porthole)░░░░░░░░(notice board ·)░░░░(lamp)░░░░░░░░░░░░░░░░░░░░░│▓ Bolted steel,▓│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░(Thomas ◉)░░░░░░░│▓ scrubbed but ▓│
│░░░░(pots ·)░░░░░░░░░░░░░░░░[ Inspect · Mess table ]░░░░░░░░░░░░░░░░░░░│▓ ringed with  ▓│ ← rail 440 px
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░•░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│▓ …            ▓│   (slides in on
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│▓ ── earlier ──▓│    inspect/talk,
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│▓ Notice board ▓│    tucks to a
│░░░░░░░░░░░░░░░░░░░░░░░░░[ ↶  Main corridor ]░░░░░░░░░░░░░░░░░░░░░░░░░│▓ …            ▓│    28 px tab)
└──────────────────────────────────────────────────────────────────────┴───────────────┘
TALK (B): the same rail becomes the conversation column; portrait in rail header
```

| Budget | Explore (tucked) | Inspect | Talk | Journal / Map |
|---|---|---|---|---|
| Art visible | ≈ 96 % (28 px tab) | ≈ 69 % | ≈ 69 % | blurred |

- ✅ One consistent reading surface. Excellent for long transcripts. A running notes history comes for free, and it is the most "Disco".
- ❌ A 31 % panel slides over the right third **for every one-line inspection**, covering props there (coffee machine, mugs, the medical-bay terminal). Rail-in/rail-out on every click feels busy, and it rebuilds today's sidebar problem part-time.

### Concept C: Tactile captain's folio frame

```
┌═══════════════════════════════════════════════════════════════════════════════════════┐
║◎ brass   DECK 02 · MESS HALL                                    chronometer ◷ · ♪ · ≡ ◎║ ← 40 px frame
║ ┌───────────────────────────────────────────────────────────────────────────────────┐ ║
║ │░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ stage 1376×~700 ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│ ║
║ │░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│ ║
║ │░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│ ║
║ └───────────────────────────────────────────────────────────────────────────────────┘ ║
║ ▓▓ leather notebook strip: [Observation] [Dialogue] [Journal] [Map]  ·  last note… ▓▓ ║ ← 64 px; unfolds
└═══════════════════════════════════════════════════════════════════════════════════════┘   upward to 45 %
```

| Budget | Explore | Inspect / Talk / Journal | Map |
|---|---|---|---|
| Art visible | ≈ 78 % | ≈ 45–55 % | ≈ 55 % |

- ✅ Strongest "object" fantasy, thematically maritime, and an always-visible place for everything.
- ❌ It brings back the frame we are trying to escape: a permanent 22 % chrome tax, a second art-direction job (brass and leather assets that must match the ink-and-wash kit), and three surfaces competing in one strip. It also ages fastest: skeuomorphic frames read as 2010-era UI.

### Concept comparison

| | A Cinema | B Rail | C Folio frame | **A+B hybrid (rec.)** |
|---|---|---|---|---|
| Art at rest | 97 % | 96 % | 78 % | **97 %** |
| Inspect legibility / proximity | good / close | good / far | ok / far | **good / close** |
| Long LLM conversation | weak | **strong** | ok | **strong** |
| New art assets needed | none | none | frame kit | none |
| Effort (vanilla CSS/JS) | S | M | L | **M** |
| Test churn | low | med | high | **low–med** |

---

## 4. Recommendation: "Porthole & Margin" (A for exploring, B for talking, Pentiment paper for the record)

**Why it wins for *Beneath the Surface*.** Each kind of text gets the surface that fits its shape (takeaway 3). One-line or short paragraph observations sit in a bottom-centre caption near the clicked object. LLM conversations, the heart of the game, get a tall readable column. The case record gets a deliberate paper book. **At rest the painting fills 97 % of the screen**, the 60-FPS parallax stage runs at full size, and the RGBA portraits finally stand in their rooms. For the **15-minute demo** it photographs well at 1280×720 and 1920×1080 projector sizes, each move from explore to talk to journal is a visible, legible mode change, and it needs **no new art**.

### 4.1 The six layers

| Layer | Spec |
|---|---|
| **1 · POV stage** | `.scene` fills `100vw × 100dvh` (`position: fixed; inset: 0`) in WebGL mode with the safe-width camera (§3.1). The flat fallback is a centred 16:9 letterbox. The masthead, `.location-bar`, `.workspace` grid, `aside`, `.legend` and the below-canvas exit bar are all removed. The room crossfade stays (`scene-veil`, 180 ms). |
| **2 · Observation** | **Caption card** `#observation`, bottom-centre, `max-width: min(46rem, 100vw - 2*gutter)`, about 88 px above the bottom edge (clear of the exit strip). It has an eyebrow with the **object name** (the `data-target` button's label) and a serif body with `#message`. It **rises on inspect** and stays until the next action, `Esc`, ✕, or a click on empty stage. **No auto-dismiss timer** (WCAG 2.2.1). Arrival messages ("You go to Mess Hall.") are suppressed visually because the title card covers them, but stay announced through `#arrival`. Errors and recovery (`#recovery`, `#without-saving`, `#session-note`) render in the same card with an amber rule. *Optional, Phase 2:* a "Notes ▾" toggle expands the last ~8 observations of this session. This is UI-only memory and is never sent to the engine or NPC prompts. |
| **3 · Journal** | `J` opens the **Journal** (the label stays "Journal"; "folio" is just the styling idea) as a centred **paper book** `min(1240px, 94vw) × min(780px, 90dvh)` over a `::backdrop` of `blur(6px) brightness(.45)`. The stage **pauses rendering** while it is open (§4.6). Section tabs become **ribbon bookmarks** on the right edge: Evidence, Statements, Leads, Compare. Phase 3b makes it a two-page spread: index left, entry right, and *Compare* uses both pages as A and B. The HUD glyph shows an unread count and pulses **once** per new entry. A toast "Added to journal: ‹engine name› · J" appears for 4 s, and the Journal stays reachable afterwards. |
| **4 · Navigation** | **Diegetic first:** doors and stairs are the exits (already projected `clip-path` regions in `stage.js`). **Behind you:** the `.stage-edge` buttons move from below the canvas to a **bottom exit strip inside the frame**: centred chips `↶ Main corridor` over an 88 px ink vignette, always visible because exits must never be hidden. **Breadcrumb:** a top-left glass pill `DECK 02 · Mess Hall` plus 3 deck ticks (current deck lit). Clicking it opens the Map. **Ship Map:** `M` or the dock glyph opens the existing `#ship-map-dialog` restyled as a chart sheet on the same blurred backdrop. Adjacent-exit buttons and "You are here" stay. **Arrival title card:** the room name in display serif, top-left, fades in, holds 1.4 s, then shrinks into the pill (opacity-only under reduced motion). |
| **5 · Labels & hotspots** | See §4.4. Idle breathing dots, a verb nameplate on hover, verb cursors, inspected dimming, **hold `Space` to reveal all**, and NPC pins at chest height with a nameplate "Thomas Blake · Talk". |
| **6 · Options & utility** | A top-right glass **dock** with 4 glyph buttons (40×40, tooltip and `aria-keyshortcuts`): **♪ Sound** (the existing `#sound-toggle`, moved), **◈ Map (M)**, **❏ Journal (J)** with badge, **≡ Menu (Esc)**. The Menu is a right-side drawer `<dialog id="options">` holding Resume · Sound · Hotspot markers (subtle / always / hold-only) · Text size (M/L) · Fullscreen · Controls & help · **New investigation** (`#new-game`, confirmed through the existing `#decision`) · the session/saving notice. The turn counter `#turn` moves to the Journal header ("Turn 3") and the Menu. **Accusation stays diegetic** in Captain Morgan's conversation ("Present your case", `#present-case`); there is no global Accuse button (§6, decision 3). |

### 4.2 Recommended layouts at 1440×900

**Explore / Inspect**

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ ▓ DECK 02 ▪▪▫ · Mess Hall ▓  ◉Thomas                                     ▓ ♪ ◈ ❏² ≡ ▓ │ 24 px gutter, 40 px glyphs
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│░░░░░(porthole)░░░░░░░░░░░░(notice board ·)░░░░(lamp)░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░[◉ Thomas Blake · Talk]░░░░░│
│░░░░(pots ·)░░░░░░░░░░░░░░░░░░░░░░[ 🔍 Inspect · Mess table ]░░░░░░░░░░░░░░░(coffee ◦)░░░│ ◦ = inspected (hollow)
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░•░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░░░▓ MESS TABLE · field note ─────────────── ✕ ▓░░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░░░▓ (engine-provided observation text, serif,   ▓░░░░░░░░░░░░░░░░░░│
│░░░░░░░░░░░░░░░░░░░░░░░▓  20/30 px, max 62ch)                         ▓░░░░░░░░░░░░░░░░░░│
│▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒[ ↶  Main corridor ]▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒│ 88 px ink vignette
└────────────────────────────────────────────────────────────────────────────────────────┘
                     [ toast: Added to journal: ‹name› · J ]  (top-centre, 4 s)
```

**Talk**: stage stays full-bleed and is dimmed by about 25 %. The portrait stands in the room and the rail sits on the right.

```
┌──────────────────────────────────────────────────────────────┬─────────────────────────┐
│ ▓ DECK 02 · Mess Hall ▓ (dock hidden while modal)            │▓ INVESTOR REPRESENTATIVE▓│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│▓ Thomas Blake       [✕]▓│ 30 px display serif
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░│▓───────────────────────▓│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ ┌───────────┐ ░░░░░░░░░░░░░░│▓ YOU  Where were you…  ▓│ transcript flows
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │ portrait  │ ░░░░░░░░░░░░░░│▓ THOMAS  "…" (serif 20)▓│ upward, newest at
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │ 480×525   │ ░░░░░░░░░░░░░░│▓ …                     ▓│ the bottom
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │ RGBA, room│ ░░░░░░░░░░░░░░│▓───────────────────────▓│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │ rim light │ ░░░░░░░░░░░░░░│▓ 1 Topic…  2 Topic…    ▓│ numbered options
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │           │ ░░░░░░░░░░░░░░│▓ [Topics][Show evidence]▓│
│░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ └───────────┘ ░░░░░░░░░░░░░░│▓ [Ask a question…][Send]▓│
└──────────────────────────────────────────────────────────────┴─────────────────────────┘
                                                                 rail: clamp(26rem, 31vw, 32rem)
```

**Journal**: paper book over the blurred, paused scene.

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ (scene, blur 6 px, 45 % brightness) ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒│
│▒▒▒▒┌───────────────────────────────────┬───────────────────────────────────┐▒▒▒▒▒▒▒▒▒▒▒▒│
│▒▒▒▒│ RV MERIDIAN · Investigation journal│ ‹Entry title›                    ┃│Evidence²▒│ ribbon
│▒▒▒▒│ Turn 3                       [✕ J]│ OBSERVED                         ┃│Statements│ bookmarks
│▒▒▒▒│ ── Evidence ──                     │ (engine text, 20 px serif)       ┃│Leads▒▒▒▒▒│
│▒▒▒▒│ ⧉ Entry one              Unread ›  │ QUESTIONS                        ┃│Compare 0/2
│▒▒▒▒│ ⧉ Entry two                     ›  │ RELATED                          ┃│▒▒▒▒▒▒▒▒▒▒│
│▒▒▒▒│                                    │            [Add to comparison]   ┃│▒▒▒▒▒▒▒▒▒▒│
│▒▒▒▒└───────────────────────────────────┴───────────────────────────────────┘▒▒▒▒▒▒▒▒▒▒▒▒│
└────────────────────────────────────────────────────────────────────────────────────────┘
```

**Screen budget (1440×900)**

| State | Art visible | UI surfaces |
|---|---|---|
| Explore | **≈ 97 %** | pill 300×40, roster ≤ 160×40, dock 200×40, exit chips |
| Inspect | ≈ 91 % | + caption ≈ 736×130 over the floor band |
| Talk | ≈ 69 % (dimmed) | rail ≈ 450×900; portrait stands *in* the art |
| Journal / Map / Menu | blurred context | book 1240×780 / chart 1120×650 / drawer 360×900 |

### 4.3 Interaction flow: Explore → Inspect → Talk → Journal → Navigate → Accuse

1. **Explore.** Arrive and the title card fades into the pill. Markers breathe at 40 % opacity. The cursor is the default arrow over art, a magnifier over inspectables, a threshold arrow over exits, a speech glyph over people, and a lock over locked exits.
2. **Inspect.** Click. A busy state dims only the clicked marker (`#elapsed` "Working… n s" stays anchored at the object). The result `#message` appears in the rising caption with the object's name as eyebrow. The marker turns into a hollow "inspected" ring. If a new journal entry arrives (`result.events`), the toast appears and the ❏ badge pulses once.
3. **Talk.** Click a pin or the roster face. `#dialogue.showModal()` slides the rail in from the right (240 ms), the portrait fades in on the stage, the scene dims, and the dock hides. `Esc` or ✕ leaves. `1–9` pick numbered topic or evidence options when focus is not in the text field.
4. **Journal.** `J` or ❏ from explore **or** from inside the rail (the existing `.journal-open` in the dialogue header stays). The book opens over the paused, blurred scene, and `J`, `Esc` or ✕ closes it and returns focus to the opener.
5. **Navigate.** Click a door or stairs in the art, the `↶` chip for behind you, or `M` for the chart with adjacent-exit buttons. The crossfade runs, then the next title card.
6. **Accuse.** On the bridge, talk to Captain Morgan → **Present your case** in her rail → `#case-file` restyled as a two-page **Captain's record**: left page your evidence, statements and leads, linked into the Journal; right page six suspect **portrait cards** 3×2. Then `#decision` confirm, then `#ending` as a full-bleed ending illustration (P1 asset) with the record card. No readiness meter at any point.

### 4.4 Hotspot and label spec

| State | Inspectable | Exit (door/stairs) | Locked exit | NPC pin |
|---|---|---|---|---|
| Idle | 9 px brass-ink dot, 40 % opacity, slow 4 s breathe (none under reduced motion) | thin ink chevron dot at the door handle, 40 % | dot with tiny lock, 40 % | 36–44 px portrait medallion at **chest height**, brass ring |
| Hover / focus | region tinted via the existing `--clip-poly` (warm `#ffe8a618` fill + 1 px brass inner glow), dot scales 1.25, nameplate `🔍 Inspect · Name` | nameplate `→ Name` | nameplate `🔒 Name — ‹locked_text›` | nameplate `Name · Talk` |
| Inspected | hollow ring, 25 % opacity; label suffix "· noted" | n/a | n/a | n/a |
| Reveal (hold `Space`, or Menu → "always") | all nameplates shown at 90 %, with simple vertical collision nudge | all door names | all | all names |
| Busy / readonly | `aria-disabled`, cursor `progress` / default | same | same | same |

- Nameplates keep using the **`popover="manual"` top-layer tooltips** already in `scene.js:updateTooltip()`. Its clamp rectangle changes from `#hotspots` bounds to a **safe rect** that excludes the top HUD band (72 px) and the exit strip (88 px).
- Verb cursors: four tiny vendored SVG cursors (`cursor: url(...) 6 6, pointer`) with a `pointer` fallback, so no image assets are needed beyond inline SVG.
- `#present` / `#people` stays as a **compact face roster next to the room pill**: 28 px avatars, name on hover. It is the keyboard and screen-reader path, the WebGL-fallback path, and test-compatible (`#people [data-npc=…]`).

### 4.5 DOM and CSS architecture (zero-build, same ids)

```html
<body data-mode data-room data-layer="explore">           <!-- layer: explore|inspect|talk (CSS hooks) -->
  <main id="investigation" class="game">                   <!-- position: fixed; inset: 0 -->
    <section class="drawing" aria-label="Interactive room scene">
      <div class="scene" aria-busy="true">                 <!-- unchanged children -->
        <img id="room-image" alt="" hidden><div class="bulkhead"></div>
        <div id="hotspots"></div><div class="scene-veil"></div><span id="elapsed" hidden></span>
      </div>
    </section>
    <header class="hud hud-top">                            <!-- replaces .masthead + .location-bar -->
      <a class="room-pill" href="#ship-map-dialog" aria-keyshortcuts="M">
        <span id="deck" class="eyebrow"></span><span class="deck-ticks" aria-hidden="true"></span>
        <h1 id="room" tabindex="-1"></h1></a>
      <div id="present" hidden><h3 class="sr-only">In this room</h3><div id="people"></div></div>
      <nav class="hud-dock" aria-label="Game controls">
        <!-- #sound-toggle mounted here by audio.js -->
        <button id="ship-map-open" aria-keyshortcuts="M" aria-label="Ship map">…</button>
        <button class="journal-open" aria-keyshortcuts="J" disabled>…</button>
        <button id="menu-open" aria-haspopup="dialog" aria-keyshortcuts="Escape">…</button>
      </nav>
    </header>
    <section id="observation" class="caption" hidden aria-labelledby="caption-subject">
      <p id="caption-subject" class="eyebrow"></p>
      <p id="session-note" hidden>…</p>
      <p id="message" role="status" aria-live="polite" aria-atomic="true"></p>
      <button id="recovery" hidden></button><button id="without-saving" hidden>…</button>
      <button class="caption-close" aria-label="Dismiss note">✕</button>
    </section>
    <div id="temporary-notice" class="toast" role="status" hidden>…<button id="dismiss-temporary">…</button></div>
    <div id="toasts" class="toast-stack" role="status" aria-live="polite"></div>
    <p id="arrival" class="sr-only" role="status" aria-live="polite" aria-atomic="true"></p>
  </main>
  <main id="ending" hidden>…</main>                          <!-- unchanged ids -->
  <dialog id="dialogue" class="rail-dialog">…same ids…</dialog>
  <dialog id="case-file" class="case-dialog record">…</dialog><dialog id="decision">…</dialog>
  <dialog id="journal" class="book">…same ids…</dialog>
  <dialog id="options" class="drawer"> …#new-game… </dialog>  <!-- new -->
</body>
```

Key CSS rules:

```css
.game { position: fixed; inset: 0; overflow: hidden; }
.scene.eye-level-room { position: absolute; inset: 0; aspect-ratio: auto; border: 0; box-shadow: none; }
.scene:not(.eye-level-room) {            /* 2D fallback: keep 16:9 so % hotspot boxes align */
  position: absolute; inset: 0; margin: auto; aspect-ratio: 16/9;
  width: min(100vw, 100dvh * 16 / 9); height: auto; }
.hud { position: absolute; z-index: var(--z-hud); inset: var(--gutter) var(--gutter) auto;
  display: flex; justify-content: space-between; pointer-events: none; }
.hud > * { pointer-events: auto; }
.hud-top::before { /* 120 px top scrim: linear-gradient(#0c1519cc, transparent) covers overscan */ }
.scene.eye-level-room #hotspots .stage-edge { top: auto !important; bottom: 28px; }   /* exit strip */
.caption { position: absolute; z-index: var(--z-caption); left: 50%; bottom: 104px;
  translate: -50% 0; width: min(46rem, 100vw - 2 * var(--gutter)); }
.glass { background: var(--glass); -webkit-backdrop-filter: var(--glass-blur); backdrop-filter: var(--glass-blur); }
#dialogue.rail-dialog { inset: 0; width: 100vw; height: 100dvh; max-width: none; max-height: none;
  margin: 0; background: transparent; border: 0;
  display: grid; grid-template-columns: 1fr clamp(26rem, 31vw, 32rem); }
#dialogue::backdrop { background: linear-gradient(90deg, #0c151933 30%, #0c1519b3); }
#journal.book::backdrop, #ship-map-dialog::backdrop, #options::backdrop {
  background: #0c151966; -webkit-backdrop-filter: blur(6px) brightness(.45); backdrop-filter: blur(6px) brightness(.45); }
@media (max-width: 760px), (max-height: 520px) {   /* rail → bottom sheet; portrait hidden (as today) */ }
```

**Z-index tokens.** `stage.js` already uses up to 259 (`.stage-pin` 257, edge 258, veil 259). Define `--z-hud: 300; --z-caption: 310; --z-toast: 320`. Dialogs use the top layer and need no z-index.

**JS touch points (small).**
- `scene.js`: tooltip safe rect, caption subject name, `data-layer`.
- `player.js:status()`: show/hide the caption and keep `#message` as the single live region.
- `audio.js`: mount `#sound-toggle` into `.hud-dock` (it is created at runtime around `audio.js:240`).
- `stage.js`: safe-width FOV in `syncSize()`, and a `pause()`/`resume()` used while Journal, Map or Options are open.
- `journal.js`: Phase 3b spread rendering.
- New, about 40 lines: `hud.js` for the Menu drawer, toasts and `Space`-reveal.

Backend: **no change.** The engine still owns every state change. The HUD only renders `result.view`, `result.journal` and `result.events`.

### 4.6 Tokens, typography, motion

**Surfaces: "glass for the moment, paper for the record."**

| Token | Value | Use |
|---|---|---|
| `--ink-900` | `#0c1519` | letterbox, scrims, backdrop tint |
| `--ink-800` / `--ink-700` | `#111c21` / `#18262b` | solid fallbacks |
| `--glass` | `rgb(12 21 25 / .82)` | HUD pill, dock, caption, rail, toast |
| `--glass-blur` | `blur(10px) saturate(1.1)` | same surfaces |
| `--on-glass` / `--on-glass-muted` | `#efe7d6` / `#b9c2bb` | text on glass |
| `--paper` / `--paper-2` / `--rule` | `#f3efe2` / `#e9e2cf` / `#b9b9a6` | Journal, case record, ending card |
| `--ink-text` | `#183337` | text on paper |
| `--brass` / `--brass-hi` | `#bc9058` / `#f4d284` | hairlines, focus, hover glow, badges |
| `--noted` | `#7fa697` | inspected ring, read marks |
| `--alert` | `#c7682e` | errors, locked |
| `--gutter` | `clamp(16px, 1.7vw, 32px)` | HUD inset (title-safe) |

Contrast check: `#efe7d6` on `--glass` over the brightest mess-hall wall is ≈ 9.8:1, and brass on ink-900 is ≈ 6.4:1. Under `prefers-contrast: more`, glass alpha goes to 1.0 and the blur is dropped.

**Typography.** Vendor offline `.woff2` files into `frontend/static/vendor/fonts/` with `font-display: swap`, Latin subset, and a total budget of about 250 KB. All three families are SIL OFL.

| Role | Family | Size at 1440 |
|---|---|---|
| Display (room title card, speaker name, Journal titles) | **Instrument Serif** 400 / italic (already named in the backlog) | 30–56 px, `letter-spacing: -.02em` |
| Reading (caption, NPC lines, Journal body) | **Source Serif 4** variable (opsz 8–60, wght 400–600). This is the new addition: Instrument Serif is a display face and tires the eye in paragraphs. | 20/30 px caption, 20/28 rail, 19/29 Journal |
| Labels (eyebrows, deck, keycaps, badges) | **IBM Plex Mono** 500/600 | 11–12 px, uppercase, `.1em` tracking |
| Controls (buttons, composer, player lines) | `system-ui` (no download) | 14–16 px |

**Motion** (all `ease-out`; everything also works without animation):

| Element | Motion | Reduced motion |
|---|---|---|
| Room change | existing 180 ms ink veil | none (instant) |
| Title card → pill | fade in 240 ms, hold 1.4 s, shrink 300 ms | pill only |
| Caption | rise 8 px + fade, 180 ms; out 120 ms | fade ≤ 100 ms |
| Rail | slide 24 px + fade, 240 ms; portrait fade 300 ms | fade only |
| Journal / Map | scale .985 → 1 + fade 220 ms; backdrop blur fades in | fade only |
| Journal badge | one 600 ms pulse per new entry | static badge |
| Idle markers | 4 s breathe 40 → 55 % | static 45 % |

**Performance guard.** `backdrop-filter` over a canvas that repaints every frame can cost frames on integrated GPUs. Pause the stage render loop while Journal, Map or Options are open (static last frame), keep the blurred areas small during explore (pill, dock and caption only), and check the existing 60-FPS evidence at 1440×900 in Phase 1.

### 4.7 Keyboard and accessibility

| Key | Context | Action |
|---|---|---|
| `M` | no input focused, no modal except Map | toggle Ship Map (exists in `player.js:329` / `map.js:197`) |
| `J` | no input focused | toggle Journal (exists in `journal.js:320`) |
| `Esc` | modal open | close the top layer (native `<dialog>`); in dialogue = Leave |
| `Esc` | explore with caption open | dismiss caption |
| `Esc` | explore with nothing open | open Options drawer |
| `Space` (hold) | explore, focus on body/stage, not on a button/input | reveal all hotspot nameplates; release hides |
| `1–9` | dialogue with Topics/Evidence open and focus not in `#question` | choose option *n* |
| `1–4` | Journal open | Evidence / Statements / Leads / Compare |
| `?` | explore | Controls & help sheet (absorbs the old `.legend`) |
| `Tab` / `Shift+Tab` | everywhere | **native focus order only** (HUD → hotspots left-to-right → exits → caption) |

All shortcuts ignore events with modifiers, `isComposing`, or focus inside `input`/`textarea`, matching the current `journal.js` guard. Each shortcut is declared with `aria-keyshortcuts` and listed in Help.

- **Live regions.** `#message` stays the single polite atomic status for observations and errors. `#arrival` announces room changes; the visual arrival message is deduped so it is not read twice. `#spoken` stays the dialogue log. Toasts use one polite `#toasts` region. Nothing steals focus except opening dialogs (native `showModal`, which makes the rest inert).
- **Focus.** After inspect, focus stays on the hotspot (current behaviour). Caption buttons are next in order. Closing any dialog returns focus to its opener (already done in journal/map). Visible `:focus-visible` uses a 3 px `--brass-hi` outline everywhere.
- **Targets.** HUD glyphs are 40×40. Exit chips are ≥ 32 px tall. Hotspot hit areas are the projected art regions, not the 9 px dot (WCAG 2.5.8).
- **Not colour-only.** Inspected = hollow ring **and** the "· noted" label suffix. Locked = lock glyph **and** `aria-label "Locked exit to…"` plus `aria-description` (the `map.js` pattern).
- **Text size.** The Menu M/L sets `--ui-scale` (1 / 1.15) on `:root`, and every type size multiplies by it.

### 4.8 Test-compatibility contract

These ids, classes and roles **must survive unchanged** (from the current `tests/test_frontend_*.py`):

`.scene`, `.scene canvas`, `.eye-level-room canvas`, `.scene.traversal-map-room`, `#room-image`, `#hotspots`, `button.hotspot[data-action][data-target]` with `.symbol` and `.hotspot-label`, `.stage-edge`, `.stage-pin[data-npc]`, `#people [data-npc]` (must stay **visible and clickable**), `#turn` text, `#message` text, `body[data-mode=ready|busy]`, `#ship-map-open`, `#ship-map-dialog`, `.ship-map-img|current|station`, `.journal-open`, `#close-journal`, `[data-section=…]`, `#compare-open`, `.index-entry`, `#dialogue`, `#speaker-name`, `#present-case`, `#reaction`, `#case-next`, `#decision-confirm`, accessible names `Inspect ‹name›`, radio names = suspect names, Journal link names; keys `Escape`, `Tab`, `m`, `Enter`.

Expected test edits (≈ 4 lines):
- `.masthead .journal-open` → `.hud-dock .journal-open` (2 uses in `test_frontend_journal_tabs.py`).
- Stage geometry tests that read `.scene` / `.symbol` bounding boxes (`test_frontend_stage.py:404-721`) keep working because they are relative to `.scene`, but their viewport size must be pinned. Re-run them at 1280×720 and 1440×900.
- `#turn` assertions need `#turn` to exist in the DOM. It may sit in the Journal header and Menu but must not be removed.

New tests to add: caption appears on inspect and `Esc` dismisses it; `Space` hold reveals `.hotspot-label` popovers; the `.stage-edge` chip lies **inside** the `.scene` bounds; the dock is reachable by `Tab`; the Options drawer opens on `Esc` from explore; no element overflows the viewport at 1280×720 / 1440×900 / 1920×1080.

### 4.9 Phased implementation plan (3 PRs into `dev`, branch `feature/visuals-hud-*`)

**Phase 1: Core viewport and HUD shell** (`index.html`, `scene.css`, `scene.js`, `stage.js`, `audio.js`, new `hud.js`)
1. Full-bleed `.game` / `.scene` in WebGL mode, 16:9 letterbox fallback, safe-width camera FOV, scrims.
2. Replace masthead and location bar with the glass room pill (+ deck ticks + roster) and the 4-glyph dock. Move `#sound-toggle` into the dock.
3. Move exit chips inside the frame (bottom exit strip). Delete `.legend` from view (it moves to Help).
4. Options drawer (`#options`) with New investigation, Sound, Fullscreen, Help. `Esc` opens it from explore.
5. Vendor the three font families. Add tokens.
*Accept when:* the 46 tests pass after the ≈ 4-line selector edits; art ≥ 95 % at rest at 1440×900; 0 console errors; FPS evidence screenshot at 1440×900 / 1280×720 / 1920×1080 (logged in `docs/prompt-log/game-visuals/`).

**Phase 2: Observation, dialogue and hotspot polish** (`scene.css`, `scene.js`, `player.js`, `dialogue.css`, `dialogue.js`)
1. Caption card with object-name eyebrow, lifecycle and error/recovery states. Retire `aside.observation`.
2. Hotspot states (idle breathe, hover tint via `--clip-poly`, inspected ring, verb cursors, nameplate verbs, safe-rect clamping) and `Space` reveal.
3. Dialogue rail: transparent full-viewport `#dialogue` grid, RGBA portrait staged in the room, numbered options with `1–9`. Remove the scene-squeeze rule.
4. Toasts for new Journal entries and the badge pulse. Turn the temporary-save banner into a toast.
5. *(Optional)* session notes log in the caption.

**Phase 3: Journal, Map and accusation climax** (`journal.css`, `journal.js`, `map.css`, `case.css`, `case.js`)
1. 3a: Journal restyled as a paper book over the blurred, paused stage, with ribbon bookmarks and `1–4`. 3b: two-page spread with Compare across both pages.
2. Ship Map on the same backdrop and chart styling; room pill opens it.
3. Captain's record spread for `#case-file` with portrait suspect cards. `#ending` full-bleed once the P1 title/ending illustrations land.
4. Reduced-motion and `prefers-contrast` sweep, and the new tests from §4.8.

Each phase ends with screenshots in `docs/prompt-log/game-visuals/img/` and a prompt-log entry (AGENTS.md §8).

---

## 5. Canon and ownership checks

- All visible names and text come from the engine (`result.view`, `result.journal`, `result.message`, `locked_text`). The UI invents no labels for objects, rooms or people.
- No win-condition, flag, or "case strength" display. The Captain's record lists only what the player has collected, as today.
- The optional notes log and the reveal toggle are **UI-only state** (per-tab memory / `localStorage` preference). They never reach `/action` or NPC prompts.
- The accusation entry point stays where it is (Sarah's conversation). The full accusation and ending flow is still **TBD in canon**, so this proposal only restyles it.

## 6. Decisions for you (one per line; my recommendation first)

1. **Direction.** *Rec.:* A+B hybrid (§4). Alternatives: pure A (cheapest, weaker chat), pure B (one surface, covers the right third on every inspect), C (frame plus new art, most chrome).
2. **Camera on 16:10 fullscreen.** *Rec.:* safe-width with ≤ 6 % overscan under scrims (small `stage.js` change). Alternative: keep the current fixed-height FOV, which crops 25 % of the painting width on 1440×900 fullscreen and risks clipping edge doors.
3. **Accuse placement.** *Rec.:* keep it diegetic (Captain's conversation only), matching canon's "present to Sarah" and the TBD flow. Alternative: an extra "Case" item in the Menu that tells the player to find the captain. A global Accuse button is **not** recommended: it invites premature guesses and bypasses the staged climax.
4. **Turn counter.** *Rec.:* Journal header + Menu only. Alternative: a small `T3` inside the room pill. This depends on whether turns ever gate anything, which is not decided in the bibles.
5. **Reading font.** *Rec.:* add Source Serif 4 (≈ 100 KB subset). Alternative: Instrument Serif for display plus the Georgia fallback for body, with no extra file but less control.
6. **Idle markers default.** *Rec.:* subtle breathing dots plus `Space` reveal plus a Menu option. Alternatives: hidden until hover (purist, risks pixel hunting in the demo) or always-on labels (accessible but cluttered).
7. **Session notes log.** *Rec.:* yes, Phase 2 optional, UI-only. Alternative: none (the Journal is the only record).

## Sources

- Disco Elysium dialogue column: [Kotaku][de-kotaku], [GameSpot][de-gamespot], [80.lv UI article][de-80lv]
- Pentiment typography and material UI: [PC Gamer][pent-pcg], [Lettermatic][pent-lm]
- Golden Idol explore/think modes and testing: [Thinky Games][gi-thinky], [Game Developer][gi-gd]
- Hotspot highlighting and accessibility: [MobyGames hotspot highlighting][moby-hl], [Game Accessibility Guidelines][gag], [Bethesda: Indiana Jones accessibility guide][bethesda]
- Web platform: WCAG 2.2 (2.1.1 Keyboard, 2.2.1 Timing Adjustable, 2.4.3 Focus Order, 2.5.8 Target Size); MDN `<dialog>` / `::backdrop` / `popover` / `backdrop-filter`.

Analysis of Obra Dinn, Lorelei, Blue Prince, Her Story, Roottrees, Shadows of Doubt, Citizen Sleeper, Kentucky Route Zero, Norco, Ace Attorney, AI: The Somnium Files and Paradise Killer is based on genre knowledge of their released interfaces, not on new primary sources fetched for this task.

[de-kotaku]: https://kotaku.com/disco-elysiums-dialogue-system-is-as-addictive-as-any-s-1841046831
[de-gamespot]: https://gamespot.com/articles/how-the-feature-that-almost-sunk-disco-elysium-was/1100-6472676/
[de-80lv]: https://80.lv/articles/disco-elysium-working-on-ui-design
[pent-pcg]: https://pcgamer.com/how-pentiments-hand-crafted-fonts-give-pen-and-ink-a-voice
[pent-lm]: https://lettermatic.com/custom/pentiment
[gi-thinky]: https://thinkygames.com/games/the-case-of-the-golden-idol/
[gi-gd]: https://www.gamedeveloper.com/road-to-igf-2023/-the-case-of-the-golden-idol-i-used-frequent-testing-to-improve-its-mystery-solving
[moby-hl]: https://mobygames.com/group/17620/game-feature-hotspot-highlighting
[gag]: https://gameaccessibilityguidelines.com/?p=2854
[bethesda]: https://bethesda.net/en/article/7DI9BqNzgCUJOEXL9JqGLi/indiana-jones-and-the-great-circle-accessibility-guide
