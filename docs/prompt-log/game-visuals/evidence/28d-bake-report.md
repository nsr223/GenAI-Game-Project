# 28D room bake and calibration

The five masters supply 28 SAM 3 hotspots, nine lifted lights, two portholes, four Bridge panes, 14 animations, and four NPC pins. The fallback layout maps every object and exit to the 16:9 crop. Nearest hotspot-box clearance was 102 px for Sarah, 106 px for Daniel, 140 px for Maya, and 151 px for Lucas.

| Master | WebGL bundle | Fallback image | SHARP | First-pass SAM 3 |
|---|---:|---:|---:|---:|
| Bridge v4 | 1.172 MB | 0.627 MB | 35.9 s | 6.5 s |
| Workshop v2 | 1.141 MB | 0.636 MB | 32.7 s | 5.2 s |
| Wet Lab v2 | 1.239 MB | 0.638 MB | 31.6 s | 12.2 s |
| Dry Lab v3 | 1.190 MB | 0.627 MB | 39.6 s | 8.1 s |
| Editing Room v2 | 1.150 MB | 0.580 MB | 30.5 s | 5.3 s |

WebGL bundles include albedo, depth, and scene JSON. SHARP timings include startup and local cache writes on Apple M1 Pro. SAM 3 timings approximate the first pass through the last mask cache write. Bridge and lab refinements reused SHARP and queried additional SAM phrases.

I inspected the [Bridge](28d-bridge-overlay.png), [Workshop](28d-workshop-overlay.png), [Wet Lab](28d-wet-lab-overlay.png), [Dry Lab](28d-dry-lab-overlay.png), and [Editing Room](28d-editing-overlay.png) overlays. The Wet Lab panel's glass mask docks when the viewport crops it offscreen.

One continuous sea layer now sits behind the four painted cutouts. The [idle Bridge](28d-bridge-live.png) and [lightning frame](28d-bridge-lightning.png) show clean mullions, moving waves, and synchronized console illumination. Radar and weather movement passed pixel checks. Both comms LEDs passed isolation checks in a widened viewport. The [Dry Lab](28d-dry-lab-live.png) retained subtle shimmer across all three screens.

Chrome ANGLE Metal measured **60.0 FPS** idle and hovering (five seconds each at 1440 × 900 and 2× browser DPR). The stage capped the backing buffer at 1.5×. The unit suite passed 169 tests with 19 optional Playwright skips. All 27 Chrome stage tests passed. The five-room WebGL and fallback walkthrough produced zero console errors or external requests.
