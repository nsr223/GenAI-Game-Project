# Experiment 22B — 3D Depth-Mesh LDI Report (Mess Hall)

## Pipeline & API Cost
- **Plate:** 1 OpenAI `gpt-image-2.6-sunburst` edit (`2048×960`, `quality: "high"`, `1,653` in / `1,048` out tokens, est. `~$0.06`), pasted onto `v7-2.webp` inside `+1 px` dilated SAM 3 union with `2–3 px` inward tone-match feathering (`empty-tight.png`).
- **Depth:** `fal-ai/image-preprocessors/depth-anything/v2` (2 calls, `$0/compute s`; cleaner than `fal-ai/iris-z`, which flagged the pipe as sky `1.0` in 2 `ensemble_size=3` calls, `$0.06`). Affinely fit to analytical room shell (`r = 0.979`, `RMSE = 0.025`), saved as 16-bit PNGs (`empty-depth.png`, `master-depth.png`, `analytical-depth.png`).

## Verification
- **`drift = 0` vs `v7-2.webp`:** `0` pixels altered outside `+1 px` union (`max diff = 0`). Composited cutouts yield **0 px** with `diff > 5` outside the `1 px` seam (`361 px` at `diff = 1`); `12,898 px` (`max = 212`) on the `1 px` AA border.
- **Contact-lock gap (before → after):**
  - `mess_table` (`1,139` px): mean `0.0089 → 0.0000`, max `0.0471 → 0.0000` (`0.000 px @6×`).
  - `galley_counter` (`2,523` px): mean `0.0084 → 0.0000`, max `0.0191 → 0.0000`.
  - `mess_coffee_station` (`2,330` px): mean `0.0077 → 0.0000`, max `0.0196 → 0.0000`.
- **Assets:** **5.29 MB** (`5,549,025 B`: `empty-tight.png` `3.04 MB`, cutouts `1.27 MB`, depth PNGs `1.11 MB`, `meta.json` `1.8 KB`).
- **Browser:** Headless Chrome (`1440×900`) ran at `60 FPS`, **0 console errors**; `?embed=1` and `postMessage` sync verified.

## Visual Assessment
- **1× (6 px):** Crisp edges, natural floor shadow, zero halo or slip (`depth-ldi-1x-left.png`).
- **6× (36 px):** Pedestals lock onto floor studs and cabinets stay flush to walls vs `~18.7 px` slip and bleached halo in `Old Flat Plate` (`depth-ldi-6x-left.png`, `depth-ldi-old-6x-left.png`).
- **10× (60 px):** Contacts hold without clipping; only a faint `1 px` hairline from the outer diagonal table ink stroke shows when unoccluded (`depth-ldi-10x-left.png`).
