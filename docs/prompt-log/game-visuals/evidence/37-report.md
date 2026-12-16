# Task 37 · Segmented room animations

Eleven SAM 3 segmentations cover 15 bounded effects in six rooms. Each room uses one packed PNG at the albedo's 2048 × 960 resolution. Effects sharing a display use the same segmentation. The fragment shader projects the overlay back into the original painting and samples the mask's inward 3 px feather. Quads cover the union of the previous footprint and the mask bounds with a margin. The effects retain their former placement and approximate scale within that coverage. The albedo remains the source painting.

Four initial phrases returned no detection. Alternate text phrases resolved Bridge weather, Wet Lab's right tank and monitor, and Engineering Workshop's terminal. All surfaces resolved within 15 requests, estimated at **$0.075**. The box fallback was available and unused. [Phrases and scores](../../../../prompts/assets/CHANGELOG.md#task-37--animated-surface-masks)

The generator runs with `uv run python -m tools.build_animation_masks`. Pass `--review-dir` to save painted overlays and `--apply` to write the room PNGs and manifest references.

Steam has a soft falloff around the plume. The soup lid and the upper coffee brewer lid occlude the base of their respective wisps. The brewer body sits directly above the carafe in the painting. Motes reach zero at normalized radius 0.9.

## Visual review

I inspected the before and after crops from 1440 × 900 Chrome ANGLE Metal captures. The screenshots represent individual points in each animation cycle.

| Crop | Straight overlay edge after |
|---|---|
| [Wet Lab tanks](../img/37-wet-lab-tanks.webp) | None visible. The moving tint follows the waterline and leaves the foreground tank rims clear. |
| [Bridge radar](../img/37-bridge-radar.webp) | None visible. The sweep remains inside the glass, clear of the control handles. |
| [Bridge weather](../img/37-bridge-weather.webp) | None visible. The illumination meets the inside of the painted bevel. |
| [Medical Bay terminal](../img/37-medical-bay-terminal.webp) | None visible. The moving trace stays inside the display. |
| [Editing Room laptop](../img/37-editing-room-laptop.webp) | None visible. The moving playhead now extends across the display and stops at the glass edge. |
| [Mess Hall brewer steam](../img/37-mess-hall-coffee-steam.webp) | None visible. The plume is faint against the warm wall above the lid. |
| [Mess Hall soup steam](../img/37-mess-hall-soup-steam.webp) | None visible. The plume fades above the pot and is faint against the painted pipe. |
| [Mess Hall dust](../img/37-mess-hall-dust.webp) | None visible. The flecks fade within the lamp pool. |

## Rendering performance at 1440 × 900

The probe measured 361 intervals per room over six seconds after warm-up in Chrome on ANGLE Metal (Apple M1 Pro).

| Room | Mean FPS | 95th-percentile frame interval | Longest frame interval |
|---|---:|---:|---:|
| Bridge | 60.00 | 16.8 ms | 16.8 ms |
| Wet Lab | 60.00 | 16.8 ms | 16.8 ms |

All five capture sessions recorded zero page errors, console warnings or errors, and external requests. The non-animation scene and room manifest data matched HEAD.

## Tests

- `uv run pytest -q` completed with **183 passed, 51 skipped, 0 failed**. The skips were optional Playwright cases.
- `uv run --with playwright pytest -q` completed on Chrome ANGLE Metal with **234 passed, 0 skipped, 0 failed**.
- The image-space regression test uses a mask edge inside the previous quad, verifies byte equality just outside it across two frames, and verifies visible motion inside it. The corrupt PNG and missing file cases confirm that the original quad still animates without a page console error. The reduced-motion cases compare complete frames byte-for-byte.
