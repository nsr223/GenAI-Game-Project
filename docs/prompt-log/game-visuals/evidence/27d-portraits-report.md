# Task 27D: Four v2 Suspect Dialogue Portraits

## Generation & Cost
- **API:** 4 calls to `POST /v1/images/edits` (`gpt-image-2.6-sunburst`, `1024x1024`, `quality="high"`, `background="transparent"`, `output_format="png"`).
- **Inputs:** Each call used only its individual 512×512 crop from `prompts/assets/concepts/people/v2.webp` and the exact verbatim `prompts/assets/characters/<id>/v2.md` prompt.
- **Token usage:** 12,628 total tokens across 4 calls (5,604 input: 4,096 image + 1,508 text; 7,024 output image). Estimated cost: ~$0.76 (~$0.19/image at high quality).
- **Retries:** 0 (`v3` not needed; all 4 passed on first generation).

## Runtime Asset Metrics (`480 × 525` RGBA WebP)
| Character | Size (KB) | Alpha BBox | Width % |
| --- | --- | --- | --- |
| `thomas_blake` (ref) | 33.5 | `(7, 0, 426, 525)` | 87.3% |
| `sarah_morgan` (ref) | 38.9 | `(22, 0, 455, 525)` | 90.2% |
| `maya_chen` | 63.4 | `(26, 28, 456, 524)` | 89.6% |
| `daniel_reyes` | 66.8 | `(29, 54, 452, 524)` | 88.1% |
| `olivia_hart` | 57.2 | `(22, 56, 471, 520)` | 93.5% |
| `lucas_weber` | 59.2 | `(26, 78, 459, 519)` | 90.2% |

## Visual QA (`27d-portraits-sheet.png`)
- **Alpha & edges:** True RGBA transparency on all 4; clean ink edges with zero white fringe or halo on `#151c22` dark dialogue-panel background and light checkerboard.
- **Character checks:**
  - `maya_chen`: ~33 yrs, faint under-eye tiredness, gaze toward screen-right listener, one hand raised low explaining, no lanyard/lab coat.
  - `daniel_reyes`: Empty hands (zero pipe coupling/tools/metal), thumb rubbing grease on knuckles, screen-right/above daylight.
  - `olivia_hart`: ~45 yrs, crossed forearms, warm side light, no stethoscope or medical/red cross symbols.
  - `lucas_weber`: ~27 yrs, L-hand framing gesture inside canvas with fingertips clear of edge, no camera prop.
