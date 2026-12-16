# Eye-level room stage, version 2

The 40 mm lens shows 48.5° × 28.44°. Exports are 2048 × 960 and 20% wider. Positions are in metres. Positive yaw turns right. Negative Y is behind the threshold.

| Room | Eye (X, Y, Z) | Turn / down | Horizon | Ceiling at centre | Floor at centre / export area |
|---|---|---|---|---|---|
| Medical Bay | (0.66, −0.48, 1.65) | 11.5° / 12.75° | Level, y = 51.4 px | 0/960 | 246/960 / 7.86% |
| Mess Hall | (2.60, −0.35, 1.65) | 0° / 10.25° | Level, y = 137.4 px | 0/960 | 32/960 / 12.44% |

The bay’s original desk and terminal could not share the frame. The 2.7 × 4.6 m footprint adds 3.5% area. The diagonal view puts the records terminal and cabinet along the rear wall and the desk on the left. The exam station leaves a 1.30 m aisle on its open long side. The doorway shifts toward the aisle and Olivia’s anchor sits in it. The Mess Hall aim fits both the table base and the noticeboard with the original fixture placements.

| Fixture | Centred silhouette visible | Export area |
|---|---:|---:|
| Examination station | 96.08% | 14.98% |
| Records terminal | 99.69% | 9.32% |
| Supply cabinet | 78.49% | 11.27% |
| Report desk | 79.19% | 10.20% |
| Mess table | 100.00% | 18.47% |
| Galley counter | 92.01% | 10.82% |
| Noticeboard | 100.00% | 2.48% |
| Coffee station | 100.00% | 11.14% |

Visibility compares centred mask pixels with the full projected silhouette. Export area uses the full mask.

## Image review

- **Medical Bay.** The guide shows the floor aisle and all fixtures. The desk base crops and partly overlaps the cabinet. The screenshot shows four markers and Olivia’s pin above the terminal. [Guide](../img/15b-medical-bay-guide.webp)
- **Mess Hall.** The guide shows the full table, which partly overlaps the galley. The noticeboard is near the top edge. The screenshot puts Thomas below the board and the coffee station tight to the right edge. [Guide](../img/15b-mess-hall-guide.webp)

## Browser checks

- Chrome 158 passed 48 image clicks at left, centre and right drift across 1440 × 900 and 390 × 844. The sole bottom control reached Main corridor. Crew Quarters kept its flat image. Click coordinates are in the local evidence.
- Depth spans 0–255 and brightens toward the camera on clear floor. Each mask has four fixture colours.
- Table shifted 198 px across full drift versus 186 px for the noticeboard. Reduced-motion canvas captures matched pixel for pixel. Reduced-motion and hidden tabs ran zero animation callbacks.
- WebGL off, forced render error and context loss restored flat controls. A temporary WebP was selected automatically and an in-view exit worked.
- 173 tests passed. Browser consoles were clean. Test processes closed.
