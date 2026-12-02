# Experiment 23A: SHARP SPZ Size Reduction & Quality Benchmark

## Goal and why
Experiment 22A proved Apple SHARP 3DGS + SparkJS `dyno` normal-mapped lighting is the clear visual winner, but `frontend/static/rooms/experiments/sharp/mess_hall.spz` is **15.15 MB** (1,179,648 Gaussians). Across 8 core rooms, that would be ~120 MB in the repo. Measure how far we can shrink the `.spz` file (targeting **~8 MB**, **~5 MB**, and **~2.5–3 MB**) via principled Gaussian pruning/merging and SPZ quantization **without degrading the ink-and-wash watercolour sharpness** at 1× and 6× parallax.

## Strict scope (parallel worker — do NOT touch other files)
- **You may create/edit ONLY:**
  - `frontend/static/rooms/experiments/sharp-compress/` (compressed `.spz` files, pruning script, and live comparison viewer `index.html`)
  - `course/evidence/23-sharp-preflight/compress-report.md` (and comparison screenshots `course/evidence/23-sharp-preflight/compress-*.png`)
  - Temporary files outside the repo (e.g. `/tmp/sharp-compress/`).
- **Do NOT edit** `frontend/static/rooms/experiments/sharp/`, `frontend/static/stage.js`, `pyproject.toml`, `uv.lock`, `.venv`, `tools/`, or `tests/`.

## Steps
1. **Analyze and prune `frontend/static/rooms/experiments/sharp/mess_hall.ply` (1,179,648 Gaussians):**
   - Remember `/tmp/sharp-exp/.venv` already exists on this machine if you need Python packages, or use `uv run python` (numpy/Pillow are installed) plus whatever SPZ encoder 22A used (check how `mess_hall.spz` was encoded — e.g. `spz` / SparkJS `writeSpz` / Python SPZ v3 writer).
   - Design a principled importance score for pruning Gaussians (e.g. opacity × projected screen-space footprint `(sx * sy) / z^2` or opacity × volume, plus optionally removing tiny redundant/occluded splats or spatial deduplication, and checking SPZ fractional bits / coordinate precision!). Compare at least two pruning strategies briefly if helpful and keep the sharpest one.
   - Produce **three compressed SPZ candidates** in `frontend/static/rooms/experiments/sharp-compress/`:
     - `mess_hall_50pct.spz` (~590k Gaussians, target ~7–8 MB)
     - `mess_hall_33pct.spz` (~390k Gaussians, target ~4.5–5.5 MB)
     - `mess_hall_20pct.spz` (~235k Gaussians, target ~2.5–3.5 MB)
     (Also test if tightening SPZ coordinate quantization bits reduces file size further without visible artifacts!)
2. **Build a live A/B quality comparison viewer at `frontend/static/rooms/experiments/sharp-compress/index.html`:**
   - Reuse the Three.js + SparkJS 2.4.0 setup and multiplicative **`dyno` normal-mapped 3D lighting** from `frontend/static/rooms/experiments/sharp/index.html`.
   - Allow instant switching between:
     - **Original (15.15 MB, 1.18M)** (`../sharp/mess_hall.spz`)
     - **50% (~8 MB)**
     - **33% (~5 MB)**
     - **20% (~3 MB)**
   - Include `1×` / `6×` parallax presets, `Auto-sweep` toggle, `Storm & Sconce` / `Power Dip` / `Off` light toggle, and a **2× Zoom Crop** toggle (to inspect ink lines on the pots, noticeboard, and table feet up close!), plus live HUD showing FPS, splat count, file size (MB), and decode/load time.
3. **Measure objective + visual quality in headless Chrome WebGL:**
   - Serve `frontend/static` briefly on a free localhost port (NOT 7860, e.g. ephemeral port 0 / 8765; stop server when done).
   - Capture rendered frames of Original vs. 50%, 33%, and 20% at `centre (0, 0)` and `6× left` (and a zoomed crop of ink lines/table feet).
   - Compute **PSNR (dB)** and **mean/max RGB difference** vs. Original (15.15 MB) for each compressed variant, plus decode time and FPS, and verify **0 console errors**.
   - Open and visually inspect the rendered screenshots (especially thin ink lines, rivets, mugs, and disocclusion edges at 6×).
4. **Report (< 300 words) in `course/evidence/23-sharp-preflight/compress-report.md`:**
   - Clean comparison table: Variant · Gaussians · SPZ Size (MB) · Load Time · FPS · PSNR vs Original (centre & 6×) · Visible degradation?
   - Clear recommendation on the smallest size that stays indistinguishable from Original at game resolution, and projected total size for 8 core rooms.

Placement: this machine (local), the user named it.
