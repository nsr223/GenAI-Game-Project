# Task: independent review of the room-visuals direction, process and code

## Goal and why
Over two days the team changed the room visuals several times: from flat pictures to an isometric sprite kit, then to the investigator's view from the doorway, then to painted rooms over grey-box guides with depth drift, and now to an empty-room painting plus one transparent drawing per object, all built on a target geometry. Each step was reasonable on its own; together they may have drifted into something more complex than a student game needs. You did not take part in any of it. Judge, sceptically and concretely, whether the idea makes sense, whether the way we proceed makes sense, and whether the code makes sense. An honest "simplify" or "stop" is as useful as "continue".

## Context
- Read first: `AGENTS.md`, `docs/summaries/canon.md`, `docs/summaries/presentation.md` (the course rubric), `docs/summaries/visuals-audio.md`.
- The path so far, with reasons and measured results: `docs/prompt-log/game-visuals.md` from "Isometric series" on, the prompts `docs/prompt-log/game-visuals/14-*.md` to `19-*.md`, the reports in `docs/prompt-log/game-visuals/evidence/14-*` to `17-*`, and the image log `prompts/assets/CHANGELOG.md` from "Eye-level paintings" on.
- Code: `frontend/static/stage.js`, `frontend/static/scene.js`, `frontend/static/scene.css`, `frontend/static/rooms/` (layouts, export page, painting worker), `tools/fit_room.py`, `tools/place_sprite.py`, `tools/room_observations/`, `tests/test_frontend_iso_stage.py`. PixiJS 8.23.0 is vendored in `frontend/static/vendor/pixi/`.
- Constraints the owner set: lightweight and simple; investigator's view, natural 40 mm lens, upright edges vertical; images through the OpenAI API (a few cents each); Codex usage is the scarce budget; every prompt is logged for the grade.
- Another worker is editing `frontend/static/rooms/` and the stage test right now (furniture against the walls). Those files may change while you read; judge their approach, not their exact state.

## What to judge
1. **The idea:** is a layered, depth-drifting painted room the right visual approach for this game and course, against simpler options (one painting per room with hand-placed hotspots, or the flat pictures it replaces)? What does each buy and cost?
2. **The process:** prompts, checks, worker use, the order of steps, the number of direction changes. Where did effort go that did not reach the player?
3. **The code:** correctness, dead or obsolete parts (left over from earlier directions), needless complexity, accessibility and fallback, test value. Name file and line for every finding.
4. **What to do next:** the three changes that would most improve the result per hour spent, and what to drop.

## Constraints
Read only. Do not edit, create or delete any file in the repository, and do not run anything that writes to it; you may run the test suite and open the game in a browser. The only file you write is your report.

## Return
A report under 900 words in `course/evidence/20-independent-review/report.md`: a verdict in one sentence for each of idea, process and code; findings ranked by importance, each with evidence (file and line, log entry or measured value); the three recommended changes and what to drop. Say where you are unsure.
