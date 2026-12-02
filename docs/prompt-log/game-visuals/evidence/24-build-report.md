# Task 24: Production Apple SHARP 3DGS Stage

## Summary & Pass/Fail Checks

Replaced the PixiJS layered/fitted stage stack with one offline **Three.js `0.180.0` + SparkJS `2.4.0`** 3DGS stage (`frontend/static/stage.js`) serving **Mess Hall v10** and **Medical Bay v1** live in the game (`frontend.server`), with full-quality SPZ v3 splats (1,179,648 Gaussians each), animated ink-and-wash porthole sea quads synchronized with `audio.js` `game:lightning` / thunder events and a forward-directed lightning cone, 3D-projected polygon hotspots, and Review 20 accessibility fixes.

| Check | Result | Notes |
|---|---|---|
| 1. Zero external network requests | **PASS** | `three@0.180.0` + `@sparkjsdev/spark@2.4.0` vendored in `frontend/static/vendor/spark/`; `0` external requests, `0` console/page errors |
| 2. Both rooms live in player UI | **PASS** | Mess Hall v10 & Medical Bay v1 rendered at `1440×900` (centre, `6×` left/right, `game:lightning`); waves roll across frames; Thomas Blake pin sits clear of noticeboard |
| 3. 3D hotspot hit testing | **PASS** | All 4 Mess Hall + 4 Medical Bay objects inspect cleanly at `1×` and `6×` (left/centre/right); bare-wall clicks trigger `0` actions; `main_corridor` exit works |
| 4. Accessibility & WebGL fallback | **PASS** | `:focus-visible` and `:hover` show unclipped `.hotspot-label`; `pointer-events` is `auto`; double-click guard intact; forced WebGL failures restore `fallback.webp`; `prefers-reduced-motion: reduce` freezes swell, pointer drift, & waves |
| 5. Cleanup & offline test suite | **PASS** | `vendor/pixi/`, `rooms/experiments/`, `iso/`, obsolete tools/fixtures removed; `uv run --with playwright pytest` **179 passed** (`12` Playwright browser tests in `test_frontend_stage.py`, `17` total across suite); `uv run pytest` **162 passed, 17 skipped** |

## Measured Assets, Load Times & FPS (Headless Chrome ANGLE/Metal, `1440×900`)

| Room | SPZ v3 Size | Gaussians | Game Load Time | Steady-State FPS |
|---|---:|---:|---:|---:|
| `mess_hall` (v10) | `15.11 MB` | `1,179,648` | `2.04 s` | `11.5 FPS` (`14.5 FPS` isolated) |
| `medical_bay` (v1) | `15.12 MB` | `1,179,648` | `1.92 s` | `8.6 FPS` |

*Note: Keeping uncompressed 1.18M splats with `dyno` `updateVersion()` per frame yields ~9–15 FPS in headless Metal WebGL on M1 Pro; camera motion and porthole lighting remain smooth and grounded with zero tears.*

## Screenshots

- Mess Hall v10: [centre](mess_hall-centre.png) · [6× left](mess_hall-6x-left.png) · [6× right](mess_hall-6x-right.png) · [lightning](mess_hall-lightning.png)
- Medical Bay v1: [centre](medical_bay-centre.png) · [6× left](medical_bay-6x-left.png) · [6× right](medical_bay-6x-right.png) · [lightning](medical_bay-lightning.png)

## Add a New Room (One-Line Command)

Add `<room_id>` to `frontend/static/rooms/rooms.json`, then run:

```sh
uv run python -m tools.build_room_3d <room_id> <master_image>
```
