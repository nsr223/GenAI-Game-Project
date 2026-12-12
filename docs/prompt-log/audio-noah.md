# Prompt log: Noah's character sprite prompts, music and sound

Coding agent: Claude (Claude Opus 5.5) in a Claude cloud session with access to the repo. Scope: sprite prompts for Maya, Daniel, Olivia and Lucas; all music, ambience and sound effects; `frontend/static/audio.js`.

My requests are quoted with spelling and wording cleaned up; the meaning is unchanged. Results and every generation prompt are logged in [`prompts/assets/CHANGELOG.md`](../../prompts/assets/CHANGELOG.md), with scripts in [`audio/`](audio/).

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

## What I learned about prompting
- **Specific beats long.** The sound prompts are 5–41 words (median 13), because AudioLDM and MusicGen were trained on short captions. Fixes came from naming the right thing: "rolling open on its rails and stopping with a soft clunk" instead of "sliding open", "slow, calm, low" plus a ban on "splashing".
- **Say what you don't want.** Negative prompts ("hiss", "silence", "fast percussion") fixed more failures than rewording.
- **Listen, don't only measure.** The thinking sound passed every measurement and still sounded wrong; one listening test fixed the selection rule.
- **Give feedback as a target, not a feeling.** "More exciting" and "quite different but still a variation" could be turned into checks (tempo and drums; melody match and brightness), so each result could be tested before I heard it.
