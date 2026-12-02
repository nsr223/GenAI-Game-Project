"""Thinking sounds v2: short, natural "hmm"/"uhh" vocalisations with Bark, kept whole (no looping).

Usage: python hum2.py OUT_DIR
Per take: raw WAV + trimmed WAV (voiced region + 0.15 s padding, max 3 s) + JSON with:
  voiced_s  - seconds of voiced frames (autocorrelation > 0.6, louder than -40 dBFS)
  glide     - pitch range across voiced frames, (p90 - p10) / median; a pondering "hmm" glides (> 0.12),
              a held note (v1's problem) stays flat (< 0.05)
"""
import json, sys, time, pathlib
import numpy as np, soundfile as sf, torch
from transformers import AutoProcessor, BarkModel

torch.set_num_threads(2)
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
TEXTS = ["Hmm...", "Hmmm... hmm.", "Uhh... hmm.", "Hmm, let me think...", "Mmm... [sighs]"]
VOICES = {"male": "v2/en_speaker_6", "female": "v2/en_speaker_4"}
SEEDS = [1, 2]


def analyse(x, sr):
    w = int(0.03 * sr); voiced, f0s = [], []
    for i in range(0, len(x) - w, w):
        seg = x[i:i + w]
        rms = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)
        ac = np.correlate(seg, seg, "full")[w - 1:]
        lo, hi = int(sr / 400), int(sr / 70)
        lag = lo + int(np.argmax(ac[lo:hi]))
        v = ac[0] > 0 and ac[lag] / ac[0] > 0.6 and rms > -40
        voiced.append(v)
        if v:
            f0s.append(sr / lag)
    f0s = np.array(f0s)
    if len(f0s) > 3:  # fold octave errors around the median
        med = np.median(f0s)
        f0s = np.where(f0s > med * 1.6, f0s / 2, np.where(f0s < med / 1.6, f0s * 2, f0s))
    glide = float((np.percentile(f0s, 90) - np.percentile(f0s, 10)) / np.median(f0s)) if len(f0s) > 3 else 0.0
    idx = np.flatnonzero(voiced)
    span = (idx[0] * w / sr, (idx[-1] + 1) * w / sr) if len(idx) else (0, 0)
    return sum(voiced) * w / sr, glide, span


p = AutoProcessor.from_pretrained("suno/bark-small")
m = BarkModel.from_pretrained("suno/bark-small")
sr = m.generation_config.sample_rate
for voice, preset in VOICES.items():
    for t_i, text in enumerate(TEXTS):
        for seed in SEEDS:
            take = f"{voice}_{t_i}_{seed}"
            torch.manual_seed(seed); t0 = time.time()
            with torch.no_grad():
                a = m.generate(**p(text, voice_preset=preset), do_sample=True).cpu().numpy().squeeze()
            sf.write(out / f"{take}_raw.wav", a, sr)
            voiced_s, glide, (s, e) = analyse(a, sr)
            s, e = max(0, s - 0.15), min(len(a) / sr, e + 0.15, s + 3.0)
            sf.write(out / f"{take}.wav", a[int(s * sr):int(e * sr)], sr)
            meta = dict(take=take, voice=voice, preset=preset, prompt=text, seed=seed, raw_seconds=round(len(a) / sr, 2),
                        kept=[round(s, 2), round(e, 2)], voiced_s=round(voiced_s, 2), glide=round(glide, 3),
                        generation_seconds=round(time.time() - t0))
            json.dump(meta, open(out / f"{take}.json", "w"), indent=1)
            print("done", take, f"voiced {voiced_s:.2f}s glide {glide:.2f} kept {e - s:.2f}s", flush=True)
