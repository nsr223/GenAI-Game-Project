# Mess Hall room layers

Mess Hall loads three cut-outs from v7-2. The painted noticeboard moves with the back wall.

| Check | Result at 1440 × 900 |
|---|---|
| Masks | 4/4 objects found. The cabinet masks include the accessories and recovered rails. |
| Outside grown mask | Maximum per-channel RGB difference **0/255**. |
| Normal half-travel | Table **3.117 CSS px** vs **3.117** designed. Back wall **1.688 CSS px** from camera geometry vs **1.610** in the manual design. |
| 6× half-travel | Table **18.703 CSS px**, wall **10.128 CSS px**. Full opaque coverage and 99.1–99.7% outline agreement after translation. Pots, rails and coffee machine move with their cabinets. |
| Hit testing | **24/24** painted-area clicks sent the correct inspection at left, centre and right across both amplitudes. **0/6** bare-wall clicks sent an action. |
| Replay | **0** API requests with external connections blocked. All **10** output files had identical SHA-256 hashes. |
| Offline suite | **197 passed**. Browser console clean. Test browser and server exited. |

| Object | SAM phrase, zero-based instance, score, pixels | Final mask pixels |
|---|---|---:|
| Table | table #0 .953 147664 | 147,664 |
| Galley | cabinet #1 .853 138193, cooking pot #0 .871 8295 and #1 .848 13288, strap #0 .774 2670 and #1 .733 1726 | 174,050 |
| Noticeboard | notice board #0 .865 50141 | 50,141 |
| Coffee station | cabinet #0 .887 104060, strap #2 .730 1255 and #3 .721 2699, coffee machine #0 .869 23771 | 142,942 |

I opened all six screenshots. The amber light and floor shadow remain visible at 1×. At 6×, the rail outlines stay connected and small light gaps show in the painted shadow beside the table feet.

1× [left](mess-hall-1x-left.png), [centre](mess-hall-1x-centre.png), [right](mess-hall-1x-right.png). 6× [left](mess-hall-6x-left.png), [centre](mess-hall-6x-centre.png), [right](mess-hall-6x-right.png).

Six SAM calls cost $0.030. Two image edits cost an estimated $0.0769 from reported usage, including the first pass before the rail band followed the cabinet top across the painting. Total estimated **$0.1069**. [fal pricing](https://fal.ai/models/fal-ai/sam-3/image) · [OpenAI pricing](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst)

Set each object's `segmentation` in `layouts.json`, then run:

```sh
uv run python -m tools.layer_room <room_id> <master.webp> --prompt <inpaint_prompt.md>
```

The master uses 2048 × 960 pixels. Omit `--prompt` to use the room-agnostic prompt. The game loads the generated manifest on room entry.
