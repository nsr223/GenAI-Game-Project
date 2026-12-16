# Asset prompt changelog

## Ink-and-wash style lock

The first option study is in [the original prompt log](style/CHANGELOG.md). Production v1 starts a fresh series against the approved secured-ship brief. The first paragraph of all six production prompts is the shared style block v2. Each row links the exact generator input and original output.

| Asset | Version | Drawing reference | Reason from the visible image | Selection |
| --- | --- | --- | --- | --- |
| Mess hall | [v1](rooms/mess_hall/v1.md) | [Option v1](style/ink-wash/mess_hall/v1.webp) | The option shows casters, loose mugs, similarly mottled wood and steel, and bright fittings across the frame. The option screen also shows a kink in the extended tabletop. Establish the secured, dim production baseline. | [PNG](rooms/mess_hall/v1.webp). The rail, fixed base and straight table read clearly. Slanting lines in the exit pane suggest exterior rain. |
| Thomas Blake | [v1](characters/thomas_blake/v1.md) | [Option v1](style/ink-wash/thomas_blake/v1.webp) | The source cuts sleeves and torso above the waist. Retain the face and pull back to the belt so the panel can occlude the waist naturally. | [Final source](characters/thomas_blake/v1.webp). Open jacket, left-side light and eyes turned toward the auditor survive the smaller crop. |
| Bridge | [v1](rooms/bridge/v1.md) | [Production mess hall v1](rooms/mess_hall/v1.webp) | The warm wall and secured worktop read together in the mess. Test the same light and pen marks on five separate instruments/fixtures and a stair door. | [PNG](rooms/bridge/v1.webp). The log terminal is small but separate. The door inset repeats the slanted glass marks from the sea windows. |
| Sarah Morgan | [v1](characters/sarah_morgan/v1.md) | [Production Thomas v1](characters/thomas_blake/v1.webp) | Thomas's open lapels and wavy hair establish a narrow outline. Test the same scale and lighting on a sturdier captain with a high zipped collar and cropped curls. | [Final source](characters/sarah_morgan/v1.webp). Broad shoulders, raised collar and warm cheek read at dialogue size. |
| Mess hall | [v2](rooms/mess_hall/v2.md) | [Production v1](rooms/mess_hall/v1.webp) | Rain-like diagonal lines in the far-right pane suggest an exterior route. Change only the view through that pane to the main corridor wall and rail. | [Final source](rooms/mess_hall/v2.webp). Horizontal rail visible. The gale remains at the sink window. |
| Bridge | [v2](rooms/bridge/v2.md) | [Production v1](rooms/bridge/v1.webp) | The stair door's glazed inset carries the same diagonal marks as the bridge windows. Change only the view through the inset to an interior landing wall and rail. | [Final source](rooms/bridge/v2.webp). The door leads inboard. Weather glass and console spacing are intact. |

Six ImageGen outputs. The four runtime WebPs are resized encodings of the selected PNGs. Browser screenshots and inspection sheets are proof exports. See the [acceptance observations](../../docs/prompt-log/game-visuals/evidence/07-build-report.md).

## Review after the run (not accepted)

| Asset | Failure seen | Cause in the prompt | Next change |
|---|---|---|---|
| Mess hall v2 | Cold and empty although living spaces are warm (World §7.1); mean luminance 0.09 against 0.31 in the option the team chose | The brief asked for "clearly lower" luminance and darker corners | Warm, lighter living rooms with a brightness range per room |
| Bridge v2 | Same lamp, door and viewpoint as the mess hall | The mess hall was the reference image; lamp left, door far right and quiet left quarter were repeated in words | Own viewpoint, light and dominant form; no finished room as reference |
| Sarah Morgan v1 | Same framing, similar pose and gaze as Thomas | Thomas's portrait was the reference; the pose was hardly described | Own silhouette, posture, hands and gaze |
| Style block v2 | Every room and person inherits one lamp and one lens | Camera and light were part of the repeated block | Block reduced to line, paper, wash and finish |

## Proposed identity sheets

Four built-in ImageGen outputs drawn from words. The four inputs share a 34-word first paragraph about marks and materials. Both v2 sheets are selected for team review. [Check results](../../docs/prompt-log/game-visuals/evidence/09-build-report.md).

| Sheet and input | Output | Visible flaw that prompted this version | Likely cause | Change |
|---|---|---|---|---|
| [People v1](concepts/people/v1.md) | [WebP](concepts/people/v1.webp) | Earlier Thomas and Sarah shared framing, posture and gaze. | One portrait supplied the visual reference for the next. | Draw six separate gestures and face structures on blank paper from the selected draft. |
| [Rooms v1](concepts/rooms/v1.md) | [WebP](concepts/rooms/v1.webp) | Earlier bridge and mess repeated a lamp, viewpoint and exit placement. | The previous room and common lighting directions anchored the composition. | Give each room its own viewpoint, depth, silhouette, local light and value. |
| [Rooms v2](concepts/rooms/v2.md) | [WebP](concepts/rooms/v2.webp) | Quarters, editing and workshop measured 0.185, 0.050 and 0.094. Dense surface rendering and repeated ceiling fixtures competed with the forms. | Numeric targets gave less guidance than words such as “dark indigo” and “dense gunmetal.” | Specify the area and colour of lighter surfaces, simplify marks, strengthen the editing desk angle and retain four cabin doors per side. Mess overshot to 0.333. |
| [People v2](concepts/people/v2.md) | [WebP](concepts/people/v2.webp) | Daniel's back met the sheet edge. Warm modelling across the six faces obscured some of the intended light directions. | The figures occupied most of their cells and light instructions seldom said where shadow fell. | Request larger margins and draw the specific lit and shaded planes on each face. Daniel now fits, and Sarah's cool rim separates her from Thomas's warmer lower face. |

### Review after the run (identities accepted as a basis for comments, not as final looks)

| Sheet | Failure seen | Cause | Next change |
|---|---|---|---|
| Rooms: workshop | A spoked flywheel reads as a steam engine; canon equipment is contemporary (World §7.1) | The draft says "spoked pump flywheel" | A modern pump or generator part with the same large, readable shape |
| Rooms: bridge | A row of about nine consoles and three chairs; canon says compact | The draft names a viewpoint but no size | Two stations, close walls |
| Rooms: dry lab | A neat sine wave on one display; monitors, terminals and shelf of World 3.3 missing | "One long display with a thin tide trace" | Keep the stillness, use ordinary screens with uneven data, show the canon workstations |
| Rooms: all | Brown blotches on walls and metal again; canon says well maintained | Nothing in the prompt limits wear | State where wear may appear, and nowhere else |
| Rooms: crew quarters | Two regular rows of doors, although this default was banned in text | The eight-door check outweighed the staggered recesses | Recessed doors drawn explicitly, doors still all reachable |
| People: Thomas, Daniel | Light from below, which can look sinister | The prompts assigned light directions only to differ | No light from below on faces; nobody looks guilty |
| People: Sarah | Looks upward and away, reads as haughty rather than listening | "Turns one ear" drawn as a full profile | Three-quarter view, eyes near the player |
| People: Maya | Reads as very young for an accomplished scientist | The prompt gave no age | State an age for every person |

## Remaining dialogue sprites (prompts ready, images pending)

The dialogue panel still shows a silhouette for Maya, Daniel, Olivia and Lucas. These four prompts start from the accepted identity basis in [People v2](concepts/people/v2.md) and apply the fixes listed in the review above. The first paragraph is the same 34-word block as the identity sheets (line, paper, wash, finish; no camera or lamp). Each prompt gets only that person's crop of [People v2](concepts/people/v2.webp) as identity reference, never a finished portrait, so no pose or framing is inherited from Thomas or Sarah. Looks remain PROPOSED until the team signs off on the concept sheet.

| Asset | Version | Identity reference | Reason from the review | Selection |
| --- | --- | --- | --- | --- |
| Maya Chen | [v1](characters/maya_chen/v1.md) → [v2](characters/maya_chen/v2.md) | Maya crop, People v2 | "Reads as very young": state an age (about 33) and add tiredness under the eyes. Keep her diagram-tracing hand as her own gesture, now aimed at the listener. Warm and patient; nothing in face or light suggests guilt. | [Final source](characters/maya_chen/v2.webp) (runtime `480×525` RGBA WebP, 63.4 KB; passed first try, [sheet](../../docs/prompt-log/game-visuals/img/27d-portraits-sheet.webp)) |
| Daniel Reyes | [v1](characters/daniel_reyes/v1.md) → [v2](characters/daniel_reyes/v2.md) | Daniel crop, People v2 | "Light from below can look sinister": light now from screen-right and above. The steel pipe coupling is removed, because a compact metal object in his hands could read as a clue. His touch-habit becomes a thumb working at grease on his knuckles. | [Final source](characters/daniel_reyes/v2.webp) (runtime `480×525` RGBA WebP, 66.8 KB; empty hands verified, passed first try) |
| Olivia Hart | [v1](characters/olivia_hart/v1.md) → [v2](characters/olivia_hart/v2.md) | Olivia crop, People v2 | Keeps her accepted crossed-forearm posture and side light. Age stated (about 45). Stethoscope, medical symbols and red cross excluded (props rule; protected emblem). | [Final source](characters/olivia_hart/v2.webp) (runtime `480×525` RGBA WebP, 57.2 KB; passed first try) |
| Lucas Weber | [v1](characters/lucas_weber/v1.md) → [v2](characters/lucas_weber/v2.md) | Lucas crop, People v2 | Keeps the framing gesture, but the raised hand must stay inside the sprite margin. Age stated (about 27). No camera, so the gesture carries his job without a prop. | [Final source](characters/lucas_weber/v2.webp) (runtime `480×525` RGBA WebP, 59.2 KB; fingertips inside frame, passed first try) |

