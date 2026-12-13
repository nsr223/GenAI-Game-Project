# Audio generation: scripts and evidence

Everything needed to reproduce the game's music and sound. Results and reasons per version are in `prompts/assets/CHANGELOG.md` → "Music and sound".

| File | Purpose |
|---|---|
| `spec_v1.json` … `spec_v9.json` | Exact prompts, negative prompts, durations and seeds of every MusicGen/AudioLDM generation (v3–v4 = round 2, v5–v6 = round 3, v7–v8 = round 4, v9 = round 5 area music) |
| `hum.py`, `humloop.py` | Thinking hum v1: six Bark takes, steady-hum measurement, loop cutter (replaced) |
| `hum2.py`, `hum2_male.py`, `trim_hum.py` | Thinking hum v2: thinking phrases across voice presets, first-sound trimming and pitch-glide shortlist |
| `melody.py`, `variation_check.py` | Round 5: area variations with MusicGen-Melody (own chroma map), and the check that they stay variations |
| `loudness.py` | Perceived loudness (EBU R128) of every effect at its in-game volume, next to the voices and music; used to set the effect volumes |
| `ui_test5.py` | Two room changes in quick succession: footsteps restart instead of overlapping |
| `ui_test4.py` | Round 5 check: which version of the music is audible in each area |
| `stage_layers.py` | Round 4: radar loop timed to the 3D radar sweep, beeps timed to the status lights |
| `ui_test3.py` | Round 4 check: room detail layers start and stop together |
| `ui_test2.py` | Round 3 check: identifies every played file, inspect sounds, random events, chair, evidence sting, both endings |
| `ui_test.py` | Headless-Chrome check of `frontend/static/audio.js` against the running player app (fake LLM, reply delayed 3 s) |
| `gen.py` | Runs MusicGen (`facebook/musicgen-small`) for music and AudioLDM (`cvssp/audioldm-s-full-v2`) for sound; writes WAV + settings JSON |
| `check.py` | Measures each clip (RMS, peak, loudness spread, band energy, spectral flatness) and draws spectrograms |
| `post.py` | Turns a raw clip into a game file: seamless loop crossfade, fades, level matching, OGG Vorbis |
| `logs.py` | Writes `prompts/assets/{music,sfx}/<id>/vN.md` from the settings JSON, so saved prompts match the model input word for word |
| `img/` | Spectrograms of every round, the locked-hint retry and the hum takes |

```bash
pip install torch transformers diffusers accelerate soundfile scipy matplotlib   # ffmpeg with libvorbis needed for post.py
python gen.py spec_v1.json raw/                     # ~4 min per 30 s track, ~2 min per 10 s effect on 2 CPU cores
python check.py raw/sheet.png raw/*.wav
python post.py raw/ship_hum_v1.wav frontend/static/audio/ambience/ship_hum.ogg loop -28
```

Same seed and settings give the same output only on the same library versions; small differences across machines are expected.
