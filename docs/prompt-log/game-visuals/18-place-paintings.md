# Task: put the painted empty room and object drawings onto the target geometry

## Goal and why
The Mess Hall now has an empty-room painting and four object drawings, all made from the target geometry with neutral light. Two gaps remain before they can go into the game. The room painting follows its guide only roughly: its back wall is about 3% wider and its floor line about 30 px lower. The object drawings are upright and square to the room, but the image model ignored their place and size on the canvas. The geometry stays the single source of truth, so bend the pictures onto it: warp the room painting onto the guide, and scale and shift each drawing onto its box. Both steps must run without anyone typing pixel positions.

## Context
- Read `AGENTS.md`, `tools/place_sprite.py`, `tools/fit_room.py`, `frontend/static/stage.js`, `frontend/static/rooms/mess_hall/` (the `room-guide.png`, `objects/*-inplace.png`, `sprites/`) and `docs/prompt-log/game-visuals/evidence/17-build-report.md`. This task is approved inside its scope: no plan approval needed.
- Pictures to use: room `prompts/assets/rooms/mess_hall/v6.webp`; objects `prompts/assets/objects/mess_table/v2.webp`, `galley_counter/v2.webp`, `mess_noticeboard/v2.webp`, `mess_coffee_station/v3.webp`. All are 2048 × 960; objects have transparent backgrounds.
- `tools/room_observations/mess_hall.json` holds pixel positions typed in by hand for one older painting. Do not use that approach.
- Installed and usable: numpy, Pillow. No other dependency.

## Build
1. **Room warp:** a command that finds the painted room's wall corners and floor lines automatically, by searching near each line of the room guide for the strongest straight ink line, then warps each wall and the floor of the painting onto the guide's planes, and writes `room.webp`. If a line cannot be found with confidence, the command stops and says which.
2. **Sprite placement for in-place drawings:** scale and shift a drawing, by any amount, so the bottom and width of its opaque area meet the bottom and width of its box's outline (for a wall-mounted object such as the noticeboard, its whole outline). Never rotate or skew. Then run the existing acceptance test and report it.
3. **Mess Hall:** replace the stand-ins with the four drawings and put the warped room in place. Remove the stand-in marks.

## Constraints
Edit only `tools/`, `frontend/static/rooms/` and `tests/`. Stage code only if a placement needs it. No new dependency, no image generation, no change to engine, data or other screens.

## Pass/fail checks
1. After the warp, every wall corner and floor line of the painting lies within 3 px of the guide's line along its whole length; report the distance per line before and after.
2. Every object drawing passes the acceptance test (2°, 4 px) after placement; report angle, gap and the scale applied per object.
3. In the game at 1440 × 900 and at 6× drift: the room is complete, every object stands on the floor where its box is, nothing overlaps the wrong object; screenshots opened and described, including flaws.
4. No pixel position is typed in anywhere; both commands give the same result twice; full suite passes; console clean; no process left running.

## Return
The check table; before and after values; the screenshots; how a new room goes from pictures to game, as commands. Report under 400 words in `course/evidence/18-place-paintings/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.