Each of the four has its own silhouette against the two finished sprites: Thomas has an open V jacket and a straight stance, Sarah a closed high collar and level shoulders. Maya leans forward with one raised hand, Daniel rounds his shoulders over low hands, Olivia makes a horizontal arm oval, Lucas twists away with a high hand. Run-time target as for Thomas and Sarah: 480 × 525 WebP with true alpha in `frontend/static/art/characters/<id>.webp`.

### Pre-run review of the v1 sprite prompts → v2 (no images generated yet)

v1 was checked against the two accepted sprites and against known generator behaviour before spending any generations. Measured on the final Thomas and Sarah WebPs (480 × 525): hair top 2–4 px below the edge, waist crop at 518–524 px, head about 106–137 px wide (≈ 28 % of the width), figure spanning 77–89 % of the width.

| Asset | Version | Problem found in v1 | Cause in the prompt | Change in v2 |
| --- | --- | --- | --- | --- |
| All four | [Maya v2](characters/maya_chen/v2.md), [Daniel v2](characters/daniel_reyes/v2.md), [Olivia v2](characters/olivia_hart/v2.md), [Lucas v2](characters/lucas_weber/v2.md) | Would come out smaller than Thomas and Sarah in the same panel | "A small transparent margin on every side" with no scale; the finals fill the canvas | Scale stated in words that survive any canvas size: hair just below the top edge, head about a quarter of the width, shoulders across most of it. Square canvas, cropped to 480 × 525 afterwards. |
| All four | v2 | Risk of copying the sketchiness of the concept sheet | The concept sheet asked for "hardly any marks" and a few thin washes; v1 used it as the only reference | Take face, hair and colours from the crop but draw "a finished dialogue portrait: more resolved face and hands than the sketch". |
| All four | v2 | Long "No …" list at the end (12–14 items) | Image models often draw what a negative names; a long list also dilutes the prompt | Background stated positively ("empty transparent background"); a short "Exclude" list of only the items that matter for each person. |
| All four | v2 | One dense paragraph mixed identity, pose, light and framing | Hard to edit one aspect without touching the others, and hard to compare versions | Fixed order with labels: identity, Pose, Light, Framing, background. Later versions can change one line and log it. |
| Maya | v2 | "Warm and patient, no smile and no frown" asks for warmth and forbids its usual sign | Contradictory expression words | "A quiet, tired warmth around the eyes, lips relaxed": warmth without a smile that could read as smug. |
| Daniel | v2 | "Draw a new pose without the pipe coupling" still names the object | Mentioning the coupling invites it back | Asks for "empty hands"; tools and metal objects only in Exclude. |
| Lucas | v2 | The raised L-hand is the part most likely to be cut by the edge | Hand position given relative to the eye line, not the canvas | Hand beside the shoulder, "fingertips clear of the edge". |

## Music and sound (v1 and v2)

Generated locally with the open models the course recommends: **MusicGen** (`facebook/musicgen-small`, music) and **AudioLDM** (`cvssp/audioldm-s-full-v2`, ambience and effects), seed 1, on CPU. The scripts, both prompt specs and the measurement tool are in [`docs/prompt-log/audio/`](../../docs/prompt-log/audio/). Each generation has its own file in `music/<id>/vN.md` or `sfx/<id>/vN.md` with the exact prompt, settings and result. Selected files are in `frontend/static/audio/`, listed in its `audio.json`.

**How results were judged.** Nobody listened to v1 inside the game yet. Every clip was measured instead: loudness (RMS, peak), loudness spread over time, energy share per frequency band, spectral flatness (hiss-like near 1, tonal near 0), plus a spectrogram ([v1](../../docs/prompt-log/audio/img/01-spectrograms-v1.webp), [v2](../../docs/prompt-log/audio/img/02-spectrograms-v2.webp)). A clip was rejected when the numbers contradicted the World Bible audio direction (§7.2): constant low hums, audible but not fatiguing, dialogue stays audible. **Please listen and overrule.**

| Asset | Version | What the measurement showed | Cause in the prompt | Change | Selection |
| --- | --- | --- | --- | --- | --- |
| Title theme | [v1](music/title_theme/v1.md) | Tonal, sparse, no drums | — | — | Selected |
| Investigation loop | [v1](music/investigation_loop/v1.md) | Low, steady, quiet; fits under dialogue | — | — | Selected, made into a seamless loop |
| Accusation | [v1](music/accusation/v1.md) | Fast broadband ticking through the whole clip; abrupt cut at 28 s | "insistent", "deep timpani hits", 90 bpm | Slower, softer percussion, "restrained", "no fast percussion" | Rejected |
| Accusation | [v2](music/accusation/v2.md) | Smooth, low, no ticking | — | — | Selected |
| Ending | [v1](music/ending/v1.md) | Calm, tonal piano and strings | — | — | Selected |
| Storm (window) | [v1](sfx/storm_window/v1.md) | Steady rain and wind with gusts | — | — | Selected, base layer in every room |
| Ship hum | [v1](sfx/ship_hum/v1.md) | 99 % below 200 Hz, steady | — | — | Selected, base layer in every room |
| Wet lab | [v1](sfx/wet_lab/v1.md) | Flat hiss with whistling tones | Nothing said the hum should be low or gentle | "low steady", "gentle", "muffled"; negative "hiss, whine" | Rejected |
| Wet lab | [v2](sfx/wet_lab/v2.md) | Low pump hum with a regular stroke | — | — | Selected |
| Dry lab | [v1](sfx/dry_lab/v1.md) | Almost silent (-71 dBFS) | "Quiet" and "soft" taken literally | Steady fans, no "quiet"; negative "silence" | Rejected |
| Dry lab | [v2](sfx/dry_lab/v2.md) | Audible, but bright fan hiss | Fan noise is broadband by nature | 2.5 kHz low-pass in post instead of a third generation | Selected |
| Bridge | [v1](sfx/bridge/v1.md) | Radio static, crackle bursts, wind | — | — | Selected |
| Workshop | [v1](sfx/engineering_workshop/v1.md) | Dense grinding, 90 % above 1 kHz | "tools clanking" drew grinding/cutting noise | "steady low rumble … occasional metal clank"; negative "grinding" | Rejected |
| Workshop | [v2](sfx/engineering_workshop/v2.md) | Low rumble, regular clank | — | — | Selected, also used for the engine room |
| Mess hall | [v1](sfx/mess_hall/v1.md) | Rain texture with small clinks, quieter | — | — | Selected |
| Steel door | [v1](sfx/door_steel/v1.md) | Four door events in one clip | 5 s and "opening and closing" invite several events | "A single … closing", 3 s | Rejected |
| Steel door | [v2](sfx/door_steel/v2.md) | One heavy slam | — | Cut to 1.6 s | Selected |
| Footsteps | [v1](sfx/footsteps_metal/v1.md) | Even steps with metallic ring | — | Cut to 2.5 s | Selected |
| Page turn | [v1](sfx/page_turn/v1.md) | Two paper rustles | — | First rustle only, 1.0 s | Selected |

Nineteen generations, five rejected. Not yet made: voices (TTS) and a room layer for the medical bay, crew quarters and editing room (they play the base layers only).

## Music and sound, round 2 (28 Nov): new title theme, thinking hum, events and remaining rooms

Team feedback on round 1: everything kept except the title theme, which should be **more exciting**. New requests: a "Hmmm" while NPCs think, a sound when the accusation opens, and the remaining effects and room layers. Same tools and measurements as round 1 (spectrograms: [batch 2](../../docs/prompt-log/audio/img/03-spectrograms-batch2.webp), [locked hint v2](../../docs/prompt-log/audio/img/04-locked-hint-v2.webp), [hum takes](../../docs/prompt-log/audio/img/05-thinking-hum-takes.webp)), plus **Bark** (`suno/bark-small`) for the hum. All sounds are now **wired into the player UI** (`frontend/static/audio.js`), with a "Sound on/off" button.

