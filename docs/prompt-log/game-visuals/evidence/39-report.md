# Task 39 · Shared sleeping rooms

| Room | Bundle including fallback | FPS at 1440 × 900 | Separately clickable | Evidence |
|---|---:|---:|---|---|
| Room A | 1,267,197 bytes | 60.0 | Yes. Four berths, four lockers and the Crew Quarters door. | [Overlay](../img/39-sleeping-room-a-overlay.webp) · [In-game frame](../img/39-sleeping-room-a-frame.webp) |
| Room B | 1,261,888 bytes | 60.0 | Yes. Four berths, four lockers, the shared desk and the Crew Quarters door. | [Overlay](../img/39-sleeping-room-b-overlay.webp) · [In-game frame](../img/39-sleeping-room-b-frame.webp) |
| Crew Quarters v4 | 1,084,853 bytes | 60.0 | Yes. Both sleeping-room doors and the open passage to Main Corridor. | [Overlay](../img/39-crew-quarters-overlay.webp) · [In-game frame](../img/39-crew-quarters-frame.webp) |

Inspected all six images and verified that each marker center hit its own control in Chromium on Apple Silicon. Berth polygons cover the visible bedding on the near side of the ladder. Frame rates are three-second animation-frame samples with motion enabled, at device pixel ratio 1. Room A was reached from Room B via Crew Quarters with a seeded search grant for Elena's belongings. The engine's fixed NPC locations leave all three scenes empty.

The sleeping-room guides use a level 40 mm pinhole camera at 1.60 m with a 1,568 px focal length. Local SHARP produced all three depth maps. The 2D fallbacks use 1280 × 600 WebP files with hotspot coordinates mapped to the centered 16:9 crop.

Both mask builders ran with `--apply`. The Room B glass mask uses the alternative `sea inside porthole` segmentation to preserve the brass bezel. Both porthole masks were trimmed to the measured glazing circle. Room B uses its existing lamp glow without added dust motes.

The initial Task 39 work cost an estimated **$0.2719**. Three first-pass OpenAI image edits cost $0.171918 at uncached token rates. Twenty paid SAM 3 requests cost $0.100, including phrase trials. Cached mask rebuilds and local SHARP inference added no API cost. [OpenAI pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst) · [fal pricing](https://fal.ai/models/fal-ai/sam-3/image)

## Test results

`uv run --with playwright python -m pytest -q` finished with **420 passed, 0 failed, 0 skipped** in 196.29 seconds. All three Task 39 regressions passed.

- `test_frontend_hud.py::test_fresh_title_pauses_the_stage_and_resumed_case_opens_directly`
- `test_frontend_hud.py::test_prominent_character_and_clear_back_exit`
- `test_frontend_stage.py::test_all_unlocked_3d_rooms_mount_and_hit_test`

Room A's search-grant access rule remains proposed in the game data. The worktree is ready for review with all Task 39 changes uncommitted.

## Crew Quarters v4 follow-up

The v3 doors were cropped at 1440 × 900. In the inspected v4 frame, both doors read clearly and their full frames, hinges and lever handles are visible. The master’s door hotspot spans are x 423–592 on the left and x 1457–1626 on the right, within the requested x 320–1730 range. At 1440 × 900 their marker centers sit at x 279 and 1154. All three marker centers hit their own controls. [v4 prompt](../../../../prompts/assets/rooms/crew_quarters/v4.md)

The local SHARP rebake uses a fitted ceiling plane across the ceiling pixels that otherwise extended beyond the camera’s far plane. The Main Corridor hotspot uses the sampled threshold depth of 6.98 m and retains its new SAM 3 polygon. The fallback painting and its three hotspot boxes use the v4 layout. Crew Quarters has no glass or bounded animation surfaces to mask.

The follow-up cost an estimated **$0.0790** from one OpenAI edit ($0.068974) and two fal SAM 3 requests ($0.010). [OpenAI pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst) · [fal pricing](https://fal.ai/models/fal-ai/sam-3/image)

The full v4 rerun of `uv run --with playwright python -m pytest -q` finished with **420 passed, 0 failed, 0 skipped** in 197.87 seconds. The Crew Quarters asset test now checks the door hotspot bounds against the safe area.
