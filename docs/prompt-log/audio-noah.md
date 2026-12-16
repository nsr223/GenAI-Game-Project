# Prompt log: Noah's character sprite prompts, music and sound

Coding agent: Claude (Claude Opus 5.5) in a Claude cloud session with access to the repo. Scope: sprite prompts for Maya, Daniel, Olivia and Lucas; all music, ambience and sound effects; `frontend/static/audio.js`.

My requests are quoted with spelling and wording cleaned up; the meaning is unchanged.

This log has two layers:
- **Sections 1–9:** my requests to the coding agent and what they led to.
- **[Appendix](#appendix-every-generation-prompt):** links to every prompt the image, music and sound models received (57 versions), with its status.

The round-by-round reasoning is in [`prompts/assets/CHANGELOG.md`](../../prompts/assets/CHANGELOG.md), and the scripts are in [`audio/`](audio/).

## 1. Sprite prompts for the remaining suspects (2026-11-25)
- **Asked:**
  > Make the rest of the sprites.
- **Result:** The agent cannot generate images, so it wrote v1 prompts in Erik's sprite format instead: Maya, Daniel, Olivia and Lucas, based on Erik's People v2 concept sheet and his review notes (stated ages, no light from below, no clue-like props, a distinct pose per person), plus reference crops from the concept sheet.

## 2. Better sprite prompts, and the first music and sound (2026-11-25)
- **Asked:**
  > Optimise my prompts so the results look good, and log them as well. Then let's create the music and sound effects.
- **Result:**
  - **Sprite prompts v2:** before spending any generations, the agent measured the two finished sprites and found that v1 would make my four characters smaller than Thomas and Sarah in the same panel. v2 fixes the scale, asks for finished-portrait detail instead of sketch, and replaces long "no …" lists with positive wording. Erik later generated all four portraits from v2 and each passed on the first try ([v2 prompts](../../prompts/assets/characters/maya_chen/v2.md)).
  - **Round 1 audio:** 4 music tracks, 7 ambience loops and 3 effects with MusicGen and AudioLDM. 19 generations, 5 rejected after measuring them (a silent dry lab, hiss instead of a hum, a frantic accusation track, four door slams in one clip).
- **Why it worked:** "log them as well" made every rejection part of the record, with its cause and the fix, instead of only keeping the winners.

## 3. Working on top of the team's branches (2026-11-26)
- **Asked:**
  > Put my work on a branch off Erik's or Torben's branch; that's what we agreed as a team.
- **Result:** My commits were moved onto Torben's `feature/app-integration` (which contained Erik's work) without conflicts, and later reviewed and merged with it (#7).

## 4. A more exciting title, a thinking sound, the accusation (2026-11-28)
- **Asked:**
  > The team liked everything except the title theme, so make a new one that's more exciting.
  >
  > It would be funny to have a "Hmmm" sound while the model is thinking about its answer. Can it last exactly as long as the model thinks?
  >
  > Maybe a spoken "Whodunit?" when the accusation screen opens, or is that too goofy?
- **Result:**
  - **Title theme v2:** driving drums at about 120 bpm that build halfway through. A second seed came out frantic and was rejected.
  - **Thinking sound:** it plays while the UI shows "*name* is thinking…" and stops when the reply appears, so it lasts exactly as long as the model needs.
  - **Accusation:** decided against the spoken "Whodunit?". The "Hmmm" is already the comic touch, and the accusation is the climax of a real death, so it got an orchestral sting instead.
  - **Also new:** room layers for the medical bay, editing room, cabins and aft deck, and effects for evidence, locked doors, thunder, radio and hull groans. All of it was wired into the player UI with a sound on/off button.

## 5. Feedback after listening: the "Hmmm" didn't sound like thinking (2026-11-28)
- **Asked:**
  > Those "Hmmm" sounds don't sound like they're thinking.
- **Result:** The agent had chosen the take with the *steadiest* pitch and looped it, which is a held note. Real pondering glides in pitch and comes in short bursts. v2 used five thinking phrases ("Hmm…", "Hmm, let me think…"), chose takes by how much the pitch moves, and plays whole clips in random order with pauses. It also gave each male suspect his own voice, from deep (Daniel) to high (Lucas) ([thinking hum v2](../../prompts/assets/voice/thinking_hum/v2.md)).
- **Why it mattered:** this was the one place where the measurements were wrong and listening was right. It changed the selection rule, not only the prompt.

## 6. Every silent moment (2026-11-28)
- **Asked:**
  > What other sounds does the game need? The others are doing the TTS voices.

  Then, after the agent listed the gaps:

  > Please do all of them, and update the code directly in the commit.
- **Result:** Random thunder, hull groans and radio weighted by room; a sting when presenting evidence; a pen scratch for new journal entries; a chair when a conversation opens; inspect sounds chosen by object; a separate ending track for a failed accusation; an opening swell. It needed small hooks in `server.py`, `player.js`, `dialogue.js` and `case.js`, plus an updated privacy test that proves the new `outcome` field reveals nothing.

## 7. Sounds for the 3D stage (2026-12-02)
- **Asked:**
  > Please add the missing details.

  This meant sounds for the moving parts of Erik's 3D rooms.
- **Result:** A radar ping timed to the radar sweep (one every 9.67 s), equipment beeps timed to the blinking status lights (3.49 s), a fluorescent buzz where the tube lights flicker, and water sloshing in the wet lab (#19).

## 8. Music that changes with the area (2026-12-02)
- **Asked:**
  > What if the music changed in each room?

  Then, after the agent suggested variations per area instead of a new track in every room:

  > Do that, but make the variations quite different, while still clearly being variations of the same theme. Make them thematic and exuberant.
- **Result:** Four variations of the investigation theme with MusicGen-Melody, which keeps the tune: sparkling synths in the labs, jazz in the living spaces, a soaring orchestra on the bridge, pounding percussion in the engine area. Each matches the original's note in 77–89 % of moments, so it's still the theme, while being up to 13 times brighter. All five versions loop in sync and crossfade when the player changes area, so the music never restarts.
- **Why it worked:** "quite different, but still a variation" gave two measurable targets: closeness to the melody and distance in sound. Both were checked for every variation.

## 9. Polish after playing the merged game (2026-12-12)
- **Asked:** after the agent noticed that the sleeping rooms still played the original music, because the audio settings pointed at the old private cabins:
  > Yes, please fix it.

  And:

  > Make the footstep sound not overlap. If you change rooms twice in quick succession it plays twice. It should still play again, but the one from before should stop.
- **Result:** Both sleeping rooms now play the living variation. Any effect that plays again fades out its previous copy in 40 ms instead of stacking (#32).

## 10. Playtest feedback: two effects far too loud (2026-12-13)
- **Asked:**
  > The team says the sounds when you start talking to someone and when something is written in the journal are really loud.
- **Result:** The agent measured every effect the way it is heard in the game (EBU R128 loudness at its in-game volume) instead of by peak level. It found that the chair scrape and pen scratch were only 2 dB quieter than the recorded NPC voices, and inspecting papers was even louder. All effect volumes are now set from the measurement into tiers under the voices: everyday sounds −26 LUFS, story stings −21, storm events −24.
- **Why it mattered:** the levels had been matched by peak, which ignores how loud dense, scratchy sounds feel. Measuring perceived loudness fixed the whole set at once, not only the two sounds that were reported.

## What I learned about prompting
- **Specific beats long.** The sound prompts are 5–41 words (median 13), because AudioLDM and MusicGen were trained on short captions. Fixes came from naming the right thing: "rolling open on its rails and stopping with a soft clunk" instead of "sliding open", "slow, calm, low" plus a ban on "splashing".
- **Say what you don't want.** Negative prompts ("hiss", "silence", "fast percussion") fixed more failures than rewording.
- **Listen, don't only measure.** The thinking sound passed every measurement and still sounded wrong; one listening test fixed the selection rule.
- **Give feedback as a target, not a feeling.** "More exciting" and "quite different but still a variation" could be turned into checks (tempo and drums; melody match and brightness), so each result could be tested before I heard it.

## Appendix: every generation prompt

Each link opens the exact prompt the model received, its settings, what came out and why it was kept or rejected. The prompts are reproducible with the specs and scripts in [`audio/`](audio/) (`spec_v1.json` … `spec_v9.json`).

### Character sprites (image prompts, run by Erik)

| Character | Prompts | Result |
| --- | --- | --- |
| Maya Chen | [v1](../../prompts/assets/characters/maya_chen/v1.md) → [v2](../../prompts/assets/characters/maya_chen/v2.md) | [portrait from v2](../../prompts/assets/characters/maya_chen/v2.webp), accepted first try |
| Daniel Reyes | [v1](../../prompts/assets/characters/daniel_reyes/v1.md) → [v2](../../prompts/assets/characters/daniel_reyes/v2.md) | [portrait from v2](../../prompts/assets/characters/daniel_reyes/v2.webp), accepted first try |
| Olivia Hart | [v1](../../prompts/assets/characters/olivia_hart/v1.md) → [v2](../../prompts/assets/characters/olivia_hart/v2.md) | [portrait from v2](../../prompts/assets/characters/olivia_hart/v2.webp), accepted first try |
| Lucas Weber | [v1](../../prompts/assets/characters/lucas_weber/v1.md) → [v2](../../prompts/assets/characters/lucas_weber/v2.md) | [portrait from v2](../../prompts/assets/characters/lucas_weber/v2.webp), accepted first try |

### Music (MusicGen, MusicGen-Melody)

| Asset | Version | Status | Prompt (start) |
| --- | --- | --- | --- |
| accusation | [v1](../../prompts/assets/music/accusation/v1.md) | ✗ rejected | Tense dramatic build-up for a confrontation scene, insistent low string ostinato, deep … |
| accusation | [v2](../../prompts/assets/music/accusation/v2.md) | ✓ selected | Slow-building tense orchestral underscore for a quiet confrontation, low cello and … |
| accusation sting | [v1](../../prompts/assets/music/accusation_sting/v1.md) | ✓ selected | Short dramatic orchestral sting, one sudden deep brass and timpani hit followed by a … |
| ending | [v1](../../prompts/assets/music/ending/v1.md) | ✓ selected | Melancholic resolution theme, slow solo piano with warm sustained strings, bittersweet … |
| ending wrong | [v1](../../prompts/assets/music/ending_wrong/v1.md) | ✓ selected | Dark unresolved ending theme, low droning cello and double bass, dissonant sustained … |
| evidence found | [v1](../../prompts/assets/music/evidence_found/v1.md) | ✓ selected | Short soft mysterious chime, three bell-like celesta and piano notes rising, a quiet … |
| investigation bridge | [v1](../../prompts/assets/music/investigation_bridge/v1.md) | ✓ selected | Exuberant soaring orchestral variation of a mystery theme, sweeping strings, bold … |
| investigation engine | [v1](../../prompts/assets/music/investigation_engine/v1.md) | ✓ selected | Exuberant driving industrial variation of a mystery theme, pounding metallic … |
| investigation labs | [v1](../../prompts/assets/music/investigation_labs/v1.md) | ✓ selected | Exuberant shimmering electronic variation of a mystery theme, sparkling arpeggiated … |
| investigation living | [v1](../../prompts/assets/music/investigation_living/v1.md) | ✓ selected | Exuberant warm jazzy variation of a mystery theme, lively upright piano, walking … |
| investigation loop | [v1](../../prompts/assets/music/investigation_loop/v1.md) | ✓ selected | Minimal ambient underscore for a detective game, quiet and tense, soft low synth pad, … |
| opening swell | [v1](../../prompts/assets/music/opening_swell/v1.md) | ✓ selected | Cinematic low string swell rising into a single deep piano note, ominous opening of a … |
| present evidence | [v1](../../prompts/assets/music/present_evidence/v1.md) | ✓ selected | Short tense suspense stinger, a low piano cluster and a quick rising string swell, … |
| title theme | [v1](../../prompts/assets/music/title_theme/v1.md) | replaced | Dark cinematic mystery theme for a murder investigation aboard a research ship in a … |
| title theme | [v2](../../prompts/assets/music/title_theme/v2.md) | ✓ selected | Exciting cinematic thriller main theme for a murder mystery game at sea, driving … |
| title theme | [v3](../../prompts/assets/music/title_theme/v3.md) | ✗ rejected | Exciting cinematic thriller main theme for a murder mystery game at sea, driving … |

### Ambience and sound effects (AudioLDM)

| Asset | Version | Status | Prompt (start) |
| --- | --- | --- | --- |
| aft work deck | [v1](../../prompts/assets/sfx/aft_work_deck/v1.md) | ✓ selected | Strong wind howling on an open ship deck with crashing waves and sea spray |
| bridge | [v1](../../prompts/assets/sfx/bridge/v1.md) | ✓ selected | Radio static and short crackling radio transmissions, wind howling outside a ship's bridge |
| chair scrape | [v1](../../prompts/assets/sfx/chair_scrape/v1.md) | ✓ selected | A metal chair being pulled back and scraping on a floor |
| crew quarters | [v1](../../prompts/assets/sfx/crew_quarters/v1.md) | ✓ selected | Rain against a small porthole and the low creaking of a ship's hull inside a cabin |
| door steel | [v1](../../prompts/assets/sfx/door_steel/v1.md) | ✗ rejected | A heavy metal door opening and closing with a latch clunk |
| door steel | [v2](../../prompts/assets/sfx/door_steel/v2.md) | ✓ selected | A single heavy metal door closing with a loud latch clunk |
| dry lab | [v1](../../prompts/assets/sfx/dry_lab/v1.md) | ✗ rejected | Quiet computer fans whirring and soft keyboard typing in a small office |
| dry lab | [v2](../../prompts/assets/sfx/dry_lab/v2.md) | ✓ selected | Computer fans humming steadily in a small room with occasional keyboard typing |
| editing room | [v1](../../prompts/assets/sfx/editing_room/v1.md) | ✓ selected | Steady low computer hum and quiet hard drive clicking in a small room |
| engineering workshop | [v1](../../prompts/assets/sfx/engineering_workshop/v1.md) | ✗ rejected | Machinery rattling and metal tools clanking in an engine workshop |
| engineering workshop | [v2](../../prompts/assets/sfx/engineering_workshop/v2.md) | ✓ selected | Steady low rumble of machinery in a ship engine room with an occasional metal clank |
| equipment beeps | [v1](../../prompts/assets/sfx/equipment_beeps/v1.md) | ✗ rejected | Occasional soft electronic beeps from monitoring equipment in a quiet control room |
| fluorescent buzz | [v1](../../prompts/assets/sfx/fluorescent_buzz/v1.md) | ✓ selected | Steady electrical buzzing hum of a fluorescent light tube |
| footsteps metal | [v1](../../prompts/assets/sfx/footsteps_metal/v1.md) | ✓ selected | Footsteps walking on a metal floor |
| hull groan | [v1](../../prompts/assets/sfx/hull_groan/v1.md) | ✓ selected | Deep metallic groan of a ship hull straining in heavy waves |
| inspect device | [v1](../../prompts/assets/sfx/inspect_device/v1.md) | ✓ selected | Clicking buttons on an electronic device |
| inspect drawer | [v1](../../prompts/assets/sfx/inspect_drawer/v1.md) | ✗ rejected | A metal cabinet drawer sliding open |
| inspect drawer | [v2](../../prompts/assets/sfx/inspect_drawer/v2.md) | ✓ selected | A metal filing cabinet drawer rolling open on its rails and stopping with a soft clunk |
| inspect paper | [v1](../../prompts/assets/sfx/inspect_paper/v1.md) | ✓ selected | Picking up and handling sheets of paper |
| locked hint | [v1](../../prompts/assets/sfx/locked_hint/v1.md) | ✗ rejected | A single dull wooden knock |
| locked hint | [v2](../../prompts/assets/sfx/locked_hint/v2.md) | ✓ selected | A dull thud of a fist knocking once on a heavy wooden door |
| medical bay | [v1](../../prompts/assets/sfx/medical_bay/v1.md) | ✓ selected | Low ventilation hum and a soft refrigerator hum in a small clinic room |
| mess hall | [v1](../../prompts/assets/sfx/mess_hall/v1.md) | ✓ selected | Rain against a window, quiet ship hum and the occasional clink of a coffee mug |
| page turn | [v1](../../prompts/assets/sfx/page_turn/v1.md) | ✓ selected | Pages of a paper notebook being turned |
| pen scratch | [v1](../../prompts/assets/sfx/pen_scratch/v1.md) | ✓ selected | Writing quickly with a pen on paper |
| radar ping | [v1](../../prompts/assets/sfx/radar_ping/v1.md) | ✓ selected | A single soft sonar ping echoing on a ship's radar |
| radio crackle | [v1](../../prompts/assets/sfx/radio_crackle/v1.md) | ✓ selected | Short burst of static crackle from a handheld walkie-talkie |
| ship hum | [v1](../../prompts/assets/sfx/ship_hum/v1.md) | ✓ selected | Low constant hum of a ship engine and ventilation inside a steel vessel |
| storm window | [v1](../../prompts/assets/sfx/storm_window/v1.md) | ✓ selected | Heavy rain and strong gale wind beating against a ship window, stormy sea waves |
| thunder | [v1](../../prompts/assets/sfx/thunder/v1.md) | ✓ selected | Distant rolling thunder over the sea |
| ui click | [v1](../../prompts/assets/sfx/ui_click/v1.md) | ✗ rejected | A single soft click of a ballpoint pen |
| water lapping | [v1](../../prompts/assets/sfx/water_lapping/v1.md) | ✗ rejected | Water gently lapping and sloshing inside a small tank with an occasional drip |
| water lapping | [v2](../../prompts/assets/sfx/water_lapping/v2.md) | ✓ selected | Slow calm water sloshing back and forth in a large tank, low and gentle |
| wet lab | [v1](../../prompts/assets/sfx/wet_lab/v1.md) | ✗ rejected | Water pumps humming and water flowing through pipes in a laboratory, machinery hum |
| wet lab | [v2](../../prompts/assets/sfx/wet_lab/v2.md) | ✓ selected | Low steady hum of a water pump with gentle water flowing through pipes, muffled … |

### Thinking sound (Bark)

| Asset | Version | Status | Notes |
| --- | --- | --- | --- |
| thinking hum | [v1](../../prompts/assets/voice/thinking_hum/v1.md) | replaced | 6 takes of `Hmmmmmmmm...`; picked by steadiest pitch, which sounded like a held note |
| thinking hum | [v2](../../prompts/assets/voice/thinking_hum/v2.md) | ✓ selected | 32 takes of five thinking phrases; picked by pitch glide; 12 clips kept |