| Asset | Version | What the measurement showed | Cause / reason | Change | Selection |
| --- | --- | --- | --- | --- | --- |
| Title theme | [v2](music/title_theme/v2.md) | Regular drum hits at ~120 bpm, denser after 17 s | v1 asked for "slow, sparse, no drums" | Driving strings, drums, brass, 120 bpm | **Selected**, replaces v1 |
| Title theme | [v3](music/title_theme/v3.md) | Wall of fast ticks, 9 dB louder | Same prompt, seed 2: checks whether v2 was luck | — | Rejected |
| Thinking hum | [v1](voice/thinking_hum/v1.md) | Six takes; two have a steady 1.5–2.9 s hum | Bark often breathes or trails off | Loop cut from the steady part | Selected, then replaced |
| Thinking hum | [v2](voice/thinking_hum/v2.md) | Listening feedback: "doesn't sound like thinking". v1 picked the *steadiest* pitch, i.e. a held note | Wrong selection rule | Five thinking phrases, pick by pitch **glide**, short whole clips in random order with pauses, own voice per male suspect | **Selected**: 6 female, 2 each for Daniel, Thomas, Lucas |
| Accusation sting | [v1](music/accusation_sting/v1.md) | One hit and decay, unrelated burst at 5.85 s | — | Cut at 4.5 s | Selected |
| Evidence found | [v1](music/evidence_found/v1.md) | Three bell-like notes | — | First 1.9 s | Selected (not triggered yet, see below) |
| Locked hint | [v1](sfx/locked_hint/v1.md) | Silent | Too abstract for AudioLDM | Concrete source, negative "silence" | Rejected |
| Locked hint | [v2](sfx/locked_hint/v2.md) | Rolling rumble, not one knock | — | First 0.4 s as a thump | Selected (not triggered yet) |
| Medical bay | [v1](sfx/medical_bay/v1.md) | Hum under bright hiss | Same as dry lab v2 | 2 kHz low-pass | Selected |
| Editing room | [v1](sfx/editing_room/v1.md) | Hum with 4–6 kHz whine | — | 3 kHz low-pass | Selected |
| Crew quarters | [v1](sfx/crew_quarters/v1.md) | Rain ticks and creaks | — | — | Selected, also all cabins |
| Aft work deck | [v1](sfx/aft_work_deck/v1.md) | Wind and wave swells | — | Loudest room layer (outdoors) | Selected |
| Thunder | [v1](sfx/thunder/v1.md) | Rumble with cracks | — | — | Selected (not triggered yet) |
| Radio crackle | [v1](sfx/radio_crackle/v1.md) | Band-limited static | — | First 1.4 s | Selected (not triggered yet) |
| Hull groan | [v1](sfx/hull_groan/v1.md) | Low straining drone | No sharp clunk on purpose: could hint at the 23:10 cover fall | — | Selected (not triggered yet) |

**Considered and not made:** a spoken "Whodunit?" when the accusation opens. The thinking hum is already the one comic touch; the accusation is the climax of a real death, so it gets an orchestral sting instead. Easy to add later if the team wants it.

**Triggered automatically** (audio.js watches the UI): title → investigation music, room ambience, footsteps on room change, thinking hum, accusation sting and music, journal page turn, ending music. **Not triggered yet**, because the UI does not show these moments clearly: evidence found, locked hint, thunder, radio, hull groan. Call `window.gameAudio.play("evidence_found")` etc. where the frontend knows the event happened.

Sixteen new generations (title 2, hum 6, effects 8 + 1 retry), five rejected; thinking hum v2 added 32 takes, 20 rejected. Round 1 + 2: 69 generations, 30 rejected.

## Music and sound, round 3 (28 Nov): every remaining silent moment

Request: add everything still missing apart from character voices (the TTS voices are another workstream). Same tools and measurements ([spectrograms](../../docs/prompt-log/audio/img/06-spectrograms-round3.webp), [drawer v2](../../docs/prompt-log/audio/img/07-drawer-v2.webp)).

| Asset | Version | What the measurement showed | Cause / reason | Change | Selection |
| --- | --- | --- | --- | --- | --- |
| Present-evidence sting | [v1](music/present_evidence/v1.md) | 2.9 s drone, then the hit | — | Keep 1 s build + hit | Selected |
| Opening swell | [v1](music/opening_swell/v1.md) | Low swell into a deep note | Non-diegetic: a knock or alarm would invent a story event (Maik's opening cuts from Sarah's briefing to Room B) | — | Selected |
| Wrong ending | [v1](music/ending_wrong/v1.md) | Dissonant, then a sparse drone | Solved and failed endings had the same calm music | — | Selected |
| Pen scratch | [v1](sfx/pen_scratch/v1.md) | Scratch strokes with gaps | — | 1.2 s | Selected |
| Chair scrape | [v1](sfx/chair_scrape/v1.md) | Mid-range scrape | — | 1.0 s | Selected |
| Inspect: paper | [v1](sfx/inspect_paper/v1.md) | Rustle bursts | — | 1.0 s | Selected |
| Inspect: drawer | [v1](sfx/inspect_drawer/v1.md) | Perfectly steady hiss | "Sliding open" gave AudioLDM no shape | Motion and end named, negative "white noise" | Rejected |
| Inspect: drawer | [v2](sfx/inspect_drawer/v2.md) | Low roll with clunks | — | 0.9 s | Selected |
| Inspect: device | [v1](sfx/inspect_device/v1.md) | Hum with many button clicks | — | 1.2 s | Selected |
| UI click | [v1](sfx/ui_click/v1.md) | Held tone after a short onset | AudioLDM fills the whole duration | One 70 ms click cut from inspect_device | Rejected; replaced |

**Already-made sounds now used:** thunder, hull groan and radio crackle play as **random events** (every 25–60 s, weighted by room: thunder louder on the bridge and aft deck and muffled below, hull groans mostly on deck 1, radio only near the bridge). Silent while someone is thinking and after the ending. The evidence chime and locked thump from round 2 are now triggered too.

**Code changes outside audio** (needed to know what happened in the game):
- `frontend/server.py`: responses carry `outcome` (`"substantiated"`, `"inconclusive"` or `null`). It names only an ending whose text the player already sees, and stays `null` for every failed accusation that lets play continue, so failed accusations stay indistinguishable. `tests/test_frontend_accusation.py` now expects the field, and a new test checks exactly that.
- `frontend/static/case.js`: one line, `ending.dataset.outcome`, to pick the ending music.
- `frontend/static/player.js`: one line, dispatching a `game:result` event after each render, so audio.js hears new evidence, statements and leads.
- `frontend/static/dialogue.js`: one line playing the sting when evidence is shown.
Everything else (inspect sounds by object name, locked exits, menu clicks, chair, opening) is handled in audio.js by watching clicks and dialogs.

**Checked** in headless Chrome ([`ui_test2.py`](../../docs/prompt-log/audio/ui_test2.py), fake LLM, random-event interval shortened to 2–4 s for the test): title and three ambience layers at start; paper sound on the desk; thunder and hull groans while idle; chair on opening a conversation; click and sting when presenting evidence; `ending` vs `ending_wrong` by outcome; evidence chime + pen, pen for statements and leads, page turn for reviews; no console errors.

Ten new generations, two rejected. Rounds 1–3: 79 generations, 32 rejected.

## Eye-level paintings over grey-box guides (OpenAI image API)

The room is painted over a grey-box render from the investigator's eye ([stage log, entry 15 v2](../../docs/prompt-log/game-visuals.md)). The guide fixes geometry; the prompt names what each box is. Runs through the OpenAI image edit endpoint, quality medium, 2048 × 960, one image per model.

| Asset | Version | Model | Result | Failure seen |
| --- | --- | --- | --- | --- |
| Mess hall | [v3](rooms/mess_hall/v3.md) | gpt-image-2.6-flare, 19 s | [WebP](rooms/mess_hall/v3-flare.webp), [outline overlay](../../docs/prompt-log/game-visuals/img/16-mess-hall-overlay-flare.webp) | Noticeboard drawn larger and lower than its box; coffee station shifted left and up; the camera's downward look is straightened to level, so walls no longer match the guide's corners. Reads as glossy realistic watercolour with little ink line. |
| Mess hall | [v3](rooms/mess_hall/v3.md) | gpt-image-2.6-sunburst, 43 s | [WebP](rooms/mess_hall/v3-sunburst.webp), [outline overlay](../../docs/prompt-log/game-visuals/img/16-mess-hall-overlay-sunburst.webp) | Galley counter, coffee station and noticeboard sit close to their boxes; the table top is painted about 5% of the image height lower than its box. Paper edge and wash present, but ink line weak. Both painted a padded bench behind the table that the guide does not contain; the prompt asked for "a fixed bench along one side", so the cause is the prompt, not the model. |
| Mess hall | [v4](rooms/mess_hall/v4.md) | gpt-image-2.6-sunburst, 24 s and 28 s, two samples | [Sample 1](rooms/mess_hall/v4-sunburst-1.webp) ([overlay](../../docs/prompt-log/game-visuals/img/16-mess-hall-v4-overlay-1.webp)), [sample 2](rooms/mess_hall/v4-sunburst-2.webp) ([overlay](../../docs/prompt-log/game-visuals/img/16-mess-hall-v4-overlay-2.webp)) | Change from v3: style block first with a demand for ink line before wash; the guide described as a rough composition sketch instead of outlines to trace; bench removed. Both samples read as ink and wash with visible contours, and keep the furniture order and rough placement, but not the exact outlines, so the geometry will be fitted to the chosen painting. Both paint a pale paper border that fades into the corners; with the view's 10% drift margin per side the border shows at the top corners. |

## Separate object drawings (transparency test)

