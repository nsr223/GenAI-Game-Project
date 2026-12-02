# Task 27B: Wet Lab v1 & Dry Lab v1 — 3D Room Bundles

## Summary
Generated canon-accurate `2048 × 960` ink-and-wash master paintings (`v1.webp`) and SHARP-baked 3D room bundles for `wet_lab` and `dry_lab` on the first generation attempt. Both rooms place exterior storm portholes strictly on the far back hull wall (`y1`), keep all walls vertical with no paper borders or legible text, avoid crime-scene spoilers (no body, blood, or weapon-spotlighted reference mass in `wet_lab`), and avoid sine-wave displays in `dry_lab`.

## API Calls, Timing & Bundle Metrics
- **OpenAI `gpt-image-2.6-sunburst` (`quality="high"`, `2048 × 960`):** 2 edit calls (`wet_lab` 47.9 s, `dry_lab` 40.7 s); est. ~$0.16–$0.25 total.
- **fal.ai SAM 3 (`fal-ai/sam-3/image`):** 11 unique cached segmentation calls across both rooms (~$0.01–$0.03 total).
- **Local Apple SHARP (MPS):** `wet_lab` 428 s total (incl. checkpoint load), `dry_lab` 692 s total; `--skip-sharp` refinement < 15 s.

| Room | `albedo.webp` | `depth.png` | `scene.json` | Bundle (`a+d+s`) | `fallback.webp` | `z_min` / `z_max` | Hotspots |
|---|---|---|---|---|---|---|---|
| `wet_lab` | 738.2 KB | 520.2 KB | 12.6 KB | **1271.0 KB** (1.24 MB) | 683.8 KB | `3.2515` / `5.8395` | 9 / 9 |
| `dry_lab` | 668.7 KB | 513.5 KB | 6.8 KB | **1189.0 KB** (1.16 MB) | 618.2 KB | `2.9634` / `5.1522` | 6 / 6 |

## Verification
- **Overlays (`27b-wet-lab-overlay.png`, `27b-dry-lab-overlay.png`):** Visually verified all 9 `wet_lab` and 6 `dry_lab` polygons (`>= 6` pts, `depth_z` in `[-5.67, -3.38]`), back-wall porthole circles, and overhead lights.
- **`dry_lab` NPC pin:** `maya_chen` at `[0.45, -0.52, -2.35]` projects to `(1324.3, 827.0)` on open deck, **91.0 px** clear of all hotspot boxes.

## Suggested `frontend/scenes.json` Fallback Boxes
```json
"wet_lab": {
  "image": "/static/rooms/wet_lab/fallback.webp",
  "wet_lab_sampling_apparatus": [40, 28, 17, 46],
  "wet_lab_calibration_station": [58, 48, 14, 27],
  "wet_lab_sample_bench": [17, 46, 23, 52],
  "wet_lab_treatment_unit": [72, 32, 13, 42],
  "wet_lab_workstation": [30, 32, 8, 15],
  "wet_lab_storage_cabinet": [14, 16, 13, 58],
  "wet_lab_door_main": [1, 11, 11, 83],
  "wet_lab_viewing_panel": [4, 25, 5, 18],
  "lab_internal_door": [88, 11, 11, 86],
  "main_corridor": [1, 11, 11, 83],
  "dry_lab": [88, 11, 11, 86]
},
"dry_lab": {
  "image": "/static/rooms/dry_lab/fallback.webp",
  "dry_lab_analysis_terminal": [14, 31, 23, 46],
  "dry_lab_experiment_index": [38, 46, 10, 31],
  "dry_lab_shared_workstation": [48, 31, 27, 45],
  "dry_lab_document_shelf": [70, 20, 15, 22],
  "dry_lab_viewing_panel": [91, 24, 6, 19],
  "lab_internal_door": [1, 9, 11, 89],
  "wet_lab": [1, 9, 11, 89],
  "main_corridor": [88, 9, 11, 89]
}
```
