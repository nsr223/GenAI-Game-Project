# Task 31B · Spatially consistent ship corridors

Four 2048 × 960 Sunburst edits used a level 40 mm pinhole guide (1,568 px focal length, 1.60 m eye height) and the ship-kit swatch. Apple SHARP ran locally in sequence. SAM 3 supplied the hotspot masks.

| Room and prompt | Inspection overlay | Hotspots | WebGL kB | With fallback and entry kB | WebP quality (albedo / fallback) |
|---|---|---:|---:|---:|---:|
| [`main_corridor` v3](../../../prompts/assets/rooms/main_corridor/v3.md) | [Overlay](31b-main-corridor-overlay.png) | 7/7 | 870.1 | 1206.4 | 86 / 82 |
| [`lower_stairs` v2](../../../prompts/assets/rooms/lower_stairs/v2.md) | [Overlay](31b-lower-stairs-overlay.png) | 2/2 | 940.7 | 1266.6 | 86 / 82 |
| [`lower_corridor` v2](../../../prompts/assets/rooms/lower_corridor/v2.md) | [Overlay](31b-lower-corridor-overlay.png) | 4/4 | 907.4 | 1277.8 | 86 / 82 |
| [`crew_quarters` v2](../../../prompts/assets/rooms/crew_quarters/v2.md) | [Overlay](31b-crew-quarters-overlay.png) | 8/8 | 882.1 | 1242.1 | 88 / 84 |

- **`main_corridor`.** Three port doors, two starboard doors, a cool upward-left flight and an amber down-right deck cutout behind a guardrail. The descent is recessed below the deck, with no front-facing risers.
- **`lower_stairs`.** The upper-left glazed door opens onto the landing above the flight. The stair runs down-right to the solid lower door. Both painted door faces are clear of the handrail.
- **`lower_corridor`.** The stair rises up-left into warm light. Workshop and wheel-dogged engine-room doors are on the left. The equipment-storage double door is on the right.
- **`crew_quarters`.** Four separately framed steel doors on each side face a dark studded deck. Warm caged sconces and a grab rail finish the aft passage.

The eight accommodation doors are the approved current-runtime exception. [World Bible §3.6](../../../docs/world_bible.md) calls for two shared sleeping rooms, while [the runtime location data](../../../data/locations.yaml) still exposes eight cabin IDs.

## Suggested fallback hitboxes

Use `/static/rooms/<room>/fallback.webp` as each image. Boxes are clipped to the centered 16:9 crop and expressed as percentage `[left, top, width, height]`. WebGL uses the scene polygons and places the two behind-camera exits in the bottom dock.

| Room | Target | Box |
|---|---|---|
| `main_corridor` | `mess_hall` | `[0.000, 33.333, 7.988, 66.667]` |
| `main_corridor` | `dry_lab` | `[10.391, 37.188, 8.320, 57.083]` |
| `main_corridor` | `wet_lab` | `[21.641, 41.042, 5.566, 41.250]` |
| `main_corridor` | `editing_room` | `[92.070, 33.021, 7.930, 66.979]` |
| `main_corridor` | `medical_bay` | `[80.996, 37.292, 8.555, 57.500]` |
| `main_corridor` | `upper_stairs` | `[29.492, 37.292, 19.453, 39.062]` |
| `main_corridor` | `lower_stairs` | `[52.578, 60.208, 20.801, 18.854]` |
| `main_corridor` | `crew_quarters` | `[42, 86, 16, 10]` (off-camera return control) |
| `lower_stairs` | `main_corridor` | `[12.148, 5.625, 14.004, 38.229]` |
| `lower_stairs` | `lower_corridor` | `[73.086, 53.958, 14.766, 39.688]` |
| `lower_corridor` | `engineering_workshop` | `[0.000, 28.750, 9.980, 71.250]` |
| `lower_corridor` | `engine_room` | `[11.738, 35.625, 10.605, 58.333]` |
| `lower_corridor` | `equipment_storage` | `[80.117, 32.708, 19.512, 66.979]` |
| `lower_corridor` | `lower_stairs` | `[26.211, 34.062, 24.785, 46.667]` |
| `crew_quarters` | `cabin_player` | `[0.000, 31.667, 7.051, 67.396]` |
| `crew_quarters` | `cabin_elena` | `[10.449, 36.354, 6.270, 57.396]` |
| `crew_quarters` | `cabin_sarah` | `[18.711, 39.271, 4.688, 45.521]` |
| `crew_quarters` | `cabin_daniel` | `[25.098, 41.667, 4.453, 36.458]` |
| `crew_quarters` | `cabin_maya` | `[92.715, 31.562, 7.285, 67.396]` |
| `crew_quarters` | `cabin_thomas` | `[83.340, 36.042, 6.445, 58.125]` |
| `crew_quarters` | `cabin_olivia` | `[76.191, 39.167, 5.098, 45.729]` |
| `crew_quarters` | `cabin_lucas` | `[70.391, 41.667, 4.453, 36.771]` |
| `crew_quarters` | `main_corridor` | `[42, 86, 16, 10]` (off-camera return control) |

Estimated API cost was **$0.344** from 4 Sunburst edits ($0.229) and 23 SAM 3 requests ($0.115, including mask trials). The OpenAI estimate uses the uncached rates and response token counts. [OpenAI pricing](https://developers.openai.com/api/docs/pricing) · [fal pricing](https://fal.ai/models/fal-ai/sam-3/image)

## Verification

Visually reviewed all four overlays and ran the three existing offline builder and stage checks. Chromium passed the walkthrough in WebGL and fallback, with all 21 markers hit-tested using the proposed entries and fallback layout.

Integration requires merging the four room entries into the shared room registry and applying the fallback layout above.