Rooms are to be drawn as an empty room plus one transparent drawing per object, stacked by depth in the stage. The object's guide is its grey box cut out of the room guide by the object mask, scaled into a 768 × 1024 canvas.

| Asset | Version | Model | Result | Failure seen |
| --- | --- | --- | --- | --- |
| Coffee station | [v1](objects/mess_coffee_station/v1.md) | gpt-image-2.6-sunburst, `background: transparent`, 24 s | [WebP](objects/mess_coffee_station/v1.webp), [guide](objects/mess_coffee_station/v1-guide.webp), [check on magenta with guide outline](../../docs/prompt-log/game-visuals/img/17-coffee-transparency.webp) | Transparency works: 31% of pixels fully transparent, clean edges, no paper border; the cabinet stays inside its box outline, the coffee machine stands above it as asked. Opaque pixels carry alpha 253 instead of 255. Style drifts toward a rendered, glossy look with weaker ink line than the v4 room painting, so a separately drawn object would not match the room. |
| Coffee station | [v2](objects/mess_coffee_station/v2.md) | gpt-image-2.6-sunburst, `background: transparent`, room painting v4 sample 2 as second image, 23 s | [WebP](objects/mess_coffee_station/v2.webp), [placed into the room painting](../../docs/prompt-log/game-visuals/img/17-coffee-v2-in-room.webp) | Change from v1: the finished room painting is added as Image 2 with a narrow role, "only for the drawing technique … take no objects, walls or composition". Ink line, hatching, warm wash and amber light now match the room; it took nothing visible from Image 2. Placed into the v4 room painting it reads as the same hand. The check shows two coffee stations because that painting already contains one; the layered room will be painted empty. |
| Mess table, galley counter, noticeboard | v1 ([table](objects/mess_table/v1.md), [galley](objects/galley_counter/v1.md), [board](objects/mess_noticeboard/v1.md)) | gpt-image-2.6-sunburst, `background: transparent`, room painting v4 sample 2 as Image 2, 17–20 s each, one sample each | [Check on magenta with guide outline](../../docs/prompt-log/game-visuals/img/17-mess-objects-v1.webp); drawings and guides beside each prompt | Same template as coffee station v2, only the object paragraph differs. All three keep the room's line and wash, clean transparency, nothing taken from Image 2. None keeps its box exactly: the tabletop is drawn about 15% wider than its box, the galley counter taller and narrower, the noticeboard larger. The sprite tool's alignment to the box bottom and width has to absorb this. Seen by Erik: the galley counter's right lower part is missing, because its guide was cut out of the room guide where the table hides it (cause: the guide, not the model); and all four objects carry the room's warm light from the upper left, while separate layers need neutral light so the stage can light them. Also seen by Erik: upright edges lean in every drawing, and in the v3 and v4 room paintings, because the guides came from a camera tilted 10–13° down (cause: the guide, which the models followed). Erik's main point: the drawings were built on the earlier images instead of the target geometry: their guides came from the old tilted camera, and the v4 room painting, itself drawn from that guide and only loosely matching it, was given as Image 2, so it carried its angles into every object despite the style-only role. The drawings are turned against the room, so their bases do not follow the floor lines and they cannot sit on the deck; the model drew each object from its own angle because its guide was a small cut-out without the room around it. Next versions are drawn in place on the full room canvas, with the empty room faintly around the object, a level camera with a lens shift, and neutral light, and are accepted only if the base matches the floor edge within 2° and 4 px. |

## Style swatch

Reference image for every room and object drawing from now on, in place of finished paintings: our image notes warn that a finished room used as style reference passes on its objects and angles, and the object v1 series showed it.

| Asset | Version | Model | Result | Failure seen |
| --- | --- | --- | --- | --- |
| Style swatch | [v1](style/swatch/v1.md) | gpt-image-2.6-sunburst, generation without input image, 1536 × 1024, 65 s | [WebP](style/swatch/v1.webp) | None against the prompt: three line weights, three hatching densities, five wash squares in the room palette with blooms, one graded wash, wash over line and line over wash; no object, perspective, light source or text; paper edge to edge. |

## Layered Mess Hall on the target geometry

Built only on the target geometry from [stage entry 17](../../docs/prompt-log/game-visuals.md): level camera with lens shift, empty-room guide, complete in-place object guides at 2048 × 960. Image 2 is the [style swatch](style/swatch/v1.webp), never a finished painting. Light neutral throughout. gpt-image-2.6-sunburst, one sample each, 20–30 s each.

| Asset | Version | Result | Failure seen |
| --- | --- | --- | --- |
| Mess hall, empty room | [v5](rooms/mess_hall/v5.md) | [WebP](rooms/mess_hall/v5.webp), [guide overlay](../../docs/prompt-log/game-visuals/img/18-room-v5-overlay.webp) | Neutral, straight, empty. It adds a ceiling, strip light, sconce and porthole that the guide does not show, which moves the back wall down; placed objects then collide with them ([composite](../../docs/prompt-log/game-visuals/img/18-composite-room-v5.webp)). Cause: the prompt asked for that ceiling light, sconce and porthole. |
| Mess hall, empty room | [v6](rooms/mess_hall/v6.md) | [WebP](rooms/mess_hall/v6.webp), [guide overlay](../../docs/prompt-log/game-visuals/img/18-room-v6-overlay.webp) | Change: only what the guide shows, no ceiling where it shows none, bare walls. Clean and bare, no ceiling, but still not traced: the back wall is about 3% wider and the floor line about 30 px lower than the guide. |
| Table, galley counter, noticeboard | v2 ([table](objects/mess_table/v2.md), [galley](objects/galley_counter/v2.md), [board](objects/mess_noticeboard/v2.md)) | [All four on magenta](../../docs/prompt-log/game-visuals/img/18-objects-in-place.webp) | Upright, square to the room, complete, neutral light: the three earlier faults are gone (sprite tool base angles 0.00–0.03°). But the model ignored the object's place and size on the canvas: the table and board fill the frame, so the tool reports gaps of 86–684 px. |
| Coffee station | [v3](objects/mess_coffee_station/v3.md) | as above | Upright (0.31°) and roughly in place, 23 px gap. The machine on top became an espresso machine with a bean hopper. |

Scaled and shifted by hand onto their boxes, all four objects stand straight on the floor and read as one hand with the room ([composite with room v5](../../docs/prompt-log/game-visuals/img/18-composite-room-v5.webp)).

## Master painting, then empty room by inpainting (layout with furniture against the walls)

Erik judged the bare empty room v6 to have lost the room's character. New order: paint the furnished room with its full character over the level-camera guide of the corrected layout ([stage entry 19](../../docs/prompt-log/game-visuals.md)), then remove the furniture by inpainting, so walls, lamp and porthole stay as painted. Objects follow decision B: neutral light, the stage lights them. gpt-image-2.6-sunburst throughout.

| Asset | Version | Result | Failure seen |
| --- | --- | --- | --- |
| Mess hall, furnished master | [v7](rooms/mess_hall/v7.md), two samples, 28 s each, style swatch as Image 2 | [Sample 1](rooms/mess_hall/v7-1.webp), [sample 2 (chosen)](rooms/mess_hall/v7-2.webp) | Both bring back the character: porthole with storm sea, pipe run, cable tray, warm sconce, studded deck; upright edges vertical; galley and coffee station against their walls. Sample 1 puts a fruit bowl, thermos, mug and towel loose on the table, against "everything fixed or clipped down" in a gale, so sample 2 is chosen. The galley counter sits about 50 px left of its box. |
| Mess hall, empty room | [v8](rooms/mess_hall/v8.md), inpainting of v7 sample 2 with a [mask](rooms/mess_hall/v8-mask.png) ([preview](../../docs/prompt-log/game-visuals/img/21-inpaint-mask.webp)), 29 s | [WebP](rooms/mess_hall/v8.webp) | The furniture is gone and walls, skirting and deck continue cleanly; porthole, pipes, cable tray, sconce, noticeboard and warm light are kept. The mask, taken from the target geometry and widened by hand because the painting drifted, touched the mug rail, which lost two mugs; the right wall's floor edge bends near the corner. |
| Table, galley counter, coffee station | v3 ([table](objects/mess_table/v3.md), [galley](objects/galley_counter/v3.md)), [coffee v4](objects/mess_coffee_station/v4.md); in-place guides of the new layout, master v7 sample 2 as Image 2 for design only, neutral light | [On magenta over their guides](../../docs/prompt-log/game-visuals/img/21-objects-on-new-layout.webp) | Neutral light, complete, and the same pots and strapped filter coffee machine as the master. The model again ignores where the object stands on the canvas: the galley counter is drawn on the right although its box is on the left, the table larger and higher, the coffee station left of its box and seen from the wrong side (2.30°, fails). Placement has to come from the tool, and the input should be a close crop with the room faintly around it. |

## Layers cut from the master painting (research-led)

Research note (personal, outside the repo) found that OpenAI documents its image model as imprecise at placing elements and that a mask is only guidance; it recommended treating the finished painting as the master and measuring it afterwards. So no object is drawn separately any more: objects are cut out of master v7 sample 2 with SAM 3 masks, and the empty room is inpainted once and pasted back only inside the mask. Objects keep the master's light.

