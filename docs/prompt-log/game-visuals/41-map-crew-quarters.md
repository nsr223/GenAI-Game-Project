# Task 41 — Update the ship map's Crew Quarters to two shared sleeping rooms

Read `AGENTS.md` first. This is Erik's lane (Game & Visuals). Work in this worktree on its branch (off `origin/dev`). Do not commit or push. If this worktree has no `.env`, copy it from `/Users/erik/orca/workspaces/GenAI-Game-Project/pixijs-utility/.env` (git-ignored; holds `OPENAI_API_KEY`). Never print key values.

## Problem
`frontend/static/art/map/ship_map.webp` (made in Task 31C, prompt `prompts/assets/map/v2.md`) still shows the old aft wing of Deck 02: a passage with **8 single cabins** (4 top, 4 bottom). Canon changed (World Bible §3.6, around line 263): Crew Quarters is a short accommodation passage serving **two shared four-person sleeping rooms**, Room A (`sleeping_room_a`) and Room B (`sleeping_room_b`). Each room has **two bunk beds** (8 berths in total), one personal storage locker per occupant, and Room B also has a shared desk. There are no private cabins.

`frontend/static/map.js` still has 8 `cabin_*` nodes and no node for `sleeping_room_a` or `sleeping_room_b`, so the map cannot show where the player is in those rooms.

## Change
1. **Map image:** edit only the Crew Quarters wing of the master (the cream/amber area at the right of the Deck 02 band) with the OpenAI image edit API and a mask. Everything outside the mask must stay pixel-identical. Same ink-and-wash style, zero text.
   - Draw a short passage from the Main Corridor bulkhead with **two doors**: one into Room A and one into Room B. Put them on the same sides as the two doors in the Crew Quarters painting (check `frontend/static/rooms/crew_quarters/` and its exits in `scene.json`).
   - Room A on one side and Room B on the other. Each room: two bunk-bed symbols (stacked berths, drawn like the old cabin beds), four small lockers, and Room B one desk.
   - Keep the hull outline, the aft bulkhead and the scale the same.
   - Save the prompt as `prompts/assets/map/v3.md` (with the mask and a one-line reason) plus `v3.webp`, and add an entry to `prompts/assets/CHANGELOG.md`.
   - Check the new image at 1× and 3× zoom. Redo it if the seam shows or anything outside the wing changed.
2. **`map.js`:** remove the 8 `cabin_*` nodes and add `sleeping_room_a` ("Room A") and `sleeping_room_b` ("Room B") at the centres of the new rooms. Update `crew_quarters` to sit in the new passage, and fix any route-line special cases that mention cabins. Keep everything else the same.
3. **Test:** add a test that every location in `data/locations.yaml` has a `SHIP_MAP_NODES` entry, and that no node exists without a location. Fix any other test that refers to `cabin_*` map nodes.

## Check
- Open the map (press `M`) at 1440×900 and 1280×720 with the player in Room A, Room B and Crew Quarters. Screenshot each (`.webp`) into `docs/prompt-log/game-visuals/img/41-*`. Look at each one and confirm the "You are here" badge sits in the right room and the route lines look right.
- Run `uv run --with playwright python -m pytest -q` and report exact counts.
- Add prompt-log entry 41 in `docs/prompt-log/game-visuals.md` and a spec file `docs/prompt-log/game-visuals/41-map-crew-quarters.md` holding this prompt.

## Limits
- Do not repaint any room. Do not change `data/` or the engine.
- Do not touch port 7860; if you run a server, use `GRADIO_SERVER_PORT=7863` and stop it when done.
- One image edit, at most three if a retry is needed. Report the cost.

## Deliverable
Uncommitted changes, test counts, cost, and the screenshot paths with a one-line verdict each.
