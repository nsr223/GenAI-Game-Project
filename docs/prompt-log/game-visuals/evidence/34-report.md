# Task 34 · In-room characters and exits

The six suspect rooms now show the existing ink-and-wash portraits as interactive waist-up cutouts. At 1440 × 900 each portrait is 252 px tall. The feathered waist sits beside furniture, with a brass highlight and a Talk nameplate on hover, keyboard focus, or Space. The room portrait disappears when dialogue opens. All six 3D anchors match between `rooms.json` and the runtime scenes.

The Main corridor now has a brass **↶ BACK · Crew Quarters** chip. Door chevrons are inset from viewport edges as the camera drifts. Three solid stairwell polygons cover the stairs in Main corridor and Lower corridor. The main descending stairwell accepts a click through the center of the illuminated opening.

## Verification

- `uv run pytest -q` — 178 passed, 37 optional browser tests skipped.
- `uv run --with playwright pytest -q` — 215 passed on macOS, including the Bridge animation and new interaction tests. The new browser tests and the screenshot captures recorded zero console errors and zero external requests.
- At 1440 × 900, the six portrait hitboxes cleared their room markers at drift positions −1, 0, and +1 with `test-drift=6`. The Bridge portrait also cleared the eight weather and instrument sample rectangles at rest. The selected cabin, Crew Quarters, and Main corridor exit chevrons stayed inside the viewport through the same sweep.
- Visually inspected all eight 1440 × 900 PNGs from Chrome using the Apple M1 Pro ANGLE Metal renderer. The cabin capture hovers the inset door chevron to show its destination.

## Screenshots

- [Mess Hall](34-mess-hall.png), [Bridge](34-bridge.png), [Medical Bay](34-medical-bay.png)
- [Dry Laboratory](34-dry-lab.png), [Editing Room](34-editing-room.png), [Engineering Workshop](34-workshop.png)
- [Main corridor](34-main-corridor.png), [Your cabin](34-cabin-player.png)

The stairwell polygons were adjusted in the baked scene JSON. A future rebake of either corridor should preserve these polygons.
