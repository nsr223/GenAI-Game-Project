"""Perceived loudness of every effect at its in-game volume, next to the voices and music.

Usage: python loudness.py frontend/static/audio
Needs ffmpeg and `pip install pyloudnorm`. Loudness follows EBU R128 (LUFS, frequency-weighted like
hearing). A short effect is judged by its loudest 0.4 s (momentary loudness); clips shorter than
0.4 s are padded with silence. In-game level = loudness + 20*log10(volume in audio.json).
Targets used for audio.json: NPC voices ≈ -12.5, everyday sounds -26, story stings -21,
storm and ship events -24, clicks -30.
"""
import json, math, subprocess, sys, pathlib
import numpy as np, pyloudnorm as pyln

root = pathlib.Path(sys.argv[1])
SR = 48000
meter = pyln.Meter(SR, block_size=0.4)


def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(root / f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def loudest(x):
    w, h = int(0.4 * SR), int(0.1 * SR)
    if len(x) < w:
        x = np.concatenate([x, np.zeros(w - len(x))])
    return max(meter.integrated_loudness(x[i:i + w]) if np.any(x[i:i + w]) else -99.0
               for i in range(0, len(x) - w + 1, h))


a = json.load(open(root / "audio.json"))
st = json.load(open(root / "statements.json"))
rows = [(name, fx["volume"], loudest(load(fx["file"]))) for name, fx in a["sfx"].items()]
first_statement = sorted((root / "voice/statements").glob("*.ogg"))[0].relative_to(root)
rows += [("NPC statement (voice)", st.get("volume", 1), loudest(load(first_statement))),
         ("thinking hmm (voice)", a["thinking"]["volume"], loudest(load(a["thinking"]["voices"]["female"][0]))),
         ("investigation music", a["music"]["investigation"]["volume"], loudest(load(a["music"]["investigation"]["file"])))]
print(f"{'sound':24s} {'loudest 0.4 s':>14s}  {'vol':>5s}  {'in game':>8s}")
for name, vol, l in sorted(rows, key=lambda r: -(r[2] + 20 * math.log10(r[1]))):
    print(f"{name:24s} {l:11.1f} LUFS  {vol:5.2f}  {l + 20 * math.log10(vol):6.1f}")
