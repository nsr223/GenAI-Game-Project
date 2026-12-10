"""Build the 3D-stage detail layers, timed to Erik's stage.js animations.

Usage: python stage_layers.py RAW_DIR OUT_AUDIO_DIR
radar_ping.ogg      one ping per sweep. stage.js radar_sweep turns at 0.65 rad/s x speed 1.0
                    (bridge), so the beam passes a point every 2*pi/0.65 = 9.667 s. The generated
                    "ping" was a held tone, so it gets a ping envelope: 5 ms attack, exponential decay
                    (tau 0.35 s).
equipment_beeps.ogg two single beeps cut from equipment_beeps_v1 (which beeped ~4 times a second),
                    one per status_led pulse: sin(t*1.8) peaks every 2*pi/1.8 = 3.49 s.
fluorescent_buzz.ogg, water_lapping.ogg: seamless loops via post.py.
"""
import subprocess, sys, tempfile, pathlib
import numpy as np, soundfile as sf

raw, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])


def encode(x, sr, dst):
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        sf.write(tmp.name, x.astype(np.float32), sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-ar", "44100", "-c:a", "libvorbis",
                        "-q:a", "5", dst], check=True)
    print("wrote", dst, f"{len(x) / sr:.3f} s")


def peak(x, db):
    return x * 10 ** (db / 20) / np.abs(x).max()


# Radar: one shaped ping in a loop exactly one sweep long.
x, sr = sf.read(raw / "radar_ping_v1.wav")
p = x[int(0.1 * sr):int(1.6 * sr)].copy()
t = np.arange(len(p)) / sr
p *= np.minimum(t / 0.005, 1) * np.exp(-t / 0.35)
period = 2 * np.pi / 0.65
loop = np.zeros(int(round(period * sr)))
loop[:len(p)] = peak(p, -6)
encode(loop, sr, out / "ambience/radar_ping.ogg")

# Beeps: the two strongest separate high-frequency transients, one per LED pulse.
x, sr = sf.read(raw / "equipment_beeps_v1.wav")
hp = np.diff(x, prepend=x[0])
env = np.convolve(np.abs(hp), np.ones(int(0.01 * sr)) / int(0.01 * sr), "same")
picks = []
for i in np.argsort(env)[::-1]:
    if all(abs(i - j) > int(1.0 * sr) for j in picks) and int(0.3 * sr) < i < len(x) - int(0.3 * sr):
        picks.append(i)
    if len(picks) == 2:
        break
beeps = []
for i in sorted(picks):
    b = x[i - int(0.01 * sr): i + int(0.14 * sr)].copy()
    fo = int(0.04 * sr); b[-fo:] *= np.linspace(1, 0, fo); b[:int(0.003 * sr)] *= np.linspace(0, 1, int(0.003 * sr))
    beeps.append(peak(b, -8))
    print("beep at", round(i / sr, 3), "s")
led = 2 * np.pi / 1.8
loop = np.zeros(int(round(2 * led * sr)))
loop[:len(beeps[0])] += beeps[0]
s = int(round(led * sr)); loop[s:s + len(beeps[1])] += beeps[1]
encode(loop, sr, out / "ambience/equipment_beeps.ogg")
