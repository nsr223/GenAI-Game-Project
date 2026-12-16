# 31C · RV Meridian top-down deck plan

One high-quality Images Edits request to `gpt-image-2.6-sunburst` took 57.2 seconds. Estimated cost was **$0.06934** for 3,044 image input, 520 text input and 1,413 image output tokens. The input PIL guide is at `/tmp/build-31c/guide.png`. [Prompt](../../../prompts/assets/map/v2.md) · [OpenAI Images pricing](https://developers.openai.com/api/docs/pricing#images)

| Asset | Dimensions | Size |
| --- | --- | ---: |
| [Generated master](../../../prompts/assets/map/v2.webp) | 2048 × 1152 | 991,536 bytes |
| [Runtime WebP](../../../frontend/static/art/map/ship_map.webp) | 1600 × 900 | 277,924 bytes |

The runtime image uses WebP quality 86. Its Deck 02 lower flight was moved 36 master pixels toward starboard on the same shaft axis to clear the through path to Upper Stairs. Routes follow the deck centerlines, door openings and stair approaches.

Visual inspection confirmed three bow-left bands, registered stair pairs, the Wet Lab–Dry Lab doorway, eight separately walled and furnished aft cabins, and six portraits within their station rooms. The runtime art contains no visible writing, and OCR returned no text. The [Chromium overlay](31c-topdown-map-overlay.png) shows all 23 room anchors, both secondary landings and all three deck captions. It adds the eight cabin labels for inspection. In the game the cabin exit buttons remain grouped below the map, and the current cabin is individually marked.

Chromium checked all 23 rooms at 1160 px and 390 px viewport widths. The room pins, current badge, deck captions and portraits had zero intersections in each state. It also checked the complete exit sets, locked and disabled button behavior, portrait image loads, and opening and closing with M and Escape. On narrow screens the modal starts scrolled to the current room and the plan can be panned horizontally. The final `tests/test_frontend_stage.py` run passed all 35 tests.

The map follows the eight cabins and engine-forward-of-workshop door order in the 31B room specification. World bible §3.6 specifies two shared sleeping rooms as a design change. The 31C equipment-placement summary describes the workshop as mid-forward and the engine as central, while 31B explicitly places the engine door forward of the workshop door when viewed from aft. The final 31B room bundle was still in progress during verification. Compare the completed 3D rooms with this overlay at integration.

## Node centers

Coordinates are percentages from the image’s top-left, rounded for display. Stair rows list the Deck 02 anchor first.

| Node | Deck | X % | Y % |
| --- | --- | ---: | ---: |
| `bridge` | 03 | 11.33 | 18.40 |
| `upper_stairs` | 02, 03 | 20.61 | 44.62 |
| Upper landing | 03 | 20.61 | 18.40 |
| `main_corridor` | 02 | 44.87 | 48.09 |
| `wet_lab` | 02 | 35.55 | 41.41 |
| `dry_lab` | 02 | 44.73 | 41.41 |
| `mess_hall` | 02 | 54.69 | 41.41 |
| `medical_bay` | 02 | 35.99 | 57.38 |
| `crew_quarters` | 02 | 75.88 | 48.09 |
| `editing_room` | 02 | 50.59 | 55.38 |
| `lower_stairs` | 01, 02 | 27.64 | 52.43 |
| Lower landing | 01 | 27.64 | 82.20 |
| `lower_corridor` | 01 | 44.34 | 82.20 |
| `engineering_workshop` | 01 | 51.27 | 75.43 |
| `engine_room` | 01 | 36.62 | 75.43 |
| `equipment_storage` | 01 | 53.71 | 89.24 |
| `aft_work_deck` | 01 | 78.32 | 89.50 |
| `cabin_player` | 02 | 64.01 | 41.58 |
| `cabin_elena` | 02 | 71.92 | 41.58 |
| `cabin_sarah` | 02 | 79.83 | 41.58 |
| `cabin_daniel` | 02 | 87.74 | 41.58 |
| `cabin_maya` | 02 | 64.01 | 54.25 |
| `cabin_thomas` | 02 | 71.92 | 54.25 |
| `cabin_olivia` | 02 | 79.83 | 54.25 |
| `cabin_lucas` | 02 | 87.74 | 54.25 |

Deck captions share X = 7.71%. Y is 5.90% for Deck 03, 31.86% for Deck 02 and 66.32% for Deck 01.
