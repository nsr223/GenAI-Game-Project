"""Measure whether each area version is still a variation of the reference and how different it sounds.

Usage: python variation_check.py REFERENCE.wav VARIANT.wav [...]
same-note  share of 0.5 s frames where the strongest pitch class matches the reference (chance ≈ 8 %)
profile    cosine similarity of the overall 12-note profile (key / harmony) with the reference
centroid   spectral centroid in Hz (brightness)
onsets/s   note or hit onsets per second (busyness, rhythm)
rms        loudness in dBFS
"""
import sys
import numpy as np, soundfile as sf, torch
from transformers.audio_utils import chroma_filter_bank

N_FFT, HOP = 16384, 4096


def load(f):
    x, sr = sf.read(f)
    return (x.mean(1) if x.ndim > 1 else x), sr


def chroma(x, sr):
    w = torch.tensor(x, dtype=torch.float32)
    S = torch.stft(w, n_fft=N_FFT, hop_length=HOP, window=torch.hann_window(N_FFT), center=True, return_complex=True).abs() ** 2
    F = torch.from_numpy(chroma_filter_bank(sampling_rate=sr, num_frequency_bins=N_FFT, tuning=0, num_chroma=12)).float()
    c = (F @ S).T.numpy()
    k = int(round(0.5 * sr / HOP))            # pool to ~0.5 s frames
    c = c[: len(c) // k * k].reshape(-1, k, 12).sum(1)
    return c


def describe(x, sr):
    h = 512
    S = np.abs(np.array([np.fft.rfft(x[i:i + 2048] * np.hanning(2048)) for i in range(0, len(x) - 2048, h)]))
    fr = np.fft.rfftfreq(2048, 1 / sr)
    centroid = float((S * fr).sum() / S.sum())
    flux = np.maximum(0, np.diff(np.log1p(S), axis=0)).sum(1)
    z = (flux - flux.mean()) / flux.std()
    onsets = sum(1 for i in range(1, len(z) - 1) if z[i] > 1.5 and z[i] >= z[i - 1] and z[i] >= z[i + 1])
    return centroid, onsets / (len(x) / sr), 20 * np.log10(np.sqrt(np.mean(x ** 2)))


ref, rsr = load(sys.argv[1])
cr = chroma(ref, rsr)
c, o, r = describe(ref, rsr)
print(f"{'reference':26s} same-note   —   profile   —   centroid {c:6.0f} Hz  onsets/s {o:4.1f}  rms {r:6.1f}")
for f in sys.argv[2:]:
    x, sr = load(f)
    cv = chroma(x, sr)
    n = min(len(cr), len(cv))
    same = float(np.mean(cr[:n].argmax(1) == cv[:n].argmax(1)))
    pa, pb = cr[:n].sum(0), cv[:n].sum(0)
    prof = float(pa @ pb / np.linalg.norm(pa) / np.linalg.norm(pb))
    c, o, r = describe(x, sr)
    print(f"{f.split('/')[-1]:26s} same-note {same:4.0%}  profile {prof:4.2f}  centroid {c:6.0f} Hz  onsets/s {o:4.1f}  rms {r:6.1f}")
