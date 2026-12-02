# Medical Bay isometric stage

The Medical Bay now uses one metre-based layout for the PixiJS drawing and its five HTML controls. All 15 automated front-face clicks reached the intended action. The full suite passed, 167 tests in 26.03 s.

## Browser checks

Chrome 158 on macOS, with a local game server and fake dialogue provider. Both desktop sizes were tested unless specified.

| Check | Observed result |
|---|---|
| New investigation | Room B → Crew Quarters → Main corridor → Medical Bay. Crew Quarters and Mess Hall displayed their existing images. |
| Projection and content | At scale 1, (1, 0, 0) produced (64, 32) and (1, 0, 1) produced (64, −40). The test compares object and exit IDs directly with `data/locations.yaml`. |
| Keyboard | Tab and Enter reached the bay from a new game. Tab order matched the flat fallback, from Olivia through the five rows below. Enter opened Olivia’s dialogue and inspected the examination station. Focus tinted the prism and drew a 3 px yellow ring around its marker. |
| Portrait | Adding Olivia changed a 69 × 71 px region centred at (736.5, 368.5) on a 1440 × 810 backing canvas, at the projected anchor. Her separate Talk control remained available. |
| Fallback | Chrome with WebGL disabled and a forced exception at the Pixi render call both showed the Medical Bay image and five automatic grid buttons. The existing scene file supplies only an image for this room. Inspection worked. GPU context loss also restored the flat view. |
| Motion | Maximum roll is 0.28° either way. Reduced motion produced identical screenshots 700 ms apart and zero idle animation callbacks. With another tab active, the browser reported `hidden`, all scene animations paused, and zero callbacks ran in one second. |
| Mobile | At 390 × 844 the room fit inside the scene, with no horizontal overflow. |
| Runtime | Zero console errors in the browser checks. The local server and test browsers exited. |

The tests projected each larger front face’s centre independently of the HTML button, applied the current roll, clicked that pixel, and checked the request and response. Each cell represents one request.

| Front face | 1440 × 900 | 1280 × 720 | 390 × 844 |
|---|---|---|---|
| Examination station | Inspect ✓ | Inspect ✓ | Inspect ✓ |
| Records terminal | Inspect ✓ | Inspect ✓ | Inspect ✓ |
| Supply cabinet | Inspect ✓ | Inspect ✓ | Inspect ✓ |
| Report desk | Inspect ✓ | Inspect ✓ | Inspect ✓ |
| Corridor opening | Move ✓ | Move ✓ | Move ✓ |

Foreground frame intervals in milliseconds, sampled over three seconds per room in the same tab.

| Viewport | Medical Bay median / p95 | Mess Hall median / p95 |
|---|---|---|
| 1440 × 900 | 8.3 / 9.2 (360 intervals) | 8.3 / 9.2 (362) |
| 1280 × 720 | 8.3 / 9.1 (361) | 8.3 / 9.1 (361) |

## Layout and art handoff

The 4 × 3 × 2.3 m shell leaves a central aisle. Dimensions below are width × depth × height in metres. The doorway occupies a plane cut out of the rear wall.

| Element | Dimensions | Reason |
|---|---|---|
| Examination station | 1.95 × 0.75 × 0.79 | Adult-length treatment surface with room for Olivia alongside |
| Records terminal | 0.58 × 0.85 × 1.26 | Shallow standing workstation against the left wall |
| Supply cabinet | 0.52 × 0.92 × 1.72 | Vertical storage preserves floor space |
| Report desk | 1.25 × 0.65 × 0.76 | Seated writing height along the right wall |
| Corridor opening | 0.88 × 0 × 2.02 | Single-person passage with a lintel |

Open `/static/iso/guide.html?guide=room` or replace `room` with an object ID. Save the displayed PNG. Paint over the 2× guide, retaining its dimensions and transparent padding, then set the object's `sprite` path. A guide substituted as a sprite rendered at the exam station. All five PNGs have transparent corners and thin, distinct outlines. [Room guide](../img/14-guide-room.webp); object guides are produced by `/static/iso/guide.html?guide=<object_id>`.

## Screenshot review

- The bed, cabinet and doorway read separately. The opening blends into the storm-blue surround. [1440 × 900](../img/14-medical-bay.webp)
- An 85 px vertical scroll shows the whole floor and legend. The desk’s recessed panel is subtle. 1280 × 720
- The full room and controls fit. Olivia’s face and cabinet handles are tiny, and fine diagonal lines look stippled. 390 × 844

**Room readability 8/10** for distinct fixture silhouettes. **Hotspot fit 10/10** for shared projected outlines and 15 correct clicks. **Ink-and-wash base 7/10** for crisp contours and warm/cool planes. The fills need painted texture.

Changed `frontend/static/{stage.js,scene.js,scene.css,iso/medical_bay.json,iso/guide.html}` and `tests/test_frontend_iso_stage.py`. Physical touch devices, other browsers and screen-reader speech remain untested.
