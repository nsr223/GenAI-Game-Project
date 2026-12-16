# Task 29B · RV Meridian ship map

One high-quality Images Edits call to `gpt-image-2.6-sunburst`, 47.6 s, no retry. Estimated **$0.06872** from 3,044 image input, 396 text input and 1,413 image output tokens. [OpenAI pricing](https://developers.openai.com/api/docs/pricing#images)

Master 2048 × 1152, 1,031.1 KB. Runtime 1600 × 900, 377.8 KB, WebP quality 88. Visual inspection found three distinct decks, one lab doorway and no writing.

[Verified coordinates](29b-map-overlay.png) label all bays. The eight `cabin_*` locations share (68%, 57%) within Crew Quarters. Direct cabin exits appear below the cutaway. The current engine cabin model differs from World §2.3's two shared sleeping rooms.

Chromium verified all 23 nodes and exit sets, locked action dispatch, cabin grouping, six portraits, keyboard and reduced motion. Movement/API tests passed (16).

## Integration

`index.html` stylesheet and masthead button:

```html
<link rel="stylesheet" href="/static/map.css">
<button id="ship-map-open" type="button" aria-haspopup="dialog" aria-controls="ship-map-dialog" aria-keyshortcuts="M">Ship Map [M]</button>
```

`scene.js` import and additions to `showRoom`. Use the map branch in the existing `itemsChanged` block and keep the flat buttons in its `else`. Guard the existing stage entry.

```js
import {TRAVERSAL_ROOMS, renderTraversalMap} from "./map.js";
const traversal = TRAVERSAL_ROOMS.has(room.id);
if (traversal) renderTraversalMap(hotspots, view);
if (traversal && changed && hadFocus) byId("room").focus({preventScroll: true});
if (changed && !traversal) { /* existing stage entry */ }
```

`player.js` import, setup, render and invalid-save cleanup. The traversal buttons use existing scene delegation. Locked attempts go through the engine for feedback.

```js
import {createShipMapDialog} from "./map.js";
const shipMap = createShipMapDialog({onMove: id => { if (!closed && mode === "ready") perform("move", id); }});
document.getElementById("ship-map-open").addEventListener("click", shipMap.open);
shipMap.update(result.view, {canMove: writable && !closed});
shipMap.update(null);
```
