# Layered room

| Check | Result |
|---|---|
| Mess Hall at 1440 × 900 | Coffee station, props and soft contact shadow move together. |
| 6× drift | Full outlines retained. Empty-room layer covered the viewport. |
| Picking | 24/24 object clicks. Bare wall and transparent corners caused zero actions. |
| Fallback | Removing `room.webp` restored the fitted painting and 12/12 clicks. Medical Bay’s legacy asset hashes matched. |
| Sprite output | Coffee files repeated byte-for-byte. All 3,524 partial-alpha pixels were on the outline. |
| Level camera | Mess Hall −342.55 px shift and 0 px vertical-edge drift. Medical Bay −428.64 px and 1 px. |
| Regression suite | 185 passed. Browser consoles were clean and test processes exited. |

| 6× drift, sprite | Opaque size in canvas px | Left → right origin |
|---|---:|---|
| Table | 438×292 | (264,242) → (240,241) |
| Galley | 280×294 | (28,177) → (4,176) |
| Noticeboard | 194×73 | (377,4) → (363,3) |
| Coffee | 225×373 | (731,128) → (707,127) |

All four translated opaque masks matched pixel for pixel.

| Object | Isolated → visible bounds in export px | Visible area | Base angle / maximum gap |
|---|---:|---:|---|
| Mess table | 785×525 → 785×523 | 99.9% | 0.00° / 0.16 px · Pass |
| Galley counter | 502×527 → 502×527 | 92.2% | 0.00° / 0.18 px · Pass |
| Noticeboard | 348×131 → 348×131 | 99.8% | 0.00° / 0.21 px · Pass |
| Coffee station | 404×604 → 404×604 | 99.9% | **3.76° / 19.66 px · Fail** |
| Exam station | 683×660 → 642×600 | 91.6% | |
| Records terminal | 366×554 → 365×554 | 99.6% | |
| Supply cabinet | 401×747 → 401×730 | 76.6% | |
| Report desk | 461×729 → 461×497 | 69.0% | |

Area ratios use estimated isolated coverage. The 960 px in-place frame crops the table, exam station and desk by 2, 60 and 232 px. Portrait guides retain their full outlines. The tool compares the fitted lower contour to the projected edge at 2° and 4 px. Coffee v2 needs a redrawn base.

I opened the captures. The coffee base slants above its shadow, the gray table nearly meets the bottom frame and the noticeboard clears the top at both extremes. The wall stays filled between moving fixtures. [Normal view](../img/17-layered-mess-hall.webp)

Download guides from `/static/rooms/export.html?export=mess_hall&layers`. Placement JSON marks stand-ins.

```sh
uv run python -m tools.place_sprite mess_hall mess_coffee_station ./drawing.png
uv run uvicorn frontend.server:app
```

Changed `stage.js`, `scene.css`, `rooms/` exports, worker and cameras, both rooms’ guides, Mess Hall’s shell and sprites, `tools/{place_sprite,fit_room}.py` and stage tests.
