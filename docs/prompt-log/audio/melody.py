"""Variations of the investigation theme with MusicGen-Melody (facebook/musicgen-melody).

Usage: python melody.py SPEC.json REFERENCE.wav OUT_DIR [only_id ...]
The model follows the melody of REFERENCE through a chroma map: for every 0.128 s frame, which of the
12 pitch classes is strongest. transformers computes it with torchaudio, which has no build for this
torch version, so it is computed here the same way: |STFT|^2 (n_fft 16384, hop 4096, Hann, centred) →
chroma_filter_bank → strongest pitch class one-hot. Weights in bfloat16 (about 3 GB) to fit in 7 GB RAM.
"""
import json, sys, time, pathlib
import numpy as np, soundfile as sf, torch
from transformers import AutoTokenizer, MusicgenMelodyForConditionalGeneration
from transformers.audio_utils import chroma_filter_bank

torch.set_num_threads(2)
spec = json.load(open(sys.argv[1]))
ref, out = sys.argv[2], pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
only = set(sys.argv[4:])
SR, N_FFT, HOP = 32000, 16384, 4096

x, sr = sf.read(ref)
x = x.mean(1) if x.ndim > 1 else x
assert sr == SR, f"reference must be {SR} Hz"
w = torch.tensor(x, dtype=torch.float32)
S = torch.stft(w, n_fft=N_FFT, hop_length=HOP, window=torch.hann_window(N_FFT), center=True,
               return_complex=True).abs() ** 2                       # (freq, time)
F = torch.from_numpy(chroma_filter_bank(sampling_rate=SR, num_frequency_bins=N_FFT, tuning=0, num_chroma=12)).float()
chroma = (F @ S).T                                                    # (time, 12)
onehot = torch.zeros_like(chroma).scatter_(1, chroma.argmax(1, keepdim=True), 1.0)[None]
print("chroma frames", onehot.shape[1], "dominant pitch classes", np.bincount(chroma.argmax(1).numpy(), minlength=12).tolist(), flush=True)

name = "facebook/musicgen-melody"
tok = AutoTokenizer.from_pretrained(name)
model = MusicgenMelodyForConditionalGeneration.from_pretrained(name, dtype=torch.bfloat16)
model.eval()
rate = model.config.audio_encoder.sampling_rate

for s in spec:
    if only and s["id"] not in only:
        continue
    torch.manual_seed(s["seed"]); t0 = time.time()
    enc = tok([s["prompt"]], return_tensors="pt", padding=True)
    with torch.no_grad():
        a = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask,
                           input_features=onehot.to(torch.bfloat16), do_sample=True,
                           guidance_scale=s.get("guidance", 3.0), max_new_tokens=int(s["seconds"] * 50))
    audio = a[0, 0].float().numpy()
    base = out / f"{s['id']}_v{s['version']}"
    sf.write(str(base) + ".wav", audio, rate)
    meta = dict(s, kind="music", tool=f"{name} (transformers, bfloat16), melody reference: {pathlib.Path(ref).name}",
                sample_rate=rate, generation_seconds=round(time.time() - t0, 1))
    json.dump(meta, open(str(base) + ".json", "w"), indent=1)
    print(f"done {s['id']} v{s['version']} in {meta['generation_seconds']}s", flush=True)
