# Experiment 22A: Apple SHARP 3D Gaussian Splat (Mess Hall)

## Run & Metrics
- **Execution:** `fal.ai` had no SHARP endpoint, so `apple/ml-sharp` ran locally on Apple M1 Pro (`arm64`) via PyTorch **MPS** in an isolated `/tmp/sharp-exp/.venv`. Input: `v7-2.webp` converted to 2048 × 960 RGB PNG (`f = 1568.30 px`, 30 mm eq.).
- **Timing & Cost:** **90.3 s** inference (**94.5 s** including PLY save; **136.9 s** total CLI time with checkpoint load). **$0.00** cost.
- **Outputs & Size:** **1,179,648** Gaussians:
  - [mess_hall.ply](../../../frontend/static/rooms/experiments/sharp/mess_hall.ply): **63.00 MB** (0.25 s local load)
  - [mess_hall.spz](../../../frontend/static/rooms/experiments/sharp/mess_hall.spz) (SPZ v3): **15.15 MB** (0.70 s local load; 0.48/255 mean RGB diff vs PLY)
- **Viewer FPS:** **60.0 FPS** in Chrome WebGL (`@sparkjsdev/spark` 2.4.0) with zero console errors.

## Visual Assessment
SHARP inferred coherent metric room depths from the single painting (table `2.69–3.28 m`, cabinets `3.47–3.54 m`, back wall `4.19 m`).

- **1× Subtle (`±2.2 cm`):** Virtually identical to `v7-2.webp`; ink linework and watercolour washes remain sharp with zero 2D inpaint halo.
- **6× Exaggerated (`±13.2 cm`):** Table flange feet stay locked onto floor rivets and both cabinets remain flush against walls—no floor sliding or wall detachment. Back table legs shift naturally behind front legs. Slight Gaussian softness appears only on narrow (~2–3 px) newly uncovered slivers beside the coffee station.
- **10× Extreme (`±22.0 cm` H, `±12.0 cm` V):** Geometry remains grounded with no floating debris in mid-air. Small (~4–6 px) pale stretched disocclusion smears appear at the coffee cabinet's upper-left corner and above the strapped pots/coffee maker on vertical lift, alongside a hairline edge crop at the bottom floor border.

Screenshots: [centre](sharp-centre.png) · [1× right](sharp-1x-right.png) · [6× left](sharp-6x-left.png) · [6× right](sharp-6x-right.png) · [10× left](sharp-10x-left.png) · [10× right](sharp-10x-right.png)