| Step | Tool | Result | Failure seen |
| --- | --- | --- | --- |
| Object masks | SAM 3 (fal.ai, $0.005 per phrase, about 1.4 s), phrases "table", "cabinet", "cooking pot", "coffee machine", "notice board", "strap" | [Masks over the master](../../docs/prompt-log/game-visuals/img/22-sam3-masks.webp): every object found, scores 0.74–0.96, edges tight on the watercolour | "metal railing", "rail", "handrail", "railing" found nothing: the worktop rails were picked up instead from a band above each cabinet top, as the pixels that changed between master and empty room. |
| Empty room | [v9](rooms/mess_hall/v9.md), one edit with the [mask](rooms/mess_hall/v9-mask.png) (all objects plus 16 px drift margin), pasted back with an 8 px feather, 26 s | [WebP](rooms/mess_hall/v9.webp) | The raw edit also changed everything outside the mask (mean 13.6 of 255), so paste-back is required; after it the room outside the mask is the master's own pixels and the mug rail keeps all four mugs. The table's painted floor shadow stays, with lighter gaps where the pedestals were masked. |
| Drift test | layers shifted by their floor-contact row against the horizon (vanishing point from the guide); table 6 px, back wall 3.1 px | [At 6 px](../../docs/prompt-log/game-visuals/img/22-drift-6px.webp), [at 24 px](../../docs/prompt-log/game-visuals/img/22-drift-24px.webp) | No tearing or holes even at 4× drift; pots, rails and coffee machine move with their cabinets. At 24 px the light gaps in the table shadow show beside the pedestal feet. |

## Single-painting 3D Gaussian Splats (Apple SHARP + map-aligned hull windows)

Live comparison of Apple SHARP 3DGS (22A) vs. 3D Depth-Mesh LDI (22B) showed SHARP + SparkJS `dyno` normal-mapped lighting won on both grounded 3D motion and dynamic lighting ([stage log, entries 22–23](../../docs/prompt-log/game-visuals.md)). A deck-plan audit also caught that Mess Hall v7-2 placed its sea porthole on the left interior bulkhead (`x0`) instead of the far hull wall (`y1`) opposite `main_corridor`; all Deck 02 doorway views now restrict exterior portholes to `y1`. Both rooms below passed on the first `gpt-image-2.6-sunburst` (`quality: high`, `2048×960`) attempt and converted cleanly via local `apple/ml-sharp` on M1 Pro MPS.

| Asset | Version | Input / model | Result | Failure seen |
| --- | --- | --- | --- | --- |
| Mess hall | [v10](rooms/mess_hall/v10.md) | Masked edit on `v7-2.webp`, `gpt-image-2.6-sunburst`, quality high, 37 s | [WebP](rooms/mess_hall/v10.webp); SHARP 16.8 s ([Power Dip 3DGS](../../docs/prompt-log/game-visuals/img/23b-mess-hall-v10-dip.webp)) | None: left interior porthole removed into continuous riveted cream bulkhead; matching storm porthole placed on back hull wall (`y1`) between pipe and noticeboard; furniture and warm light unchanged. |
| Medical bay | [v1](rooms/medical_bay/v1.md) | `medical_bay/guide.png` + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high, 42 s | [WebP](rooms/medical_bay/v1.webp); SHARP 19.6 s ([Power Dip 3DGS](../../docs/prompt-log/game-visuals/img/23b-medical-bay-dip.webp)) | None against canon: angled clinical blue-grey bay with vertical edges, bolted berth with articulated lamp lighting the pillow, desk with parallel pen, back-wall-only storm porthole, no red cross or text. Minor 3–5 px SHARP disocclusion softness behind desk edge and lamp shade only at 6× parallax. |

## Remaining core rooms + start cabin (SHARP-baked 3D mesh, all 9 rooms live)

Following the Prompt 26 architectural switch to a locked-60-FPS SHARP-baked 16-bit inverse-depth 3D mesh in pure Three.js, the remaining six core rooms plus the player's starting room (`cabin_player`) were generated in parallel from level-camera grey-box guides + `swatch/v1.webp` via `gpt-image-2.6-sunburst` (`2048×960`, `quality: high`). All 7 passed on the first generation attempt (`0` retries), applied every review fix from the identity-sheet critique above, and baked cleanly to `< 1.3 MB` 3D mesh bundles via `tools/build_room_3d.py` ([stage log, entry 27](../../docs/prompt-log/game-visuals.md)).

| Asset | Version | Input / model | Result | Failure seen |
| --- | --- | --- | --- | --- |
| Bridge | [v3](rooms/bridge/v3.md) | Grey-box guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/bridge/v3.webp); 1,209.6 KB 3D bundle, 5/5 hotspots ([overlay](../../docs/prompt-log/game-visuals/img/27a-bridge-overlay.webp)) | None: compact two-station bridge under four raked storm windows (fixes Rooms v2 nine-console sprawl), strict verticality, no rust blotches, Sarah pin clear >150 px. |
| Engineering workshop | [v1](rooms/engineering_workshop/v1.md) | Grey-box guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/engineering_workshop/v1.webp); 1,242.6 KB 3D bundle, 4/4 hotspots ([overlay](../../docs/prompt-log/game-visuals/img/27a-workshop-overlay.webp)) | None: contemporary electric motor + centrifugal pump on workbench (replaces steam-age spoked flywheel), Deck 01 windowless, Daniel pin clear >150 px. |
| Wet laboratory | [v1](rooms/wet_lab/v1.md) | Grey-box guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/wet_lab/v1.webp); 1,271.0 KB 3D bundle, 9/9 hotspots incl. `lab_internal_door` & `wet_lab_viewing_panel` ([overlay](../../docs/prompt-log/game-visuals/img/27b-wet-lab-overlay.webp)) | None against canon: broad hinged service cover, ordinary 2 kg calibration reference mass (no weapon spotlight, no body/gore), back-wall-only storm porthole. Stage z-index updated so inset `wet_lab_viewing_panel` always clicks above `wet_lab_door_main`. |
| Dry laboratory | [v1](rooms/dry_lab/v1.md) | Grey-box guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/dry_lab/v1.webp); 1,189.0 KB 3D bundle, 6/6 hotspots incl. `lab_internal_door` & `dry_lab_viewing_panel` ([overlay](../../docs/prompt-log/game-visuals/img/27b-dry-lab-overlay.webp)) | None: ordinary monitors with uneven scatter/heatmap data (fixes Rooms v2 sine wave), sea-railed binder shelf, shared internal door looking back into Wet Lab, back-wall-only porthole, Maya pin clear 91 px. |
| Editing room | [v1](rooms/editing_room/v1.md) | Grey-box guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/editing_room/v1.webp); 1,128.8 KB 3D bundle, 4/4 hotspots ([overlay](../../docs/prompt-log/game-visuals/img/27c-editing-overlay.webp)) | None: darkest slate-blue room, warm amber task lamp on pinned storyboards, strapped video camera + violet headphones on hook, rugged drive case; coordinator raised Lucas pin from baseboard (`y=-0.35`) to mid-torso (`y=-0.12`). |
| Crew quarters | [v1](rooms/crew_quarters/v1.md) | Grey-box guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/crew_quarters/v1.webp); 1,035.8 KB 3D bundle, 8/8 clickable cabin doors ([overlay](../../docs/prompt-log/game-visuals/img/27c-quarters-overlay.webp)) | None: 4 left + 4 right recessed doors with warm recess sconces and blank end bulkhead; all 8 cabin doors segmented directly as 3D hotspots. |
| Player cabin (Room B) | [v1](rooms/cabin_player/v1.md) | Grey-box guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/cabin_player/v1.webp); 1,102.4 KB 3D bundle, 2/2 hotspots (`player_desk` + `crew_quarters` door) ([overlay](../../docs/prompt-log/game-visuals/img/27c-cabin-overlay.webp)) | None: warm bunk cabin opening straight into 3D on launch with back-wall brass storm porthole calibrated for live waves and coordinated lightning. |

## Shared ship hardware kit & 3D-guide repaints (bringing all rooms to Mess Hall / Medical Bay craft)

Live walkthrough showed Mess Hall (`v10`) and Medical Bay (`v1`) read noticeably stronger than the Entry 27 rooms despite using the exact same generator (`gpt-image-2.6-sunburst`, `2048×960`, `quality: high`): Mess Hall and Medical Bay used true 40 mm pinhole 3D doorway guides with strong foreground/midground/background depth and one hero light pool, whereas Entry 27 used flat front-wall 2D diagrams with drifted ship hardware. We captured the recurring vessel hardware in [`prompts/assets/style/ship-kit.md`](style/ship-kit.md) and repainted the 5 flatter rooms over 40 mm level-camera 3D pinhole guides ([stage log, entry 28](../../docs/prompt-log/game-visuals.md)).

