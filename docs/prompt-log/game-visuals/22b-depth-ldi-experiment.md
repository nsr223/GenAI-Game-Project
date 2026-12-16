# Experiment 22B: 3D Depth-Mesh LDI + Zero-Halo High-Quality Plate on Mess Hall

## Goal and why
Our layered 2D cut-out prototype had two defects in live viewing:
1. **Degraded edges even at zero drift:** `empty.png` pasted a `quality: medium` inpaint back inside a +16 px grown mask + 8 px feather, overwriting 74,126 visible pixels outside the objects (bleaching the floor shadow around the table feet and adding a left-wall seam).
2. **Objects moving within the room:** `empty.png` slid as a rigid flat plane at back-wall depth (`0.48×`), so table feet (`1.00×`) slid twice as fast as the floor studs directly under them, and cabinets (`0.80×`) detached from their side walls.

Build a clean experimental **Option B (3D Depth-Mesh LDI)** for `prompts/assets/rooms/mess_hall/v7-2.webp` to compare side-by-side live against Apple SHARP (Option A).

## Strict scope (parallel worker — do NOT touch other files)
- **You may create/edit ONLY:**
  - `frontend/static/rooms/experiments/depth-ldi/` (all your output assets, helper script if needed, and viewer HTML/JS)
  - `course/evidence/22-sharp-vs-depth/depth-ldi-report.md` (and optional preview screenshots inside `course/evidence/22-sharp-vs-depth/depth-ldi-*.png`)
  - Cache files strictly outside the repo (e.g. `~/.cache/beneath-the-surface/depth-ldi/`).
- **Do NOT edit** `pyproject.toml`, `uv.lock`, `.venv`, `frontend/static/stage.js`, `frontend/static/rooms/layouts.json`, `frontend/static/rooms/mess_hall/`, `tools/`, or `tests/`.

## Steps
1. **Zero-halo `quality: "high"` empty-room plate (`empty-high.png`):**
   - Keys `OPENAI_API_KEY` and `FAL_KEY` are in `.env` (never print secret values).
   - Input master: `prompts/assets/rooms/mess_hall/v7-2.webp` (2048 × 960). Existing tight SAM 3 masks are in `frontend/static/rooms/mess_hall/layers/{mess_table,galley_counter,mess_coffee_station}-mask.png` (note their origins in `manifest.json` — place each mask onto the full 2048 × 960 canvas!).
   - Run ONE OpenAI image edit (`gpt-image-2.6-sunburst`, `2048 × 960`, **`quality: "high"`**) to produce an empty room without the table, galley counter, or coffee station (use a moderately dilated inpaint mask so OpenAI cleanly erases object silhouettes, and prompt it cleanly based on `prompts/assets/rooms/mess_hall/v9.md` so the floor under the table continues naturally without bright rings around removed pedestals).
   - **CRITICAL ZERO-HALO PASTE-BACK:** Build `frontend/static/rooms/experiments/depth-ldi/empty-tight.png` by pasting the high-quality edit back onto `v7-2.webp` **ONLY inside the tight union of the three object masks** (at most 1 px dilation, feathered **inward** 2–3 px inside the object interior so **0 pixels outside the tight masks are altered**!).
   - Also export the three crisp RGBA cut-outs (`mess_table.png`, `galley_counter.png`, `mess_coffee_station.png`) directly from `v7-2.webp` using those tight masks (1 px anti-aliased edge) plus `meta.json` with origins and contact rows.
   - Verify & measure: compositing the three layers onto `empty-tight.png` at `drift = 0` must have **near-zero pixel difference vs `v7-2.webp`** outside the 1 px seam (report exact pixel count with diff > 5 and max diff!).
2. **Continuous per-pixel 3D depth maps (so floor & side walls move WITH the objects!):**
   - Check fal.ai's hosted single-image depth endpoints (e.g. `fal-ai/imageutils/marigold-depth`, `fal-ai/image-preprocessors/depth-anything/v2`, or any newer Depth Anything / Iris-Z / Marigold V2 endpoint via `curl -s https://fal.ai/models/.../llms.txt`) and pick the **highest-resolution, cleanest depth model** available on fal.ai (prefer true linear/disparity 16-bit or smooth float depth over coarse 8-bit).
   - Run it on BOTH `empty-tight.png` → `empty-depth.png` AND `v7-2.webp` → `master-depth.png` (2048 × 960 grayscale/16-bit PNG where higher value = closer to camera, i.e. disparity `∝ 1/Z`).
   - **CRITICAL CONTACT-LOCK CALIBRATION:** Normalize `empty-depth.png` and calibrate each object's region in `master-depth.png` (linear scale + offset per object, or smooth alignment) so that along each object's **floor-contact and wall-contact boundary pixels**, `disparity_object ≈ disparity_empty_room`! Report the mean & max contact-boundary disparity gap before and after calibration.
   - Also compute an **Analytical Room-Shell depth map** (`analytical-depth.png`) from the painted back-wall corners (`xL ≈ 361, xR ≈ 1746, yBack ≈ 652`, horizon `y = 150`: `invZ(x,y) = max(1, (y-150)/(652-150), (1024-x)/(1024-361), (x-1024)/(1746-1024))`) so the user can compare **AI Depth Mesh** vs **Analytical Room-Shell** vs **Old Flat Plate** live in one click!
3. **Build a live WebGL 3D Depth-Mesh viewer at `frontend/static/rooms/experiments/depth-ldi/index.html`:**
   - Render in pure WebGL2 (or Three.js / PixiJS) as **dense displaced 3D triangle meshes** (e.g. 256 × 128 grid for `empty-tight.png` displaced in vertex shader by `empty-depth.png`, plus a dense displaced mesh per object cut-out displaced by its contact-locked per-pixel depth from `master-depth.png`, with crisp alpha cutout in the fragment shader!).
   - Displace vertices strictly along true camera parallax: `x' = x - camX * disparity`, `y' = y - camY * disparity` (so at any contact point where `disparity_object === disparity_floor`, the object's feet and cabinet edges have **0.00 px relative slip against the floor and walls**!).
   - **Controls (matching Experiment 22A):**
     - Presets: `1× Subtle (6 px)`, `3× Strong (18 px)`, `6× Exaggerated (36 px)` (default), `10× Extreme (60 px)`.
     - Sliders: Horizontal drift, Vertical parallax (default 0 or small so you can test both horizontal-only and 2D!), Auto-sweep toggle (ON by default; pointer hover smoothly overrides).
     - Mode toggle: **`AI Depth Mesh (LDI)`** (default) · **`Analytical Room Shell`** · **`Old Flat Plate (before fix)`** · **`Empty plate only`** · **`Show Depth Map`**.
     - Live HUD showing FPS, mode, drift px, and contact-lock status.
     - Support `?embed=1` (hides extra chrome) and `window.addEventListener("message", ...)` accepting `{type: "camera", nx, ny, scale}` so a parent comparison page can synchronize Option A and Option B cameras live!
4. **Verify & report (< 300 words) in `course/evidence/22-sharp-vs-depth/depth-ldi-report.md`:**
   - Verify the page renders cleanly with zero console errors (serve briefly on a free localhost port and inspect if headless Chrome/Playwright is available; stop server afterwards).
   - Report: exact API calls & estimated cost, `drift = 0` pixel diff vs master `v7-2.webp`, contact-lock alignment error, total asset sizes, and honest visual assessment at 1×, 6×, and 10×.

Placement: this machine (local), the user named it.
