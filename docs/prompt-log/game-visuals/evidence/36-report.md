# Task 36 · Storm and room animations

The shared storm shader uses drifting cloud banks, five perspective swell octaves, wind-torn foam and spray, a rolling horizon, and separate rain streaks and glass rivulets. Bridge panoramas share one continuous sea. Game lightning illuminates the sky, water and room surfaces. Reduced motion holds the animation clock at zero.

| Room | Animation inventory |
|---|---|
| Bridge | Phosphor sweep, range rings and three radar echoes, weather isobars and storm core, two status LEDs |
| Mess Hall | Steam above the coffee carafe and soup pots, dust in the brass sconce light |
| Wet Lab | Two sloshing tanks with caustics and rising bubbles, status LED, screen shimmer |
| Editing Room | Laptop waveform and playhead, amber desk lamp dust, screen shimmer and status LED |
| Medical Bay | Terminal telemetry and screen shimmer, examination lamp dust |
| Dry Lab | Analysis monitor telemetry, desk lamp dust, three screen shimmers |
| Engineering Workshop | Maintenance terminal telemetry and screen shimmer, workbench lamp dust, pump panel LED |
| Player and Elena cabins | Dust in each desk lamp pool |

New placements were lifted from the existing baked depth maps. The room manifests and scenes retain their existing non-animation data, including stair polygons and people anchors.

## Chrome ANGLE Metal at 1440 × 900

Playwright launched Chrome on Apple M1 Pro. A WebGL draw-call probe counted 361 frame intervals over roughly six seconds in each room after warm-up.

| Room | Mean FPS | 95th-percentile interval | Slowest interval |
|---|---:|---:|---:|
| Bridge | 60.00 | 16.8 ms | 16.8 ms |
| Mess Hall | 60.00 | 16.8 ms | 16.8 ms |

Inspected all six 1440 × 900 captures, including the glazing, storm lighting, lamp pools, screens, and tank interiors. The capture sessions recorded zero console errors, warnings, or external requests.

- [Bridge storm](36-bridge-storm-1440.png) and [Bridge lightning](36-bridge-lightning-1440.png)
- [Mess Hall](36-mess-hall-1440.png)
- [Wet Lab](36-wet-lab-1440.png)
- [Editing Room](36-editing-room-1440.png)
- [Medical Bay](36-medical-bay-1440.png)

## Tests

- `uv run pytest -q` passed 182 tests and skipped 48 optional browser tests.
- `uv run --with playwright pytest -q` passed 230 tests, including the existing wave and lightning checks and the new normal-motion and byte-identical reduced-motion cases.