| Asset | Version | Input / model | Result | Failure seen / iteration |
| --- | --- | --- | --- | --- |
| Bridge | [v4](rooms/bridge/v4.md) (promoted retry [v5](rooms/bridge/v5.md)) | 3D pinhole guide (`-11°`) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/bridge/v4.webp); 1.172 MB 3D bundle, 4 live raked storm window cutouts + radar/weather/LED animations ([compare](../../docs/prompt-log/game-visuals/img/28b-art-compare.webp), [live](../../docs/prompt-log/game-visuals/img/28d-bridge-live.webp)) | Initial `v4` had a faint paper rim; 1 logged retry (`v5`, promoted to `v4`) removed the rim cleanly. |
| Engineering workshop | [v2](rooms/engineering_workshop/v2.md) (promoted retry [v3](rooms/engineering_workshop/v3.md)) | 3D pinhole guide (`+11°`) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/engineering_workshop/v2.webp); 1.141 MB 3D bundle, articulated warm lamp + cool strip + terminal shimmer ([compare](../../docs/prompt-log/game-visuals/img/28b-art-compare.webp)) | Initial `v2` omitted the bench vise; 1 logged retry (`v3`, promoted to `v2`) added the vise and matched Medical Bay's foreground-right depth and articulated lamp. |
| Wet laboratory | [v2](rooms/wet_lab/v2.md) | 3D pinhole guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/wet_lab/v2.webp); 1.239 MB 3D bundle, 9/9 hotspots, live tank ripples + pump LED + status shimmer ([compare](../../docs/prompt-log/game-visuals/img/28c-art-compare.webp)) | Passed first try; foreground seawater bench overlaps left cabinet for true 3D occlusion, un-spotlighted 2 kg reference mass, no body/gore. |
| Dry laboratory | [v2](rooms/dry_lab/v2.md) → [v3](rooms/dry_lab/v3.md) | 3D pinhole guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/dry_lab/v3.webp); 1.190 MB 3D bundle, warm desk lamp vs cool blue monitor glow + 3 screen shimmers ([compare](../../docs/prompt-log/game-visuals/img/28c-art-compare.webp), [live](../../docs/prompt-log/game-visuals/img/28d-dry-lab-live.webp)) | `v2` had flat ambient contrast and an extra corridor sconce; 1 logged retry (`v3`) deepened warm-vs-cool contrast and removed the stray sconce. |
| Editing room | [v2](rooms/editing_room/v2.md) | 3D pinhole guide (`-12°`) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, quality high | [WebP](rooms/editing_room/v2.webp); 1.150 MB 3D bundle, warm amber desk pool + laptop shimmer + charging LED ([compare](../../docs/prompt-log/game-visuals/img/28c-art-compare.webp)) | Passed first try; deepest indigo shadows and angled foreground desk + drive locker matching Medical Bay's spatial depth. |

## Music and sound, round 4 (2 Dec): sounds for the 3D stage details

Erik's 3D stage (#8) added moving details that were silent: the bridge radar, flickering fluorescent tubes, blinking status lights and the water in the wet lab. Each now has a sound layer in the room that shows it, read from `frontend/static/rooms/rooms.json` and timed to `stage.js` ([spectrograms](../../docs/prompt-log/audio/img/08-stage-details.webp), [water v2](../../docs/prompt-log/audio/img/09-water-v2.webp)).

| Asset | Version | What the measurement showed | Cause / reason | Change | Selection |
| --- | --- | --- | --- | --- | --- |
| Radar ping | [v1](sfx/radar_ping/v1.md) | Held tone, no decay | AudioLDM fills the duration | Ping envelope in post; loop = one sweep (9.667 s) | Selected |
| Fluorescent buzz | [v1](sfx/fluorescent_buzz/v1.md) | Steady low buzz | — | — | Selected (wet lab, workshop) |
| Equipment beeps | [v1](sfx/equipment_beeps/v1.md) | ~4 beeps per second | "Occasional" ignored | Two beeps cut out, one per status-light pulse (3.49 s) | Rejected as a loop; beeps reused |
| Water lapping | [v1](sfx/water_lapping/v1.md) | Dense splashes, like rain | "lapping", "drip" read as splashing | Slow sloshing, negative "splashing, dripping" | Rejected |
| Water lapping | [v2](sfx/water_lapping/v2.md) | Calm low sloshing | — | — | Selected (wet lab) |

`audio.js` now accepts several layers per room (a file or a list of files / `{file, volume}` in `audio.json`), started and stopped together. Checked in headless Chrome ([`ui_test3.py`](../../docs/prompt-log/audio/ui_test3.py)): on the bridge, radar, beeps and the bridge ambience start together and stop together on leaving; the editing room starts its beeps with its ambience. The wet lab is locked at the start of the game, so its layers were not reached in the test.

Five new generations, two rejected. Rounds 1–4: 84 generations, 34 rejected.

## Music, round 5 (2 Dec): the investigation theme changes with the area

Request: music that changes per room. A different track in every room would cut every few seconds, because players move constantly, and each room already has its own ambience. So the ship is split into four areas, and each gets its own **variation of the same investigation theme**: quite different and exuberant, but recognisably the same piece.

**How the variations stay variations.** `facebook/musicgen-melody` follows the melody of a reference through a chroma map (the strongest of the 12 pitch classes in each 0.128 s frame). The reference is the first 24 s of the investigation loop, whose chroma is mostly C (165 of 234 frames) and G (61). The prompt changes the arrangement; the melody map holds the tune.

**How they play.** All five versions (original + four areas) are trimmed to the same 766,080 samples, start at the same instant and loop in sync. Only the current area's version is audible; changing area crossfades over 3 s, so the music never restarts, only its arrangement changes. The main corridor and upper stairs play the original.

| Area | Version | Rooms | Same note as original | Key profile | Brightness | Onsets/s | Selection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| (original) | — | main corridor, upper stairs | — | — | 332 Hz | 1.8 | base |
| Labs | [v1](music/investigation_labs/v1.md) | wet lab, dry lab, medical bay | 83 % | 0.94 | 4,239 Hz | 4.1 | Selected |
| Living | [v1](music/investigation_living/v1.md) | mess hall, crew quarters, cabins, editing room | 79 % | 0.89 | 1,974 Hz | 2.6 | Selected |
| Bridge | [v1](music/investigation_bridge/v1.md) | bridge, aft work deck | 77 % | 0.93 | 1,714 Hz | 1.8 | Selected |
| Engine | [v1](music/investigation_engine/v1.md) | workshop, engine room, storage, lower corridor and stairs | 89 % | 0.98 | 2,562 Hz | 2.4 | Selected |

"Same note" is the share of half-second frames whose strongest pitch class matches the original (chance ≈ 8 %); "key profile" is the cosine similarity of the overall 12-note profile ([`variation_check.py`](../../docs/prompt-log/audio/variation_check.py), [spectrograms](../../docs/prompt-log/audio/img/10-area-variations.webp)). High on both means it is still the theme; the brightness and onset columns show how different each arrangement is.

**Problems on the way** (logged because they shaped the result):
- transformers needs `torchaudio` to compute the chroma map, and there is no torchaudio build for this torch version. The map is computed in [`melody.py`](../../docs/prompt-log/audio/melody.py) the same way (|STFT|², chroma filter bank, strongest note).
- 30 s generations were killed for running out of memory (6.2 GB of 7 GB). Measured: guidance (prompt-following strength) adds about 1.45 GB for 20 s; without it only 0.08 GB. Guidance was kept because it is what makes the variations distinct, and the length went down to 24 s, one process per variation. `torch_dtype` is ignored by this transformers version (it is `dtype` now), which made loading peak at 5.9 GB.
- The reference was 24.0 s, the variations 23.9 s; trimming all five to the same sample count stops them drifting apart over many loops.

**Changed file:** `music/investigation_loop.ogg` is now made from the same first 24 s as the variations (21.94 s loop instead of 27.94 s), so all five line up.

**Checked** in headless Chrome ([`ui_test4.py`](../../docs/prompt-log/audio/ui_test4.py)): cabin → living, dry lab → labs, bridge → bridge, mess hall → living, main corridor → original; no music source restarted while switching. The engine area was not reached in the test (lower deck access).

Four new generations, none rejected. Rounds 1–5: 88 generations, 34 rejected.

## MVP ship map, Elena's cabin & Elena Fischer portrait

Completed the P0 visual gaps tracked in `docs/status/visuals-and-ui.md` (off merged `dev`, [stage log, entry 29](../../docs/prompt-log/game-visuals.md)):

