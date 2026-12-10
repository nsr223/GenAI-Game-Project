# Task 38 · Segmented window glass

Eight room masks cover four Bridge panes and seven portholes. Regenerate them with `uv run python -m tools.build_window_masks --apply`. Add `--review-dir /tmp/window-review` for overlays on the original paintings. Each room uses one albedo-sized grayscale PNG with a one-pixel inward feather. Eleven SAM 3 text requests cost an estimated **$0.055**. All resolved on the first phrase. [Prompts and scores](../../../../prompts/assets/CHANGELOG.md#task-38--window-glass-masks), [SAM 3 pricing](https://fal.ai/models/fal-ai/sam-3/image)

The room shader uses the same glass mask to retain the painting and blend in the projected storm. The storm can extend past the old geometry without exposing its edge through the cutout. The fallback uses the original window and porthole geometry if a mask is missing, invalid, or the player enables reduced motion. Lightning still drives both the storm and the room’s light beams.

## Visual review

I inspected each before and after crop at 2× enlargement. Each after crop shows the sea reaching the painted inner edge. The thin transition follows the mask’s feather. The Bridge mullion has a few dark painted nicks at its lower inside edge that remain visible against the moving water.

| Crop | Edge review |
|---|---|
| Bridge corner | The sea follows the rounded corner. No visible gap, patch of painted glass, or spill over the frame. [Before](../img/38-bridge-corner-before.webp) · [After](../img/38-bridge-corner-after.webp) |
| Bridge mullion | The sea follows the slanted jamb on both sides. The broad wedges of old glass are gone. No visible gap or spill over the mullion. [Before](../img/38-bridge-mullion-before.webp) · [After](../img/38-bridge-mullion-after.webp) |
| Mess Hall rim | The sea follows the inner rim around the four latches. No visible gap, patch of painted glass, or spill over the hardware. [Before](../img/38-mess-hall-rim-before.webp) · [After](../img/38-mess-hall-rim-after.webp) |
| Medical Bay rim | The sea reaches both sides of the bevel. No visible gap, patch of painted glass, or spill onto the metal. [Before](../img/38-medical-bay-rim-before.webp) · [After](../img/38-medical-bay-rim-after.webp) |
| Player cabin rim | The original paint around the latch stays visible and the sea follows the rounded inner rim. No visible gap, patch of painted glass, or spill over the frame. [Before](../img/38-cabin-player-rim-before.webp) · [After](../img/38-cabin-player-rim-after.webp) |

[Bridge at 1440 × 900](../img/38-bridge-after-1440.webp) · [Mess Hall at 1440 × 900](../img/38-mess-hall-after-1440.webp)

## Rendering performance

Chrome on an Apple M1 Pro with ANGLE Metal. Each capture sampled 361 rendered intervals over six seconds at 1440 × 900. All four room captures reported zero browser errors, console warnings, and external requests.

| Room | Mean FPS | 95th percentile frame interval | Longest frame interval |
|---|---:|---:|---:|
| Bridge | 60.00 | 16.8 ms | 16.8 ms |
| Mess Hall | 60.00 | 16.8 ms | 16.8 ms |

## Tests

- `uv run pytest -q` completed with **184 passed, 55 skipped, 0 failed**. The skips were optional Playwright cases.
- `uv run --with playwright pytest -q` completed with **239 passed, 0 skipped, 0 failed**. The first run exposed a journal test regression because the page recorded the mask worker's blob URL as an external request. The final run used a same-origin module worker.
- A focused Playwright run covering the journal, existing storm and animation checks, and new mask checks passed all **12** cases. The new cases check the complete mask schema, a fixed frame pixel next to the glass edge, sea motion inside the mask, and silent fallback for an omitted reference, a missing file, or corrupt image data. The existing storm and lightning thresholds and sampling coordinates were kept.
- Full 1440 × 900 Bridge and Mess Hall reduced-motion frames matched the pre-change renderer byte for byte. The Bridge frame also matched after dispatching a lightning event in reduced motion.
- Regeneration produced byte-identical mask PNGs and manifests with zero uncached requests. All scene hotspots and people anchors matched HEAD, along with the references to albedo, depth, and fallback images.
