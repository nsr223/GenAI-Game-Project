# Task: furniture against the walls

## Goal and why
The target layouts place cabinets and counters as islands in the middle of the floor. On a ship at sea, fixed furniture stands against the bulkheads and is bolted there; only a central table may stand free. The paintings follow the layouts, so a wrong layout makes every picture look wrong. Rearrange both rooms so that they read as real ship interiors, then export every guide again from the corrected layouts.

## Context
- Read `AGENTS.md`, World Bible 3.4 (Mess Hall) and 3.5 (Medical Bay) by searching the headings, `frontend/static/rooms/layouts.json`, `frontend/static/rooms/export.html`, `frontend/static/stage.js` and `tests/test_frontend_iso_stage.py`. This task is approved inside its scope: no plan approval needed.
- The camera rules stay: level camera with a lens shift, 40 mm across the screen width, eye height 1.65 m, standing on the corridor door's threshold or up to 0.5 m back in it. Aim may change.

## Change
1. **Mess Hall:** the galley counter stands with its back flush against one side wall, the coffee station with its back flush against the other side wall or the back wall, the noticeboard hangs on the back wall where nothing stands in front of it. The dining table stays free in the middle as the bolted centrepiece, with room to walk around it.
2. **Medical Bay:** the supply cabinet, records terminal and report desk stand with their backs flush against walls; the examination station stands with one long side against a wall and the other long side free.
3. **Walls stay plausible:** no object blocks the corridor door, and objects do not overlap each other. Room sizes may change by up to 10% of their area.
4. **Re-aim and re-export:** aim each room's camera so every object is in view, then export all guides again for both rooms: furnished guide, empty-room guide and depth, masks, in-place and cropped object guides, and the placement data the sprite tool uses.

## Constraints
Edit only `frontend/static/rooms/` and `tests/`. No change to the stage code unless an export needs it, no image generation, no change to engine, data or other screens.

## Pass/fail checks
1. Every object except the Mess Hall table touches its wall: the gap between its back and the wall is at most 1 cm; report per object which wall and the gap.
2. No object blocks the door, no two objects overlap; the table has at least 0.7 m free on every side.
3. Every object is at least 60% visible in the screen view with the drift centred; every vertical edge is vertical within 1 px in the guides.
4. All exports are new and consistent: the furnished guide equals the empty-room guide plus the in-place object guides; full suite passes; no process left running.

## Return
The check table; both rooms' new furnished guides, opened and described; the layout changes and why. Report under 300 words in `course/evidence/19-furniture-against-walls/report.md`; copy evidence there as you go. Stop after two failed fixes of one check and report it.

## Answer to the worker's question during the run
Install guide-based stand-ins from the new in-place guides for all four Mess Hall sprites, marked with --stand-in, and rerun the suite. The current painted sprites were placed by the coordinator from drawings made for the old layout; they are obsolete and do not need to be kept. Report the stand-in replacement in the report.
