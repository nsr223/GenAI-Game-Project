# Task 39: paint and bake the shared sleeping rooms A and B (`codex`, `gpt-6.2-sol`, `medium`)

## Why
PR #20 and PR #30 replaced the private cabins with two shared four-person sleeping rooms (World §3.6, `data/locations.yaml`). On `dev`:
- `cabin_player` and `cabin_elena` were deleted.
- `sleeping_room_b`, the start room, has only the old `cabin_player` `fallback.webp`, so it renders flat. That painting has one bunk bed; canon says two.
- `sleeping_room_a` has no frontend folder.
- 3 browser tests fail on `dev` because they wait for a 3D canvas in Room B:
  - `test_frontend_hud.py::test_fresh_title_pauses_the_stage_and_resumed_case_opens_directly`
  - `test_frontend_hud.py::test_prominent_character_and_clear_back_exit`
  - `test_frontend_stage.py::test_all_unlocked_3d_rooms_mount_and_hit_test`

Branch: `feature/visuals-sleeping-rooms` (off `origin/dev` at `710ca6e`). Do not commit.

## Canon to follow (read World §3.6, search `### 3.6`)
| Room | Bunk bed | Upper berth | Lower berth | Other objects |
|---|---|---|---|---|
| `sleeping_room_b` | 1 | Sarah | Thomas | `player_desk` (shared desk, audit notes) |
| `sleeping_room_b` | 2 | Daniel | Player | |
| `sleeping_room_a` | 1 | Olivia | Maya | no desk |
| `sleeping_room_a` | 2 | Lucas | Elena | |

- Each room has four `personal_storage_<character>` hotspots: one closed, individually distinct locker or storage unit per occupant.
- Hotspot IDs must match the `objects` in `data/locations.yaml` exactly, plus the exit door `crew_quarters`.
- No spoilers:
  - Lockers are closed.
  - No visible notes, drafts, or names.
  - No legible text or digits.
  - Elena's berth is neatly made and empty, with nothing that marks it out.
  - Do not paint anything that hints at Maya.
- Both rooms are empty of people. Before adding `people` anchors, check whether the engine places any NPC in these rooms.

## Part 1: paint (OpenAI images API, `OPENAI_API_KEY` from `.env`)
- Follow the pipeline in `29c-cabin-elena-and-portrait.md`:
  - Build a 40 mm pinhole guide: `2048×960`, `focal_px` 1568, eye height 1.60 m, level camera.
  - Call `images/edits` with the guide plus `prompts/assets/style/swatch/v1.webp`.
  - Obey `prompts/assets/style/ship-kit.md`.
  - Match the hand of `mess_hall`, `medical_bay` and the old cabin painting (`prompts/assets/rooms/cabin_player/v1.webp`).
- Layout of each room:
  - Two bolted steel bunk beds with ladders, every berth readable as a separate clickable surface.
  - Four lockers.
  - The door back to Crew Quarters.
  - One brass storm porthole on the outer hull wall only.
  - Room B adds the shared desk under a warm lamp.
- The two rooms must be readable as siblings but distinct:
  - Room B: the player's room, warm desk lamp.
  - Room A: cooler, quieter, no desk.
  - Mirror the layouts, or vary the blanket colours, so a screenshot shows which room it is.
- Save prompts and images as `prompts/assets/rooms/sleeping_room_{a,b}/v1.{md,webp}`. At most one logged retry per room.

## Part 2: bake
- Write `frontend/static/rooms/sleeping_room_{a,b}/room-entry.json`, giving each light and the porthole inner glazing in `"px"`, plus SAM 3 phrases and a `hint_box` for every hotspot.
- Run `uv run python -m tools.build_room_3d sleeping_room_x <master> --rooms-config ... --output-dir ...` for each room. Each bundle must be under 1.3 MB.
- Merge the entries into `frontend/static/rooms/rooms.json` and `frontend/scenes.json`.
- Rebuild masks with `tools.build_window_masks --apply` and, where porthole/dust animations apply, `tools.build_animation_masks --apply`. Add Task 36-style `dust_motes` under the lamp in Room B only if it reads well.
- Remove `sleeping_room_b` from `FLAT_ROOMS` in `tests/test_frontend_stage.py`.
- Add Room B as the first step, and Room A where access allows, to `test_all_unlocked_3d_rooms_mount_and_hit_test`.
- No hardcoded room IDs in `stage.js` or `tools/build_room_3d.py`.

## Part 3: repaint Crew Quarters (decided by the user)
The current Crew Quarters painting shows **eight cabin doors** from the old private-cabin canon; only two are clickable. Repaint it as a short accommodation passage with **two doors**: Room B and Room A, plaques allowed but no legible lettering.
- Keep the camera, the hand and the lighting of `prompts/assets/rooms/crew_quarters/v2.webp`. Save the result as `v3.{md,webp}`.
- Rebake the room and remap `sleeping_room_b`, `sleeping_room_a` and the back exit to `main_corridor`. Keep `people` anchors on the floor.
- Room A is locked until a search grant for Elena's or Maya's belongings (PROPOSED rule in `locations.yaml`). Reach it in tests through a seeded save, as the HUD tests do.

## Constraints
- Edit only:
  - `frontend/static/rooms/sleeping_room_{a,b}/**`, `frontend/static/rooms/rooms.json`, `frontend/scenes.json`
  - `frontend/static/rooms/crew_quarters/**`, `prompts/assets/rooms/crew_quarters/v3.*`
  - `prompts/assets/rooms/sleeping_room_{a,b}/**`
  - `tests/test_frontend_stage.py`, `tests/test_frontend_hud.py` (only to follow the new rooms)
  - the logs below
- Do not edit `data/`, the engine, or `stage.js`, unless a renderer bug blocks the rooms; report it first.
- Budget: images up to 4 generations plus 2 for Crew Quarters; fal.ai under $0.30.

## Tests and evidence
- Run `uv run --with playwright python -m pytest -q` and report exact counts. The 3 failures above must pass.
- FPS in both rooms at 1440×900 must stay at about 60.
- Overlay PNGs of all SAM 3 polygons and the porthole circle per room, plus a full 1440×900 in-game frame of each room, saved as `docs/prompt-log/game-visuals/img/39-*.webp`. Look at each and state whether every berth and locker is separately clickable.
- Log in `prompts/assets/CHANGELOG.md`; report in `docs/prompt-log/game-visuals/evidence/39-report.md`.

## Deliverable
Uncommitted changes in this worktree, the report and images.
