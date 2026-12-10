# Task 30A · First-person corridors

Both 2048 × 960 masters follow level 40 mm guides at 1.60 m eye height. Main v2 deepens the cool shadows and clarifies the warm descent. Lower v1 uses a −6° yaw and preserves the wheel-dogged engine-room door.

| Corridor | Exits | All runtime files (kB) | Mesh payload (kB) | Depth range |
|---|---:|---:|---:|---|
| [main_corridor](30a-main-corridor-overlay.png) | 8/8 | 1262.6 | 874.4 | 2.3994 to 11.7355 |
| [lower_corridor](30a-lower-corridor-overlay.png) | 4/4 | 1290.9 | 860.4 | 1.8481 to 10.8700 |

Estimated API cost $0.195 from 3 image edits ($0.175) and 4 SAM 3 requests ($0.020). SHARP ran locally. [OpenAI pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst) · [fal pricing](https://fal.ai/models/fal-ai/sam-3/image)

Both overlays were visually checked. All exit polygons have ≥4 points and `depth_z < −0.5`. Three main and two lower light positions reproject to their painted centers within one pixel. The runtime albedo and fallback WebPs were re-encoded from the lossless masters to meet the 1.3 MB limit including fallback.

Existing stage suite before registration yielded 14 passes and 17 optional Playwright skips. Merge both room entries and the fallback boxes, then smoke-test room-to-room clicks.

## Suggested `scenes.json` boxes

Percentages are `[x, y, width, height]`.

`main_corridor` uses `/static/rooms/main_corridor/fallback.webp`.

- `wet_lab` `[5.86, 29.17, 11.77, 70.83]`
- `dry_lab` `[23.00, 37.19, 5.62, 49.27]`
- `mess_hall` `[31.35, 42.08, 3.66, 34.17]`
- `medical_bay` `[82.28, 29.17, 12.11, 70.83]`
- `crew_quarters` `[72.17, 37.29, 5.62, 50.21]`
- `editing_room` `[65.23, 41.35, 4.15, 35.62]`
- `upper_stairs` `[38.38, 37.81, 10.06, 33.44]`
- `lower_stairs` `[51.22, 57.40, 10.25, 19.79]`

`lower_corridor` uses `/static/rooms/lower_corridor/fallback.webp`.

- `engineering_workshop` `[19.04, 28.54, 10.89, 71.25]`
- `engine_room` `[34.08, 35.10, 7.42, 52.81]`
- `equipment_storage` `[79.00, 30.00, 16.41, 70.00]`
- `lower_stairs` `[56.84, 35.94, 14.06, 41.46]`