| Asset | Version | Input / model | Result | Failure seen / iteration |
| --- | --- | --- | --- | --- |
| RV Meridian 3-deck ship map | [v1](map/v1.md) | 3-deck PIL cutaway guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×1152`, quality high | [Master](map/v1.webp), runtime `1600×900` (`377.8 KB`), [pin overlay](../../docs/prompt-log/game-visuals/img/29b-map-overlay.webp) | None: passed first try (`~$0.069`), zero writing/labels in paint, all 3 decks & wet/dry internal doorway clearly readable. |
| Elena's cabin (`cabin_elena`) | [v1](rooms/cabin_elena/v1.md) | 40 mm 3D pinhole guide (`+10°`) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/cabin_elena/v1.webp); 1,075.4 KB 3D bundle, 3/3 hotspots (`cabin_desk_elena`, `cabin_storage_elena`, `crew_quarters` door), inner-bezel porthole ([overlay](../../docs/prompt-log/game-visuals/img/29c-cabin-elena-overlay.webp)) | Passed first try; added SAM 3 phrase `"desk drawers"` to complete lower drawer face mask. |
| Dr. Elena Fischer portrait | [v1](characters/elena_fischer/v1.md) → [v2](characters/elena_fischer/v2.md) | `gpt-image-2.6-sunburst`, `1024×1024`, transparent background, quality high | [Final source](characters/elena_fischer/v2.webp), runtime `480×525` RGBA WebP (`68.2 KB`), [check](../../docs/prompt-log/game-visuals/img/29c-elena-portrait-check.webp) | `v1` head came out oversized vs. Thomas/Sarah/Maya; `v2` pulled back cleanly with crisp alpha hair edges and matching waist crop. |

## First-person 3D corridors & stairwells (100% eye-level traversal)

After playtesting Entry 29, Erik disliked using the 2D side-profile cutaway map for room-to-room traversal and chose **Option 1**: paint and SHARP-bake all four corridor/stairwell nodes as moody first-person 3D rooms matching [`ship-kit.md`](style/ship-kit.md), keeping `Ship Map [M]` strictly as an optional masthead reference dialog ([stage log, entry 30](../../docs/prompt-log/game-visuals.md)):

| Asset | Version | Input / model | Result | Failure seen / iteration |
| --- | --- | --- | --- | --- |
| Main corridor (Deck 02) | [v1](rooms/main_corridor/v1.md) → [v2](rooms/main_corridor/v2.md) | 40 mm 3D pinhole guide (`1.60 m` eye height) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/main_corridor/v2.webp); 853.9 KB WebGL bundle, 8/8 clickable 3D exits (`wet_lab`, `dry_lab`, `mess_hall`, `medical_bay`, `crew_quarters`, `editing_room`, `upper_stairs`, `lower_stairs`), 3 `"px"` warm sconces ([overlay](../../docs/prompt-log/game-visuals/img/30a-main-corridor-overlay.webp)) | `v1` read slightly bright/flat on the cool side; `v2` deepened the cool bulkhead shadows and clarified the warm `lower_stairs` descent. |
| Lower corridor (Deck 01) | [v1](rooms/lower_corridor/v1.md) | 40 mm 3D pinhole guide (`-6°` yaw) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/lower_corridor/v1.webp); 840.2 KB WebGL bundle, 4/4 clickable 3D exits (`engineering_workshop`, `engine_room` wheel-dogged hatch, `equipment_storage`, `lower_stairs`), windowless Deck 01 ([overlay](../../docs/prompt-log/game-visuals/img/30a-lower-corridor-overlay.webp)) | Passed first try (`0` retries). |
| Upper stairs (Deck 02 ↔ 03) | [v1](rooms/upper_stairs/v1.md) | 40 mm 3D pinhole guide (`+8°` yaw) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/upper_stairs/v1.webp); 895.8 KB WebGL bundle, 2/2 exits (`bridge`, `main_corridor`), calibrated inner-bezel storm porthole `[894, 345] r=77` ([overlay](../../docs/prompt-log/game-visuals/img/30b-upper-stairs-overlay.webp)) | Passed first try (`0` retries). |
| Lower stairs (Deck 01 ↔ 02) | [v1](rooms/lower_stairs/v1.md) | 40 mm 3D pinhole guide (`-8°` yaw) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/lower_stairs/v1.webp); 907.9 KB WebGL bundle, 2/2 exits (`main_corridor`, `lower_corridor`), windowless warm upper + cool lower fixture lighting ([overlay](../../docs/prompt-log/game-visuals/img/30b-lower-stairs-overlay.webp)) | Passed first try (`0` retries); foreground handrail crosses the lower-door midpoint so tests target the visible `.symbol` marker. |

## Spatial consistency pass: unified UP-LEFT / DOWN-RIGHT ship axis & top-down 3-deck plan

Live walkthrough of Entry 30 caught three spatial flaws: inconsistent left/right stairwell directions across rooms, physically backwards front-facing risers on descending `lower_stairs` in `main_corridor`, and a spatial clash between the 1D side-profile ship cutaway, `main_corridor`, and the older flat-beige `crew_quarters`. We locked one Bow-left / Stern-right ship floorplan (**UP always LEFT, DOWN always RIGHT**, `crew_quarters` as the aft continuation of `main_corridor`) across all 4 repainted rooms + the new top-down 3-deck deck plan ([stage log, entry 31](../../docs/prompt-log/game-visuals.md)):

| Asset | Version | Input / model | Result | Failure seen / iteration |
| --- | --- | --- | --- | --- |
| Main corridor (Deck 02) | [v3](rooms/main_corridor/v3.md) | 40 mm 3D pinhole guide (aft-looking-forward) + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/main_corridor/v3.webp); 870.1 KB WebGL bundle, 7/7 in-scene exits (`mess_hall`, `dry_lab`, `wet_lab` left; `editing_room`, `medical_bay` right; `upper_stairs` UP-LEFT; guarded `lower_stairs` drop DOWN-RIGHT) + `crew_quarters` aft exit dock ([overlay](../../docs/prompt-log/game-visuals/img/31b-main-corridor-overlay.webp)) | Replaces `v2`: eliminates fake front risers on descending stairs and removes squeezed `crew_quarters` side door. |
| Lower stairs (Deck 01 ↔ 02) | [v2](rooms/lower_stairs/v2.md) | 40 mm 3D pinhole guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/lower_stairs/v2.webp); 940.7 KB WebGL bundle, `main_corridor` TOP-LEFT → flight DOWN-RIGHT → unobstructed `lower_corridor` BOTTOM-RIGHT ([overlay](../../docs/prompt-log/game-visuals/img/31b-lower-stairs-overlay.webp)) | Replaces `v1`: matches UP=LEFT / DOWN=RIGHT rule and clears handrail completely from the lower door. |
| Lower corridor (Deck 01) | [v2](rooms/lower_corridor/v2.md) | 40 mm 3D pinhole guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/lower_corridor/v2.webp); 907.4 KB WebGL bundle, `lower_stairs` climbing UP-LEFT, `engineering_workshop` + wheel-dogged `engine_room` left, `equipment_storage` right ([overlay](../../docs/prompt-log/game-visuals/img/31b-lower-corridor-overlay.webp)) | Replaces `v1`: aligns `lower_stairs` direction 1-for-1 with `lower_stairs` v2. |
| Crew quarters (Deck 02 aft) | [v2](rooms/crew_quarters/v2.md) | 40 mm 3D pinhole guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×960`, quality high | [WebP](rooms/crew_quarters/v2.webp); 882.1 KB WebGL bundle, 8/8 cabin doors in matching `ship-kit.md` riveted steel, overhead pipes, dark studded deck, and warm brass sconces ([overlay](../../docs/prompt-log/game-visuals/img/31b-crew-quarters-overlay.webp)) | Replaces flat beige Entry 27 `v1`; follows live 8-cabin `data/locations.yaml` graph (world bible §3.6 discrepancy flagged). |
| RV Meridian 3-deck deck plan | [v2](map/v2.md) | 3-deck top-down PIL hull guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×1152`, quality high | [Master](map/v2.webp), runtime `1600×900` (`277.9 KB`), [pin overlay](../../docs/prompt-log/game-visuals/img/31c-topdown-map-overlay.webp) | Replaces `v1` side-profile cutaway: top-down Bow-left / Stern-right plan with aligned stairwell shafts, Wet↔Dry internal doorway, and 8-cabin aft `crew_quarters` wing matching every 3D view 1-for-1 (`$0.069`, zero text). |

## Title/Opening, full-bleed endings & 6 core evidence inspection plates

Completed both remaining P1 narrative illustration tracks in parallel (`gpt-image-2.6-sunburst`, `quality: high`, `swatch/v1.webp` as Image 2; all 9 paintings passed on the first attempt with zero garbled text, zero gore, and zero spoilers, [stage log, entry 35](../../docs/prompt-log/game-visuals.md)):

| Asset | Version | Input / model | Result | Failure seen / iteration |
| --- | --- | --- | --- | --- |
| Title storm exterior (`title_storm`) | [v1](scenes/title_storm/v1.md) | PIL guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×1152`, quality high | [Master](scenes/title_storm/v1.webp), runtime `1600×900` (`239.3 KB`), [live](../../docs/prompt-log/game-visuals/img/35a-title-1440.webp) | None: passed first try; pitching *RV Meridian* with lit bridge & portholes and dark left sky framing title typography. |
| Solved ending dawn (`ending_dawn`) | [v1](scenes/ending_dawn/v1.md) | PIL guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×1152`, quality high | [Master](scenes/ending_dawn/v1.webp), runtime `1600×900` (`251.7 KB`), [live](../../docs/prompt-log/game-visuals/img/35a-ending-dawn-1440.webp) | None: passed first try; pale winter dawn breaking behind steady vessel. |
| Unsolved ending storm (`ending_storm`) | [v1](scenes/ending_storm/v1.md) | PIL guide + `swatch/v1.webp`, `gpt-image-2.6-sunburst`, `2048×1152`, quality high | [Master](scenes/ending_storm/v1.webp), runtime `1600×900` (`121.1 KB`), [live](../../docs/prompt-log/game-visuals/img/35a-ending-storm-1440.webp) | None: passed first try; heavy Atlantic fog swallowing ship & distant mast light. |
| 6 Evidence inspection plates (`ev_09`, `ev_11`, `ev_13`/`EV-14`, `ev_16`, `ev_17`, `ev_18`) | [v1 prompts](evidence/) | PIL guides + `swatch/v1.webp` (+ `maya_chen.webp` for `EV-18`), `gpt-image-2.6-sunburst`, `1536×1024`, quality high | Runtime `600×400` (`29.6–58.1 KB` each), [contact sheet](../../docs/prompt-log/game-visuals/img/35b-evidence-plates-sheet.webp), [EV-18 detail](../../docs/prompt-log/game-visuals/img/35b-journal-ev18-1440.webp), [Compare spread](../../docs/prompt-log/game-visuals/img/35b-compare-ev13-ev11-1440.webp) | None: all 6 passed first try; `EV-18` keeps Maya alone in profile through the closed door panel (no Elena/body), `EV-13` keeps neutral lab equipment lighting, `EV-11` uses clean non-gore schematic geometry. |

## Task 37 · Animated surface masks

SAM 3 segmented local crops from the painted room albedos. Each crop was enlarged 2× for inference. The projected animation footprint selected the matching instance when SAM 3 returned several. Screen effects on the same display reuse the same segmentation. Masks are feathered three albedo pixels inward.

| Room | SAM 3 text phrases and scores | Requests | Estimated cost |
|---|---|---:|---:|
| Bridge | Radar: `radar screen glass` 0.926. Weather: `blue weather display screen` returned none, `blue monitor screen` 0.570. | 3 | $0.015 |
| Wet Lab | Left tank: `water inside glass tank` 0.505. Right tank: `water inside glass tank` returned none, `water surface in aquarium` 0.796 selected from 0.796 and 0.727. Monitor: `monitor screen glass` returned none, `black display screen` 0.546. | 5 | $0.025 |
| Medical Bay | Terminal: `terminal screen glass` 0.668. | 1 | $0.005 |
| Editing Room | Laptop: `laptop screen glass` 0.739. | 1 | $0.005 |
| Engineering Workshop | Terminal: `terminal screen glass` returned none, `black display screen` 0.829. | 2 | $0.010 |
| Dry Lab | Left and middle monitors: `blue display screen` 0.574 and 0.541. Right monitor: `computer screen glass` 0.641. | 3 | $0.015 |
| **Total** | **11 surfaces, 15 animation slots** | **15** | **$0.075** |

Every surface resolved with text prompts. The generator supports a projected box fallback. Replaying this run from the local cache made zero fal.ai requests. [SAM 3 endpoint](https://fal.ai/models/fal-ai/sam-3/image/api).

## Task 38 · Window glass masks

SAM 3 segmented local crops from the room albedos. The existing pane quad or porthole circle defined the search hint. The matching candidates were selected by overlap with that hint. The generated grayscale PNG transitions inward at the glass edge.

| Room or pane | Phrase | Selected score | Other candidate scores |
|---|---|---:|---|
| Bridge, far left | `window glass` | 0.885 | 0.869 |
| Bridge, center left | `window glass` | 0.887 | 0.888, 0.871, 0.721 |
| Bridge, center right | `window glass` | 0.895 | 0.882, 0.881, 0.705 |
| Bridge, far right | `window glass` | 0.884 | 0.870 |
| Mess Hall | `porthole glass` | 0.780 | 0.715 |
| Medical Bay | `porthole glass` | 0.664 | 0.750 |
| Wet Lab | `porthole glass` | 0.742 | 0.590 |
| Dry Lab | `porthole glass` | 0.686 | 0.616 |
| Player cabin | `porthole glass` | 0.695 | 0.705 |
| Elena’s cabin | `porthole glass` | 0.540 | 0.770 |
| Upper Stairs | `porthole glass` | 0.695 | 0.590 |

All eleven requests resolved with the first text phrase. The fallback sequence is `sea visible through window` and `window pane` for the Bridge panes, `sea inside porthole` and `round window glass` for portholes, then the geometry-derived box prompt. Estimated cost was **$0.055** for eleven requests at $0.005 each. Regeneration used the local cache and made zero paid requests. [SAM 3 pricing](https://fal.ai/models/fal-ai/sam-3/image)

### Area music follow-up (12 Dec): shared sleeping rooms

The private cabins (`cabin_*`) were replaced by the shared sleeping rooms A and B (#20, #30), but `audio.json` still mapped music and ambience to the old cabin IDs, so Room B (where the game starts) and Room A played the original investigation music. Both sleeping rooms now use the **living** variation like the crew quarters; the eight old `cabin_*` entries are removed. Their ambience was already set to the crew-quarters layer. Checked in headless Chrome: Room B → living, crew quarters → living.

## Task 39 · Shared sleeping rooms

- [Room A v1](rooms/sleeping_room_a/v1.md) uses a cool mirrored layout with four berths, four closed lockers and a passage door. [Room B v1](rooms/sleeping_room_b/v1.md) adds the shared desk under a warm lamp.
- [Crew Quarters v3](rooms/crew_quarters/v3.md) keeps the v2 camera and sconces and paints one cabin door on each side of the passage and an open exit to Main Corridor.
- All three first-pass edits were selected. The berth, locker and closed-door phrases worked across the applicable rooms. `cabinet with wooden top` resolved the desk after `wood top writing desk` returned no mask. `open passage entrance` resolved the Crew Quarters exit after `open arched doorway` returned no mask.
- Room A uses `porthole glass`. Room B uses `sea inside porthole` because `porthole glass` included the brass bezel. Both masks are trimmed to the measured glazing circle.
- [Crew Quarters v4](rooms/crew_quarters/v4.md) moves both cabin doors deeper along the side walls so the 1440 × 900 viewport shows their full frames and handles. The first edit preserved the v3 camera, sconces, ceiling and central passage. SAM 3 remapped both cabin doors and the passage in two requests.

## Fixed NPC statements voiced (12 Dec)

- [voice/statements v1](voice/statements/v1.md): the 12 fixed NPC statements (whereabouts, discovery exchange, Olivia's refusal) as ElevenLabs `eleven_v4` lines in six character voices; Sarah and Lucas reuse their cutscene voices. 24 takes, picked by Whisper transcript, -18 LUFS. The NPC now says these statements word for word (`statement_delivery: verbatim`) so the text matches the voice.

### Effect levels (13 Dec): balanced against the NPC voices

Playtest feedback: the sound when a conversation opens (chair scrape) and when the journal gets a new entry (pen scratch) were far too loud. All one-shots had been levelled by **peak**, but dense scratchy noise in the 1–4 kHz range sounds much louder than a click or chime at the same peak. Measured as heard in the game (EBU R128, loudest 0.4 s at the in-game volume, [`loudness.py`](../../docs/prompt-log/audio/loudness.py)), the scrape and the pen were only 2 dB under the recorded NPC voices (−12.5 LUFS), and inspecting papers was louder than the voices.

Every effect volume in `audio.json` is now set from its measurement so it lands in a tier under the voices: **everyday sounds −26 LUFS** (chair, pen, papers, drawer, device, door, footsteps, page turn, locked thump), **story stings −21** (evidence found, presenting evidence, accusation, opening), **storm and ship events −24** (thunder, hull groan, radio), **click −30**. Biggest changes: papers −15 dB, pen −12 dB, chair −11 dB, door −10 dB. No audio files changed.

## Task 41 · Shared rooms on the ship map

- [Map v3](map/v3.md) replaces the eight cabin cells in the Deck 02 artwork with two shared rooms. Room A sits above the passage and Room B below, matching the Crew Quarters scene. One masked edit produced the painting. The lossless composite preserves every decoded pixel outside the saved mask.

## Voiced cutscenes (12 Dec): intro and both endings

Request: pre-generated voices for an opening and an ending cutscene, with emotional direct speech. ElevenLabs `eleven_v4` with inline audio tags, four library voices (narrator, Elena, Lucas, Sarah), 13 lines × 2 takes.

| Asset | Version | Reason | Selection |
|---|---|---|---|
| Cutscene voices (13 lines) | [v1](voice/cutscenes/v1.md) | First version; Sarah's line is her fixed briefing (Story §7.3), the rest is PROPOSED | 13 of 26 takes, picked by Whisper transcript (no tags read aloud, names and "M-17" clear); loudness-normalised to -18 LUFS |
| Cutscene voices, 2 lines | [v2](voice/cutscenes/v2.md) | Listening feedback: Elena's line and the last intro line sounded too quiet and oddly whispered (`[whispers]`, `[softly]`) | Re-generated without whisper tags (4 generations, 300 credits); take a of each |
| Cutscene voices, longer opening and success ending (11 lines) | [v3](voice/cutscenes/v3.md) | Listening feedback: opening and success ending should be longer and clearly explain the story; inconclusive stays short | 22 generations, about 2,720 credits; picks by Whisper transcript |

52 generations, about 4,450 credits in total. Played by `frontend/static/cutscene.js` from `frontend/static/cutscenes.json`.
