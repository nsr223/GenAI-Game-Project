# Task 30B · First-person stairwells

The 2048 × 960 v1 masters followed level 40 mm guides at 1.60 m eye height, 1,568 px focal length and +8° / −8° yaw. The overlays show four tight SAM 3 door polygons and centered fixture lights. The upper porthole inset shows the 77 px radius centered at [894, 345] inside the brass bezel. The lower room is windowless. [Upper overlay](30b-upper-stairs-overlay.png) · [Lower overlay](30b-lower-stairs-overlay.png)

| Room | WebGL kB | With fallback and entry kB | `z_min` | `z_max` | Albedo / fallback WebP quality |
|---|---:|---:|---:|---:|---|
| `upper_stairs` | 917.3 | 1,297.2 | 2.3794 | 4.9794 | 87 / 83 |
| `lower_stairs` | 929.7 | 1,287.4 | 2.9294 | 5.8959 | 84 / 80 |

WebGL includes albedo, 16-bit SHARP depth and scene JSON. WebP recompression keeps the full room directory below 1.3 MB while preserving the masters and depth.

Suggested `frontend/scenes.json` boxes in percentage `[x, y, width, height]` after the centered 16:9 crop. Use `/static/rooms/<room>/fallback.webp` as each image.

| Room | Exit | Box | Polygon points | `depth_z` |
|---|---|---|---:|---:|
| `upper_stairs` | `bridge` | `[10.5, 11.6, 15.0, 46.3]` | 17 | −4.8938 |
| `upper_stairs` | `main_corridor` | `[70.4, 30.5, 10.8, 66.8]` | 8 | −4.1557 |
| `lower_stairs` | `main_corridor` | `[69.3, 17.6, 12.8, 36.7]` | 14 | −5.4786 |
| `lower_stairs` | `lower_corridor` | `[32.6, 59.1, 12.3, 36.9]` | 46 | −5.7915 |

Estimated API cost was **$0.126** for two Sunburst edits and two SAM 3 requests. SHARP ran locally. [OpenAI pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst) · [fal pricing](https://fal.ai/models/fal-ai/sam-3/image)

Three builder checks passed. Chromium traversed both rooms with the entries injected in WebGL and fallback modes. Click the lower door’s marker in WebGL tests because its bounding-box midpoint lands on the excluded handrail.
