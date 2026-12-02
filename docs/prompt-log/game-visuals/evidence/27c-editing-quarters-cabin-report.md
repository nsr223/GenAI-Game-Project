# Task 27C Report: Editing Room, Crew Quarters & Player Cabin (v1)

## API Calls & Cost
- **OpenAI Image Edits (`gpt-image-2.6-sunburst`, `2048×960`, `quality="high"`):** **3 calls** (all accepted on `v1`, `0` retries; est. **~$0.20** total):
  - `editing_room/v1.webp`: `42.6 s` (`3,567` in / `1,048` out tokens)
  - `crew_quarters/v1.webp`: `35.5 s` (`3,460` in / `1,048` out tokens)
  - `cabin_player/v1.webp`: `40.1 s` (`3,515` in / `1,048` out tokens)
- **fal.ai SAM 3 (`fal-ai/sam-3/image`):** `14` unique phrase queries across the 3 rooms (est. **~$0.07**).
- **Apple SHARP (local MPS, `$0.00`):** `editing_room` (`57.0 s` total, `16.0 s` inference), `crew_quarters` (`27.5 s` cached SAM3/SHARP), `cabin_player` (`644.2 s` total, `493.0 s` inference).

## Bundle Verification (`< 1.5 MB` target)
| Room | Bundle (`albedo + depth + scene`) | `fallback.webp` | `z_min / z_max` | Hotspots (`pts`, `depth_z`) |
|---|---|---|---|---|
| `editing_room` | `1,128.8 KB` (`631.6 + 492.1 + 5.1`) | `545.9 KB` | `2.5651 / 4.1077` | 4 (`10–24` pts, `-3.98` to `-3.07`) |
| `crew_quarters` | `1,035.8 KB` (`614.8 + 415.1 + 5.9`) | `517.7 KB` | `2.2650 / 5.6856` | 8 (`7–11` pts, `-4.80` to `-2.55`) |
| `cabin_player` | `1,102.4 KB` (`613.1 + 486.4 + 2.9`) | `541.1 KB` | `2.3775 / 3.8789` | 2 (`15–21` pts, `-3.22` to `-2.87`) |

- **Overlays:** `27c-editing-overlay.png`, `27c-quarters-overlay.png`, `27c-cabin-overlay.png` verified via `read_file`.
- `editing_room` pin `lucas_weber` (`[0.38, -0.35, -2.55]` -> `(1258, 695)`) is `>= 187.7 px` clear of all hotspots.
- `cabin_player` back-wall porthole centered at `[1033, 194]`, `radius_px: 113`.

## Suggested `frontend/scenes.json` Fallback Boxes (`[x%, y%, w%, h%]`)
- **`editing_room`**: `image: "/static/rooms/editing_room/fallback.webp"`, `editing_workstation: [14, 32, 38, 46]`, `editing_shot_list: [24, 11, 24, 18]`, `camera_storage: [54, 27, 16, 21]`, `media_drive_case: [72, 39, 23, 53]`
- **`crew_quarters`**: `image: "/static/rooms/crew_quarters/fallback.webp"`, `cabin_player: [1, 11, 10, 85]`, `cabin_elena: [13, 17, 8, 70]`, `cabin_sarah: [24, 22, 7, 58]`, `cabin_daniel: [32, 26, 5, 47]`, `cabin_maya: [89, 12, 9, 85]`, `cabin_thomas: [79, 16, 8, 71]`, `cabin_olivia: [70, 21, 7, 58]`, `cabin_lucas: [62, 26, 6, 47]`
- **`cabin_player`**: `image: "/static/rooms/cabin_player/fallback.webp"`, `player_desk: [36, 49, 29, 34]`, `crew_quarters: [86, 6, 11, 92]`
