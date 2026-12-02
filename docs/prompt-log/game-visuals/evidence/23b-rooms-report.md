# Experiment 23B: Back-Wall Porthole Mess Hall v10 & Medical Bay SHARP Validation

## Generation, SHARP & Viewer Metrics
- **OpenAI Image Edits (`gpt-image-2.6-sunburst`, `2048×960`, `quality: "high"`):** **2 calls** (both accepted on first attempt; **~$0.13** total est.):
  - [mess_hall/v10.webp](../../../prompts/assets/rooms/mess_hall/v10.webp): 1 masked edit on `v7-2.webp` (`37.0 s`, `1,815` in / `1,048` out tokens, est. `~$0.06`).
  - [medical_bay/v1.webp](../../../prompts/assets/rooms/medical_bay/v1.webp): 1 two-image edit on `medical_bay/guide.png` + `swatch/v1.webp` (`42.2 s`, `3,566` in / `1,048` out tokens, est. `~$0.07`).
- **Apple SHARP (`mps`, `$0.00`):**
  - [mess_hall_v10.spz](../../../frontend/static/rooms/experiments/sharp-rooms/mess_hall_v10.spz): **16.8 s** inference (**38.8 s** CLI), **1,179,648** Gaussians, **15.07 MB** SPZ v3 (**0.59 s** WebGL load).
  - [medical_bay.spz](../../../frontend/static/rooms/experiments/sharp-rooms/medical_bay.spz): **19.6 s** inference (**41.8 s** CLI), **1,179,648** Gaussians, **15.08 MB** SPZ v3 (**0.34 s** WebGL load).
- **Multi-Room Viewer ([index.html](../../../frontend/static/rooms/experiments/sharp-rooms/index.html)):** **60.0 FPS** in headless Chrome WebGL across all three rooms (`0` console/page errors).

## Visual Assessment
- **Mess Hall v10:** Left interior wall (`x0`) porthole is cleanly removed and replaced with continuous cream riveted steel bulkhead; matching storm porthole now sits on the far hull wall (`y1`) between the vertical pipe and cork noticeboard, aligning with `docs/world_bible.md` §2.2. Furniture, table legs, and pots remain grounded at `6×` (`±13.2 cm`), while `Power Dip` storm lightning radiates naturally from the back-wall porthole alongside the warm amber sconce.
- **Medical Bay v1:** Angled doorway perspective (`yaw: 11.5°`, `2.57 m` median depth) preserves strictly vertical edges, ink-and-wash hand, parallel desk pen, back-wall-only storm porthole, and zero canon violations. At `6×` parallax, the foreground report desk cleanly occludes/reveals the tall supply cabinet behind it, the berth stays planted on the deck, and the articulated lamp separates in front of the right bulkhead. Only minor (`~3–5 px`) disocclusion softness appears behind the right edge of the foreground desk and lamp shade at `6×`, plus slight outer-edge framing tightness because foreground objects sit closer (`2.3 m` vs `2.7 m` in Mess Hall). `dyno` `Power Dip` isolates the pillow under the clinical lamp while cool lightning grazes the diagnostic console.

Screenshots: Mess Hall v10 ([centre](room-mess-hall-v10-centre.png), [6× left](room-mess-hall-v10-6x-left.png), [6× right](room-mess-hall-v10-6x-right.png), [dip](room-mess-hall-v10-dip.png)) · Medical Bay v1 ([centre](room-medical-bay-v1-centre.png), [6× left](room-medical-bay-v1-6x-left.png), [6× right](room-medical-bay-v1-6x-right.png), [dip](room-medical-bay-v1-dip.png)).
