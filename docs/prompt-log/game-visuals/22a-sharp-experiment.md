# Experiment 22A: Apple SHARP 3D Gaussian Splat on Mess Hall

## Goal and why
Our layered 2D cut-out prototype had two defects in live viewing: (1) a 24 px inpaint halo degraded edges around objects even at zero drift, and (2) moving the empty room as a flat plane made bolted furniture slide across the floor and detach from side walls. Test the strongest single-image 3D approach directly: convert the finished watercolour painting `prompts/assets/rooms/mess_hall/v7-2.webp` (2048 × 960) into a real **3D Gaussian Splat** using Apple's **SHARP (`ml-sharp`)**, and build a live browser viewer so we can compare it side-by-side against a 3D depth-mesh approach.

## Strict scope (parallel worker — do NOT touch other files)
- **You may create/edit ONLY:**
  - `frontend/static/rooms/experiments/sharp/` (all your output assets and viewer HTML/JS)
  - `course/evidence/22-sharp-vs-depth/sharp-report.md` (and optional preview screenshots inside `course/evidence/22-sharp-vs-depth/sharp-*.png`)
  - Temporary virtualenvs, model downloads, or caches strictly outside the repo (e.g. `/tmp/sharp-exp/` or `~/.cache/`).
- **Do NOT edit** `pyproject.toml`, `uv.lock`, `.venv`, `frontend/static/stage.js`, `frontend/static/rooms/layouts.json`, `frontend/static/rooms/mess_hall/`, `tools/`, or `tests/`.

## Steps
1. **Run Apple SHARP on `prompts/assets/rooms/mess_hall/v7-2.webp`:**
   - First check if `fal.ai` (using `FAL_KEY` from `.env`) hosts a SHARP endpoint; if not, install and run `apple/ml-sharp` (`https://github.com/apple/ml-sharp`) locally on this Apple M1 Pro (`arm64`, 61 GB free) inside an isolated environment at `/tmp/sharp-exp/` (e.g. `uv venv /tmp/sharp-exp/.venv`), using MPS if supported or CPU fallback. Do not modify the repo's `.venv`.
   - Convert `prompts/assets/rooms/mess_hall/v7-2.webp` to RGB PNG input if needed and generate the 3D Gaussian Splat `.ply` file.
   - Save the splat into `frontend/static/rooms/experiments/sharp/mess_hall.ply` (and if helpful for browser load speed, also create a compact `.splat` or `.spz` version — report both sizes).
2. **Build a live WebGL viewer at `frontend/static/rooms/experiments/sharp/index.html`:**
   - Load and render the SHARP splat in real time using a reliable web Gaussian Splat library (e.g. Three.js + `@sparkjsdev/spark` or `@mkkellogg/gaussian-splats-3d` or `gsplat` via ESM CDN, or vendored in `experiments/sharp/`).
   - **CRITICAL ORIENTATION CHECK:** SHARP outputs `.ply` in OpenCV coordinates (`+X right, +Y down, +Z forward`). Ensure the viewer transforms/orients the splat so the Mess Hall is **right-side up, unmirrored, facing forward, and framed identically to `v7-2.webp` at camera offset `(0, 0)`**.
   - **Camera & controls:**
     - Presets: `1× Subtle`, `3× Strong`, `6× Exaggerated` (default), `10× Extreme`.
     - Sliders: Horizontal camera shift, Vertical camera shift, Auto-sweep toggle (ON by default; pointer hover smoothly overrides), plus a `Free orbit` toggle so the user can also drag/zoom in 3D if desired.
     - Live HUD showing: FPS, splat count, file size (MB), camera offset, and load time.
     - Support `?embed=1` (hides extra chrome) and `window.addEventListener("message", ...)` accepting `{type: "camera", nx, ny, scale}` (where `nx, ny ∈ [-1, 1]` and `scale` is preset multiplier `1..10`) so a parent comparison page can synchronize Option A and Option B cameras live!
3. **Verify it actually renders cleanly:**
   - Serve `frontend/static` briefly on a free localhost port and check in a real headless browser (Playwright if installed in `/tmp` or system Chrome, or verify WebGL render + zero console errors) and inspect at least one rendered screenshot (centre + exaggerated left/right) to confirm it is right-side up, sharp, and not blank. Stop any temporary server when done.
4. **Report (< 300 words) in `course/evidence/22-sharp-vs-depth/sharp-report.md`:**
   - How SHARP ran (local MPS/CPU vs API), generation time, cost, splat count, file size(s), FPS.
   - Honest visual assessment of the ink-and-wash quality, whether table legs & cabinets stay locked to the floor/walls, and any disocclusion tears/floaters/blur at 1×, 6×, and 10×.

Placement: this machine (local), the user named it.
