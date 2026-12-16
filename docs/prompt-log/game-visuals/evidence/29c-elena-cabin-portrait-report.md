# Task 29C · Elena’s cabin and portrait

The [cabin master](../../../prompts/assets/rooms/cabin_elena/v1.webp) uses the first edit over the 40 mm pinhole guide (1,568 px focal length, 1.60 m eye height, +10° yaw, level view). The [room entry](../../../frontend/static/rooms/cabin_elena/room-entry.json) records the painted desk bulb at `[711, 548]` and back-wall glazing at `[942, 351]` with a 78 px cutout radius. The [overlay](29c-cabin-elena-overlay.png) shows the circle inside the brass bezel, the lifted bulb, and three inspected SAM 3 polygons. Adding the “desk drawers” phrase filled gaps on the drawer face.

The SHARP mesh bundle totals **1,075.4 kB** (albedo, 16-bit inverse depth and scene JSON). The separate fallback WebP is 591.0 kB. SHARP depth spans `z_min=1.4305` to `z_max=4.3546`. Suggested `scenes.json` boxes in percentage `[x, y, width, height]` and fallback image `/static/rooms/cabin_elena/fallback.webp`:

| Target | Box |
|---|---|
| `cabin_desk_elena` | `[14, 73, 32, 27]` |
| `cabin_storage_elena` | `[13, 33, 15, 40]` |
| `crew_quarters` | `[69, 23, 12, 77]` |

[Portrait v2](../../../prompts/assets/characters/elena_fischer/v2.webp) pulls back from v1’s oversized head. The [runtime portrait](../../../frontend/static/art/characters/elena_fischer.webp) is **480 × 525 RGBA**, 68.2 kB, with alpha 0–255 and 45.8% fully transparent pixels. The [comparison](29c-elena-portrait-check.png) shows clean hair edges and a bottom-aligned waist crop.

Usage was one OpenAI edit, two OpenAI generations and four fal SAM 3 phrases. Estimated **$0.22** using the prior $0.065 image-call estimate and $0.005 per SAM phrase. Local SHARP inference added no API cost.

Asset validation and byte-for-byte cached rebake passed. Eleven existing stage and builder tests passed. In-game verification follows shared manifest registration.
