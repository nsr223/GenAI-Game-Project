"""Offline tests for the SHARP-baked 3D mesh stage, 3D room builder, and accessibility."""
from __future__ import annotations

import base64
from io import BytesIO
import json
import math
import os
from pathlib import Path
import shutil
import socket
import struct
import sys
from threading import Thread

import httpx
import numpy as np
from PIL import Image, ImageChops
import pytest
import uvicorn
import yaml

from frontend.server import app
from frontend.saves import pack_game
from game import Game
from tests.test_frontend_journal_tabs import SAVE_SECRET, SLOT, enter_investigation, local_game, playwright
from tools import build_room_3d as builder

ROOT = Path(__file__).resolve().parents[1]
ROOMS_DIR = ROOT / "frontend/static/rooms"
ROOMS_JSON = ROOMS_DIR / "rooms.json"
SCENES_JSON = ROOT / "frontend/scenes.json"
LOCATIONS_YAML = ROOT / "data/locations.yaml"
VENDOR_SPARK = ROOT / "frontend/static/vendor/spark"
STAGE_JS = ROOT / "frontend/static/stage.js"
AUDIO_JS = ROOT / "frontend/static/audio.js"

BUILT_ROOMS = (
    "mess_hall",
    "medical_bay",
    "bridge",
    "wet_lab",
    "dry_lab",
    "crew_quarters",
    "editing_room",
    "engineering_workshop",
    "main_corridor",
    "lower_corridor",
    "upper_stairs",
    "lower_stairs",
    "sleeping_room_a",
    "sleeping_room_b",
)
PORTHOLE_ROOMS = {
    "mess_hall", "medical_bay", "wet_lab", "dry_lab", "upper_stairs",
    "sleeping_room_a", "sleeping_room_b",
}


@pytest.fixture
def webgl_browser(playwright):
    chrome = (
        os.environ.get("CHROME_BIN")
        or shutil.which("google-chrome")
        or shutil.which("chromium")
        or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    )
    with playwright.sync_playwright() as pw:
        executable = chrome if Path(chrome).is_file() else pw.chromium.executable_path
        if not Path(executable).is_file():
            pytest.skip("Chrome or Chromium required for the browser tests")
        args = ["--enable-webgl", "--ignore-gpu-blocklist"]
        if sys.platform == "darwin":
            args.extend(["--use-gl=angle", "--use-angle=metal"])
        instance = pw.chromium.launch(executable_path=executable, args=args)
        try:
            yield instance
        finally:
            instance.close()


def capture_errors(page):
    errors = []
    page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
    page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type in ("error", "warning") else None)
    return errors


def capture_external_requests(page, base_url):
    external = []
    page.on(
        "request",
        lambda req: external.append(req.url) if not req.url.startswith((base_url, "data:", "blob:")) else None,
    )
    return external


def move(page, destination):
    target = page.locator(f"button[data-target={destination}]")
    symbol = target.locator(".symbol")
    (symbol if symbol.count() else target).click()
    page.locator(f"body[data-mode=ready][data-room={destination}]").wait_for()


def enter_room(page, base_url, destination):
    enter_investigation(page, base_url)
    move(page, "crew_quarters")
    move(page, "main_corridor")
    move(page, destination)


def set_drift(page, scene_box, drift):
    x = scene_box["x"] + scene_box["width"] / 2 + drift * (scene_box["width"] / 2 - 2)
    y = scene_box["y"] + scene_box["height"] / 2
    page.mouse.move(x, y)
    page.evaluate(
        "([px, py]) => document.querySelector('.scene').dispatchEvent(new PointerEvent('pointermove', {clientX: px, clientY: py}))",
        [x, y],
    )
    page.wait_for_timeout(450)


# ---------------------------------------------------------------------------
# Static structure, cleanup, YAML alignment, and no-hardcoded-ID checks
# ---------------------------------------------------------------------------


def test_obsolete_assets_removed_and_three_vendored():
    assert not (ROOT / "frontend/static/vendor/pixi").exists()
    assert not (ROOT / "frontend/static/iso").exists()
    assert not (ROOT / "frontend/static/rooms/experiments").exists()
    assert not (ROOT / "frontend/static/rooms/layouts.json").exists()
    for name in ("export.html", "painting.js", "preview.html"):
        assert not (ROOMS_DIR / name).exists()
    for name in ("fit_room.py", "place_sprite.py", "layer_room.py", "room_observations"):
        assert not (ROOT / "tools" / name).exists()
    assert not (ROOT / "tests/fixtures/layer_room").exists()

    assert not (VENDOR_SPARK / "spark.module.js").exists()
    assert not (VENDOR_SPARK / "addons").exists()
    for rel in ("three.module.js", "three.core.js", "README.md"):
        assert (VENDOR_SPARK / rel).is_file()
    readme = (VENDOR_SPARK / "README.md").read_text()
    assert "0.180.0" in readme and "2.4.0" not in readme


def test_no_hardcoded_room_ids_in_stage_or_builder():
    stage_src = STAGE_JS.read_text()
    builder_src = Path(builder.__file__).read_text()
    for room_id in BUILT_ROOMS:
        assert room_id not in stage_src
        assert room_id not in builder_src


def test_berth_hover_outlines_cover_the_whole_bunk():
    """A bunk ladder must not cut the berth outline short (PR #42 review)."""
    checked = 0
    for room_id in BUILT_ROOMS:
        scene = json.loads((ROOMS_DIR / room_id / "scene.json").read_text())
        hotspots = scene.get("hotspots", {})
        if isinstance(hotspots, list):
            hotspots = {spot["id"]: spot for spot in hotspots}
        for spot_id, spot in hotspots.items():
            if not spot_id.startswith("berth_"):
                continue
            xs = [x for x, _ in spot["polygon"]]
            ys = [y for _, y in spot["polygon"]]
            left, top, right, bottom = spot["box"]
            assert max(xs) - min(xs) >= 0.9 * (right - left), (room_id, spot_id)
            assert max(ys) - min(ys) >= 0.9 * (bottom - top), (room_id, spot_id)
            checked += 1
    assert checked >= 8


def test_bounded_animation_masks_match_room_schema():
    bounded = {"water_ripple", "radar_sweep", "weather_pulse", "diagnostic_trace", "screen_flicker"}
    rooms = json.loads(ROOMS_JSON.read_text())
    for room_id in BUILT_ROOMS:
        room_dir = ROOMS_DIR / room_id
        scene = json.loads((room_dir / "scene.json").read_text())
        specs = rooms[room_id].get("animations", [])
        animations = scene.get("animations", [])
        used = set()
        for spec, anim in zip(specs, animations, strict=True):
            assert spec["type"] == anim["type"]
            if anim["type"] not in bounded:
                assert "mask" not in spec and "mask" not in anim
                continue
            ref = anim["mask"]
            assert ref == spec["mask"]
            src, channel = ref["src"], ref["channel"]
            assert Path(src).name == src and src.endswith(".png")
            assert type(channel) is int and 0 <= channel < 4
            assert (src, channel) not in used
            used.add((src, channel))
            with Image.open(room_dir / src) as packed:
                assert packed.format == "PNG"
                assert packed.size == tuple(scene["size"])
                assert channel < len(packed.getbands())
                assert packed.getchannel(channel).getbbox() == tuple(ref["bounds_px"])


@pytest.mark.parametrize("room_id", BUILT_ROOMS)
def test_room_assets_and_yaml_ids_match(room_id):
    raw_yaml = yaml.safe_load(LOCATIONS_YAML.read_text())
    locations = raw_yaml["locations"]
    shared = raw_yaml.get("shared_objects") or {}
    yaml_room = locations[room_id]
    expected_objects = set(yaml_room["objects"]) | {
        oid for oid, spec in shared.items() if room_id in spec.get("locations", [])
    }
    valid_targets = expected_objects | set(yaml_room["connects_to"])
    rooms_cfg = json.loads(ROOMS_JSON.read_text())[room_id]
    scene_path = ROOMS_DIR / room_id / "scene.json"
    assert scene_path.is_file()
    assert not (ROOMS_DIR / room_id / "scene.spz").exists()
    assert (ROOMS_DIR / room_id / "albedo.webp").is_file()
    assert (ROOMS_DIR / room_id / "depth.png").is_file()
    assert (ROOMS_DIR / room_id / "fallback.webp").is_file()
    total_bytes = sum(
        (ROOMS_DIR / room_id / name).stat().st_size
        for name in ("albedo.webp", "depth.png", "scene.json")
    )
    assert total_bytes < 1.5 * 1024 * 1024

    scene = json.loads(scene_path.read_text())
    assert scene["version"] == 2
    assert scene["albedo"] == "albedo.webp"
    assert scene["depth"] == "depth.png"
    assert 0.2 <= scene["z_min"] < scene["z_max"]
    assert scene["fallback"] == "fallback.webp"
    assert scene["size"] == [2048, 960]
    assert scene["focal_px"] > 1000
    assert scene["target_z"] < -1.0
    cfg_targets = set(rooms_cfg["objects"])
    assert expected_objects <= cfg_targets <= valid_targets
    assert set(scene["hotspots"]) == cfg_targets
    assert len(scene["lights"]) >= 1
    if room_id in PORTHOLE_ROOMS:
        assert len(scene["portholes"]) >= 1
    else:
        assert isinstance(scene["portholes"], list)

    for obj_id, spot in scene["hotspots"].items():
        assert len(spot["anchor"]) == 3 and spot["anchor"][2] == pytest.approx(spot["depth_z"])
        assert spot["depth_z"] < -0.5
        x0, y0, x1, y1 = spot["box"]
        assert 0 <= x0 < x1 <= 2048 and 0 <= y0 < y1 <= 960
        assert len(spot["polygon"]) >= 4, obj_id
        if room_id == "crew_quarters" and obj_id in {"sleeping_room_a", "sleeping_room_b"}:
            assert 320 <= x0 < x1 <= 1730, obj_id

    scenes_cfg = json.loads(SCENES_JSON.read_text())[room_id]
    assert scenes_cfg["image"] == f"/static/rooms/{room_id}/fallback.webp"
    for item_id in [*expected_objects, *yaml_room["connects_to"]]:
        assert item_id in scenes_cfg
        left, top, width, height = scenes_cfg[item_id]
        assert 0 <= left and left + width <= 100 and 0 <= top and top + height <= 100

    # Ensure Thomas Blake's pin in Mess Hall does not overlap the noticeboard.
    if room_id == "mess_hall":
        bx, by, bz = scene["people"]["thomas_blake"]
        u = 1024.0 + (bx / -bz) * scene["focal_px"]
        v = 480.0 - (by / -bz) * scene["focal_px"]
        nx0, ny0, nx1, ny1 = scene["hotspots"]["mess_noticeboard"]["box"]
        assert not (nx0 - 30 <= u <= nx1 + 30 and ny0 - 30 <= v <= ny1 + 30)


# ---------------------------------------------------------------------------
# Deterministic offline tools.build_room_3d tests
# ---------------------------------------------------------------------------


def _write_synthetic_sharp_ply(path: Path, n_verts: int = 200, focal_px: float = 1568.3014) -> None:
    """Create a minimal binary PLY matching Apple SHARP's 14-float vertex layout."""
    rng = np.random.default_rng(7)
    verts = np.zeros((n_verts, 14), dtype=np.float32)
    # Spread points across the image plane at z in [2.5, 4.0] in OpenCV coords.
    zs = rng.uniform(2.6, 3.8, size=n_verts).astype(np.float32)
    us = rng.uniform(100, 1948, size=n_verts).astype(np.float32)
    vs = rng.uniform(100, 860, size=n_verts).astype(np.float32)
    verts[:, 0] = (us - 1024.0) * zs / focal_px
    verts[:, 1] = (vs - 480.0) * zs / focal_px
    verts[:, 2] = zs
    verts[:, 6] = 2.0  # logit opacity -> ~0.88 active

    # Ensure deterministic points inside two object boxes (left & right).
    for i, (u, v, z) in enumerate([(400, 500, 3.1), (1500, 520, 2.8), (600, 200, 4.1)]):
        verts[i, 0] = (u - 1024.0) * z / focal_px
        verts[i, 1] = (v - 480.0) * z / focal_px
        verts[i, 2] = z

    header = "\n".join([
        "ply",
        "format binary_little_endian 1.0",
        f"element vertex {n_verts}",
        *[f"property float {p}" for p in (
            "x", "y", "z", "f_dc_0", "f_dc_1", "f_dc_2", "opacity",
            "scale_0", "scale_1", "scale_2", "rot_0", "rot_1", "rot_2", "rot_3",
        )],
        "element extrinsic 16",
        "property float extrinsic",
        "element intrinsic 9",
        "property float intrinsic",
        "element image_size 2",
        "property uint image_size",
        "end_header",
        "",
    ]).encode("ascii")
    extrinsic = np.eye(4, dtype=np.float32).reshape(-1)
    intrinsic = np.array([[focal_px, 0, 1024], [0, focal_px, 480], [0, 0, 1]], dtype=np.float32).reshape(-1)
    image_size = np.array([2048, 960], dtype=np.uint32)
    path.write_bytes(header + verts.tobytes() + extrinsic.tobytes() + intrinsic.tobytes() + image_size.tobytes())


def _mask_data_url(box: tuple[int, int, int, int]) -> str:
    im = Image.new("L", (2048, 960), 0)
    arr = np.asarray(im).copy()
    x0, y0, x1, y1 = box
    arr[y0:y1, x0:x1] = 255
    buf = BytesIO()
    Image.fromarray(arr).save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def test_build_room_3d_deterministic_and_cached_offline(tmp_path):
    master_path = tmp_path / "master.webp"
    Image.new("RGB", (2048, 960), (40, 60, 80)).save(master_path, "WEBP")
    ply_path = tmp_path / "synthetic.ply"
    _write_synthetic_sharp_ply(ply_path)

    rooms_cfg = tmp_path / "rooms.json"
    rooms_cfg.write_text(json.dumps({
        "test_room": {
            "objects": {
                "left_obj": {"phrases": ["cabinet"], "hint_box": [0.10, 0.35, 0.35, 0.75]},
                "right_obj": {"phrases": ["cabinet"], "hint_box": [0.60, 0.35, 0.85, 0.75]},
            },
            "lights": [
                {"pos": [0.5, 0.5, -3.5], "color": [1.0, 0.8, 0.5], "radius": 3.0, "flicker": "steady"},
                {"px": [400, 500], "z_offset": 0.1, "color": [0.8, 0.9, 1.0], "radius": 2.4, "flicker": "fluorescent_hum"},
            ],
            "portholes": [{"px": [600, 200], "radius_px": 70, "beam_dir": [0.2, -0.4, 0.9], "range": 4.5}],
            "windows": [{
                "quad_px": [[220, 120], [520, 120], [500, 320], [200, 320]],
                "beam_dir": [0.1, -0.35, 0.93],
                "range": 5.2,
            }],
            "animations": [
                {"type": "diagnostic_trace", "quad_px": [[320, 440], [480, 440], [480, 560], [320, 560]], "color": [0.4, 0.7, 0.8]},
                {"type": "status_led", "px": [1500, 520], "radius_px": 8, "color": [1.0, 0.5, 0.2]},
            ],
            "people": {"npc_one": [0.0, 0.0, -3.0]},
        }
    }))

    requests = []

    def sam_handler(request: httpx.Request) -> httpx.Response:
        requests.append(request.url)
        return httpx.Response(200, json={
            "scores": [0.95, 0.91],
            "masks": [
                {"url": _mask_data_url((300, 420, 500, 620))},
                {"url": _mask_data_url((1400, 440, 1600, 640))},
            ],
        })

    cache_dir = tmp_path / "cache"
    out_dir = tmp_path / "out"
    with httpx.Client(transport=httpx.MockTransport(sam_handler)) as client:
        doc1 = builder.build_room_3d(
            "test_room",
            master_path,
            rooms_config=rooms_cfg,
            output_dir=out_dir,
            cache_dir=cache_dir,
            ply_override=ply_path,
            sam_client=client,
            fal_key="test-fal-key",
        )
    assert len(requests) == 1
    first_files = {p.name: p.read_bytes() for p in out_dir.iterdir()}
    assert set(first_files) == {"albedo.webp", "depth.png", "fallback.webp", "scene.json"}
    assert doc1["version"] == 2
    assert 0.2 <= doc1["z_min"] < doc1["z_max"]
    assert doc1["hotspots"]["left_obj"]["box"] == [300, 420, 500, 620]
    assert doc1["hotspots"]["right_obj"]["box"] == [1400, 440, 1600, 640]
    assert doc1["hotspots"]["left_obj"]["depth_z"] != doc1["hotspots"]["right_obj"]["depth_z"]
    assert len(doc1["portholes"]) == 1
    assert len(doc1["lights"]) == 2
    assert "px" not in doc1["lights"][1] and len(doc1["lights"][1]["pos"]) == 3
    assert -3.8 <= doc1["lights"][1]["pos"][2] <= -2.5
    assert doc1["lights"][1]["pos"][0] < 0.0
    assert len(doc1["windows"]) == 1
    assert len(doc1["windows"][0]["quad"]) == 4 and len(doc1["windows"][0]["quad_uv"]) == 4
    assert len(doc1["animations"]) == 2
    assert doc1["animations"][0]["type"] == "diagnostic_trace" and len(doc1["animations"][0]["quad"]) == 4
    assert doc1["animations"][1]["type"] == "status_led" and len(doc1["animations"][1]["pos"]) == 3

    # Second run with same inputs must make ZERO HTTP calls (even without fal_key) and be byte-identical.
    with httpx.Client(transport=httpx.MockTransport(lambda req: pytest.fail(f"Unexpected request: {req.url}"))) as client:
        builder.build_room_3d(
            "test_room",
            master_path,
            rooms_config=rooms_cfg,
            output_dir=out_dir,
            cache_dir=cache_dir,
            ply_override=ply_path,
            sam_client=client,
            fal_key=None,
        )
    assert {p.name: p.read_bytes() for p in out_dir.iterdir()} == first_files


def test_build_room_3d_skip_sharp_requires_cached_ply(tmp_path):
    master_path = tmp_path / "master.webp"
    Image.new("RGB", (2048, 960), (0, 0, 0)).save(master_path, "WEBP")
    with pytest.raises(FileNotFoundError, match="--skip-sharp"):
        builder.run_sharp_or_cache(b"fake-png", tmp_path / "cache", skip_sharp=True)


# ---------------------------------------------------------------------------
# Live Playwright WebGL, 3D hotspot, porthole & accessibility tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("drift_scale", [1, 6])
@pytest.mark.parametrize("room_id", ("mess_hall", "medical_bay"))
def test_3d_hotspots_zero_external_network_and_bare_wall(webgl_browser, local_game, room_id, drift_scale):
    scene_cfg = json.loads((ROOMS_DIR / room_id / "scene.json").read_text())
    expected_objects = list(scene_cfg["hotspots"])

    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1) as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        sent = []
        page.on(
            "request",
            lambda req: sent.append((req.post_data_json["action"], req.post_data_json.get("target")))
            if req.url.endswith("/action")
            else None,
        )

        enter_room(page, f"{local_game}/?test-drift={drift_scale}", room_id)
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        scene = page.locator(".scene")
        scene.scroll_into_view_if_needed()
        assert page.locator(".stage-pin").count() == 1

        # Verify pointer-events is not 'none' on interactive stage buttons.
        pe_values = page.locator("#hotspots .hotspot").evaluate_all(
            "els => els.map(el => getComputedStyle(el).pointerEvents)"
        )
        assert all(pe != "none" for pe in pe_values)

        cdp = page.context.new_cdp_session(page)
        symbol_x_by_drift = {}
        for drift in (-1, 0, 1):
            frame = scene.bounding_box()
            set_drift(page, frame, drift)
            symbol_x_by_drift[drift] = {}

            for obj_id in expected_objects:
                sym = page.locator(f"button.hotspot[data-target={obj_id}] .symbol").bounding_box()
                assert sym is not None, (room_id, obj_id, drift)
                cx = sym["x"] + sym["width"] / 2
                cy = sym["y"] + sym["height"] / 2
                symbol_x_by_drift[drift][obj_id] = cx

                hit = page.evaluate(
                    "([x, y]) => document.elementFromPoint(x, y)?.closest('.hotspot')?.dataset.target",
                    [cx, cy],
                )
                assert hit == obj_id, (room_id, drift, obj_id, hit)

                before = len(sent)
                with page.expect_response(lambda r: r.url.endswith("/action"), timeout=5000):
                    for ev, btns in (("mousePressed", 1), ("mouseReleased", 0)):
                        cdp.send(
                            "Input.dispatchMouseEvent",
                            {"type": ev, "x": cx, "y": cy, "button": "left", "buttons": btns, "clickCount": 1},
                        )
                assert sent[before:] == [("inspect", obj_id)]
                page.locator("body[data-mode=ready]").wait_for()
                # Re-assert drift after click and verify canvas wasn't torn down on inspect!
                assert page.locator(".eye-level-room canvas").count() == 1

            # Bare wall click must hit NO hotspot and send 0 /action requests.
            wall_x = frame["x"] + frame["width"] * (0.20 if room_id == "mess_hall" else 0.85)
            wall_y = frame["y"] + frame["height"] * 0.14
            wall_hit = page.evaluate(
                "([x, y]) => document.elementFromPoint(x, y)?.closest('.hotspot')?.dataset.target ?? null",
                [wall_x, wall_y],
            )
            assert wall_hit is None, (room_id, drift, wall_hit)
            before = len(sent)
            for ev, btns in (("mousePressed", 1), ("mouseReleased", 0)):
                cdp.send(
                    "Input.dispatchMouseEvent",
                    {"type": ev, "x": wall_x, "y": wall_y, "button": "left", "buttons": btns, "clickCount": 1},
                )
            page.wait_for_timeout(150)
            assert len(sent) == before

        # Verify 3D parallax actually shifted projected hotspot markers across left/right drift.
        for obj_id in expected_objects:
            assert symbol_x_by_drift[-1][obj_id] != pytest.approx(symbol_x_by_drift[1][obj_id], abs=0.5)

        # Verify docked main_corridor exit works.
        assert scene.locator(".stage-edge").evaluate_all("els => els.map(e => e.dataset.target)") == ["main_corridor"]
        move(page, "main_corridor")
        assert sent[-1] == ("move", "main_corridor")
        assert not errors
        assert not external


def test_same_room_inspect_preserves_webgl_canvas_and_double_click_guard(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1) as page:
        errors = capture_errors(page)
        enter_room(page, local_game, "mess_hall")
        canvas = page.locator(".eye-level-room canvas")
        canvas.wait_for(timeout=15000)
        page.evaluate("() => { window.__stageCanvas = document.querySelector('.eye-level-room canvas'); }")

        sent = []
        page.on("request", lambda r: sent.append(r.post_data_json["target"]) if r.url.endswith("/action") else None)

        # Double-click guard: clickCount=2 must NOT send a second action.
        sym = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()
        cx, cy = sym["x"] + sym["width"] / 2, sym["y"] + sym["height"] / 2
        with page.expect_response(lambda r: r.url.endswith("/action"), timeout=5000):
            page.mouse.dblclick(cx, cy)
        page.locator("body[data-mode=ready]").wait_for()
        page.wait_for_timeout(150)
        assert sent == ["mess_table"]
        assert page.evaluate("() => document.querySelector('.eye-level-room canvas') === window.__stageCanvas")
        assert not errors


def test_focus_visible_shows_hotspot_label(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1) as page:
        errors = capture_errors(page)
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)

        # Move keyboard focus via Tab until a stage hotspot receives :focus-visible.
        for _ in range(15):
            page.keyboard.press("Tab")
            focused_target = page.evaluate(
                "() => document.activeElement?.matches('#hotspots .hotspot:focus-visible') ? document.activeElement.dataset.target : null"
            )
            if focused_target:
                break
        assert focused_target is not None
        label = page.locator(f"#hotspots .hotspot[data-target={focused_target}] .hotspot-label")
        label.wait_for(state="visible")
        box = label.bounding_box()
        assert box is not None and box["width"] > 20 and box["height"] > 10
        assert not errors


def test_mess_hall_pin_opens_thomas_dialogue(webgl_browser, local_game, playwright):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_room(page, local_game, "mess_hall")
        pin = page.locator("#hotspots button.stage-pin[data-npc=thomas_blake]")
        playwright.expect(pin).to_have_accessible_name("Talk to Thomas Blake")
        pin.click()
        playwright.expect(page.locator("#dialogue")).to_be_visible()
        playwright.expect(page.locator("#speaker-name")).to_have_text("Thomas Blake")
        page.keyboard.press("Escape")
        playwright.expect(pin).to_be_focused()
        page.keyboard.press("Enter")
        playwright.expect(page.locator("#speaker-name")).to_have_text("Thomas Blake")
        playwright.expect(page.locator("#dialogue")).to_be_visible()
        assert not errors
        assert not external


def test_stage_tooltip_stays_within_scene(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 800, "height": 900}, reduced_motion="reduce") as page:
        enter_room(page, local_game, "dry_lab")
        target = page.locator(".eye-level-room [data-target=lab_internal_door]")
        target.locator(".symbol").hover()
        label = target.locator(".hotspot-label")
        label.wait_for(state="visible")
        for width in (800, 540, 1440):
            page.set_viewport_size({"width": width, "height": 900})
            target.locator(".symbol").hover()
            label.wait_for(state="visible")
            bounds = page.locator(".scene").bounding_box()
            tip = label.bounding_box()
            assert bounds["x"] <= tip["x"] <= tip["x"] + tip["width"] <= bounds["x"] + bounds["width"]
            assert bounds["y"] <= tip["y"] <= tip["y"] + tip["height"] <= bounds["y"] + bounds["height"]


def _canvas_image(page):
    return Image.open(BytesIO(page.locator(".eye-level-room canvas").screenshot())).convert("RGB")


def _image_patch(image, box):
    return np.asarray(
        image.crop(tuple(round(p * size) for p, size in zip(box, image.size * 2))), dtype=np.float32
    )


def _canvas_patches_mean(page, *boxes) -> list[tuple[float, float, float]]:
    image = _canvas_image(page)
    return [tuple(float(v) for v in _image_patch(image, box).mean(axis=(0, 1))) for box in boxes]


def test_window_masks_match_room_schema():
    rooms = json.loads(ROOMS_JSON.read_text())
    for path in ROOMS_DIR.glob("*/scene.json"):
        scene = json.loads(path.read_text())
        if not (scene.get("windows") or scene.get("portholes")):
            assert "window_mask" not in scene
            continue
        ref = scene["window_mask"]
        assert ref == rooms[path.parent.name]["window_mask"]
        assert ref == {"src": "window_mask.png", "channel": 0}
        with Image.open(path.parent / ref["src"]) as image:
            assert image.mode == "L"
            assert image.size == tuple(scene["size"])
            assert set(np.unique(np.asarray(image))) == {0, 127, 255}


@pytest.mark.parametrize("mask_status", ["valid", "absent", "missing", "corrupt"])
def test_glass_mask_preserves_frame_and_reveals_moving_sea(webgl_browser, local_game, mask_status):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1) as page:
        errors = capture_errors(page)

        def isolate_window(route):
            response = route.fetch()
            scene = response.json()
            scene["animations"] = []
            for light in scene["lights"]:
                light["flicker"] = "steady"
            if mask_status == "absent":
                scene.pop("window_mask")
            route.fulfill(response=response, json=scene)

        page.route("**/mess_hall/scene.json", isolate_window)
        if mask_status == "missing":
            page.route("**/mess_hall/window_mask.png", lambda route: route.fulfill(status=404))
        if mask_status == "corrupt":
            page.route("**/mess_hall/window_mask.png", lambda route: route.fulfill(
                status=200, content_type="image/png", body=b"invalid PNG"
            ))
        enter_room(page, f"{local_game}/?test-drift=0", "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        page.wait_for_timeout(400)
        before = _canvas_image(page)
        page.wait_for_timeout(650)
        after = _canvas_image(page)

        # Centered 1440×900 camera projects each painting pixel at 0.84375 scale.
        def sample(x, y):
            return (round(720 + (x - 1024) * 0.84375), round(450 + (y - 480) * 0.84375))

        frame = sample(510, 205)  # 4 px beyond the glass edge after --grow 2
        assert before.getpixel(frame) == after.getpixel(frame)
        glass = (*sample(565, 225), *sample(630, 252))
        assert np.asarray(ImageChops.difference(before.crop(glass), after.crop(glass))).mean() > 0.5
        assert not errors


def test_animated_porthole_waves_and_game_lightning_sync(webgl_browser, local_game):
    assert "game:lightning" in AUDIO_JS.read_text()
    assert "setTimeout" in AUDIO_JS.read_text() and "250" in AUDIO_JS.read_text()

    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1) as page:
        errors = capture_errors(page)
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        page.wait_for_timeout(400)

        # Mess Hall porthole glass region in 16:9 crop (~x=21%..28%, y=15%..28%).
        porthole_rect = (0.215, 0.155, 0.285, 0.275)
        # Table surface illuminated by the directional lightning cone.
        table_rect = (0.35, 0.50, 0.58, 0.62)

        def snap_porthole():
            png_bytes = page.locator(".eye-level-room canvas").screenshot()
            img = Image.open(BytesIO(png_bytes)).convert("RGB")
            return img.crop((
                int(porthole_rect[0] * img.width),
                int(porthole_rect[1] * img.height),
                int(porthole_rect[2] * img.width),
                int(porthole_rect[3] * img.height),
            ))

        frame_a = snap_porthole()
        page.wait_for_timeout(650)
        frame_b = snap_porthole()
        diff = np.asarray(ImageChops.difference(frame_a, frame_b), dtype=np.float32)
        assert diff.mean() > 0.5, "Expected animated porthole sea waves to evolve across frames"

        base_port, base_table = _canvas_patches_mean(page, porthole_rect, table_rect)

        page.evaluate("() => document.dispatchEvent(new CustomEvent('game:lightning', {detail: {room: 'mess_hall'}}))")
        page.wait_for_timeout(75)

        flash_port, flash_table = _canvas_patches_mean(page, porthole_rect, table_rect)
        assert flash_port[2] > base_port[2] + 8.0
        assert flash_table[2] > base_table[2] + 4.0
        assert not errors


def test_bridge_window_cutouts_and_instrument_animation(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}) as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_room(page, f"{local_game}/?test-drift=0", "upper_stairs")
        move(page, "bridge")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)

        # Sample each pane in the lower wave band and the three instrument regions.
        panes = [(x - 0.035, 0.34, x + 0.035, 0.44) for x in (0.32, 0.465, 0.62, 0.785)]
        radar = (0.068, 0.60, 0.135, 0.71)
        weather = (0.528, 0.555, 0.618, 0.622)
        wall_under_panes = (0.44, 0.49, 0.75, 0.52)
        console = (0.115, 0.77, 0.18, 0.82)
        before = _canvas_image(page)
        page.wait_for_timeout(650)
        idle = _canvas_image(page)
        for box in [*panes, radar, weather]:
            delta = np.abs(_image_patch(idle, box) - _image_patch(before, box))
            assert delta.mean() > 0.25, box
        # The painted wall below the mullions stays in front of the sea geometry.
        assert _image_patch(idle, wall_under_panes)[:, :, 2].mean() > 85

        page.evaluate("document.dispatchEvent(new CustomEvent('game:lightning',{detail:{room:'bridge'}}))")
        page.wait_for_timeout(150)
        flash = _canvas_image(page)
        for box in [(x0, 0.22, x1, 0.30) for x0, _, x1, _ in panes] + [console]:
            blue_delta = _image_patch(flash, box)[:, :, 2] - _image_patch(idle, box)[:, :, 2]
            assert blue_delta.mean() > 8, box
        assert not errors
        assert not external


@pytest.mark.parametrize("packed_mask", ["valid", "corrupt", "missing"])
def test_room_animation_respects_image_space_mask(webgl_browser, local_game, packed_mask):
    room = "medical_bay"
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1) as page:
        errors = capture_errors(page)

        def isolate_animation(route):
            response = route.fetch()
            scene = response.json()
            scene["portholes"] = []
            for light in scene["lights"]:
                light["flicker"] = "steady"
            trace = next(anim for anim in scene["animations"] if anim["type"] == "diagnostic_trace")
            trace["mask"]["bounds_px"] = [900, 260, 1000, 340]
            scene["animations"] = [trace]
            route.fulfill(response=response, json=scene)

        def serve_test_mask(route):
            if packed_mask == "missing":
                route.fulfill(status=404)
                return
            if packed_mask == "corrupt":
                route.fulfill(status=200, content_type="image/png", body=b"invalid PNG")
                return
            # The trace samples green. Alpha is zero everywhere to catch premultiplication.
            image = Image.new("RGBA", (2048, 960))
            image.paste((0, 255, 0, 0), (900, 260, 1000, 340))
            encoded = BytesIO()
            image.save(encoded, format="PNG")
            route.fulfill(content_type="image/png", body=encoded.getvalue())

        page.route(f"**/{room}/scene.json", isolate_animation)
        page.route(f"**/{room}/anim_mask.png", serve_test_mask)
        enter_room(page, f"{local_game}/?test-drift=0", room)
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        # Screenshots include the DOM room-entry veil (scene.css room-fade, 180 ms). Frames taken while it
        # fades differ by 1-2 levels across the whole canvas, so let it finish before the first one.
        page.wait_for_function(
            "() => !document.getAnimations().some(a => a.animationName === 'room-fade' && a.playState !== 'finished')"
        )
        before = _canvas_image(page)
        page.wait_for_timeout(650)
        after = _canvas_image(page)

        # The centered camera gives 0.84375 canvas pixels per albedo pixel at 1440×900.
        # Both regions are within the original quad and lie near the mask's x=1000 edge.
        def pixels_changed(left, right):
            box = (
                0.5 + (left - 1024) * 0.84375 / 1440,
                0.5 + (263 - 480) * 0.84375 / 900,
                0.5 + (right - 1024) * 0.84375 / 1440,
                0.5 + (337 - 480) * 0.84375 / 900,
            )
            return np.count_nonzero(np.any(_image_patch(before, box) != _image_patch(after, box), axis=2))

        assert pixels_changed(950, 995) > 25
        if packed_mask == "valid":
            assert pixels_changed(1005, 1050) == 0
        else:
            assert pixels_changed(1005, 1050) > 25
        assert not errors


@pytest.mark.parametrize("room, patches", [
    ("mess_hall", {
        "coffee steam": (0.85, 0.14, 0.925, 0.25),
        "soup steam": (0.06, 0.215, 0.14, 0.33),
        "sconce dust": (0.63, 0.235, 0.79, 0.455),
    }),
    ("editing_room", {
        "laptop trace": (0.095, 0.483, 0.20, 0.545),
        "lamp dust": (0.105, 0.318, 0.245, 0.458),
    }),
])
@pytest.mark.parametrize("motion", ["no-preference", "reduce"])
def test_atmospheric_room_animations_respect_reduced_motion(webgl_browser, local_game, room, patches, motion):
    with webgl_browser.new_page(
        viewport={"width": 1440, "height": 900}, device_scale_factor=1, reduced_motion=motion,
    ) as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)

        def isolate_new_animations(route):
            response = route.fetch()
            scene = response.json()
            for light in scene["lights"]:
                light["flicker"] = "steady"
            scene["animations"] = [
                anim for anim in scene["animations"]
                if anim["type"] in {"steam_wisp", "dust_motes", "diagnostic_trace"}
            ]
            route.fulfill(response=response, json=scene)

        page.route(f"**/{room}/scene.json", isolate_new_animations)
        enter_room(page, f"{local_game}/?test-drift=0", room)
        canvas = page.locator(".eye-level-room canvas")
        canvas.wait_for(timeout=15000)

        shot_a = canvas.screenshot()
        page.wait_for_timeout(650)
        shot_b = canvas.screenshot()
        if motion == "reduce":
            assert shot_a == shot_b
        else:
            before, after = [Image.open(BytesIO(shot)).convert("RGB") for shot in (shot_a, shot_b)]
            for label, box in patches.items():
                delta = np.abs(_image_patch(after, box) - _image_patch(before, box))
                assert (delta.max(axis=2) >= 5).sum() > 25, label
        assert not errors
        assert not external


@pytest.mark.parametrize("failure", ["software-only", "context-lost", "missing-depth"])
def test_webgl_failure_restores_fallback_image_and_hotspots(webgl_browser, local_game, failure):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce") as page:
        errors = capture_errors(page)
        if failure == "software-only":
            page.add_init_script(
                """const realGet = HTMLCanvasElement.prototype.getContext;
                   HTMLCanvasElement.prototype.getContext = function(type, ...args) {
                     if (type.startsWith('webgl')) return null;
                     return realGet.call(this, type, ...args);
                   };"""
            )
        elif failure == "missing-depth":
            page.route("**/medical_bay/depth.png", lambda route: route.abort())

        enter_room(page, local_game, "medical_bay")
        if failure == "context-lost":
            page.locator(".eye-level-room canvas").wait_for(timeout=15000)
            page.locator(".eye-level-room canvas").evaluate(
                "c => c.getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()"
            )

        img = page.locator("#room-image")
        img.wait_for(state="visible", timeout=10000)
        assert img.get_attribute("src").endswith("/static/rooms/medical_bay/fallback.webp")
        assert not page.locator(".scene canvas").count()
        assert page.locator("#hotspots button.hotspot").count() == 5

        page.get_by_role("button", name="Inspect Examination station").click()
        page.locator("body[data-mode=ready]").wait_for()
        assert "clinical workspace" in page.locator("#message").inner_text()
        if failure != "missing-depth":
            assert not errors


def test_reduced_motion_freezes_camera_and_waves(webgl_browser, local_game):
    with webgl_browser.new_page(
        viewport={"width": 1440, "height": 900}, device_scale_factor=1, reduced_motion="reduce"
    ) as page:
        errors = capture_errors(page)
        enter_room(page, f"{local_game}/?test-drift=6", "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        scene = page.locator(".scene")
        frame = scene.bounding_box()
        page.mouse.move(10, 10)
        page.wait_for_timeout(150)

        sym_before = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()
        shot_a = page.locator(".eye-level-room canvas").screenshot()

        # Pointer sweep and time lapse must NOT move camera or waves under reduced motion.
        page.mouse.move(frame["x"] + 2, frame["y"] + 2)
        page.evaluate(
            "([px, py]) => document.querySelector('.scene').dispatchEvent(new PointerEvent('pointermove', {clientX: px, clientY: py}))",
            [frame["x"] + 2, frame["y"] + 2],
        )
        page.wait_for_timeout(400)
        sym_after = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()
        shot_b = page.locator(".eye-level-room canvas").screenshot()

        assert sym_after["x"] == pytest.approx(sym_before["x"], abs=0.1)
        assert sym_after["y"] == pytest.approx(sym_before["y"], abs=0.1)
        assert shot_a == shot_b
        assert not errors


def test_always_on_ocean_swell_and_pointer_parallax(webgl_browser, local_game):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1) as page:
        errors = capture_errors(page)
        enter_room(page, local_game, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        scene = page.locator(".scene")
        frame = scene.bounding_box()

        # Pointer idle: continuous 1x ocean swell moves projected hotspot markers across time.
        x0 = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()["x"]
        page.wait_for_timeout(900)
        x1 = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()["x"]
        assert abs(x1 - x0) > 0.2

        # Pointer move layers stronger parallax (+/-6.0 cm H), then pointerleave eases back.
        set_drift(page, frame, -1)
        left_x = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()["x"]
        set_drift(page, frame, 1)
        right_x = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()["x"]
        assert abs(left_x - right_x) > 3.0

        page.mouse.move(10, 10)
        page.evaluate("() => document.querySelector('.scene').dispatchEvent(new PointerEvent('pointerleave'))")
        page.wait_for_timeout(700)
        rest_x = page.locator("button.hotspot[data-target=mess_table] .symbol").bounding_box()["x"]
        assert min(left_x, right_x) - 1.5 <= rest_x <= max(left_x, right_x) + 1.5
        assert not errors


def test_all_unlocked_3d_rooms_mount_and_hit_test(webgl_browser, local_game, content):
    """Walk from Room B through the ship, including Room A with a seeded search grant."""
    route = [
        ("sleeping_room_b", None),
        ("crew_quarters", "crew_quarters"),
        ("sleeping_room_a", "sleeping_room_a"),
        ("crew_quarters", "crew_quarters"),
        ("main_corridor", "main_corridor"),
        ("mess_hall", "mess_hall"),
        ("main_corridor", "main_corridor"),
        ("medical_bay", "medical_bay"),
        ("main_corridor", "main_corridor"),
        ("dry_lab", "dry_lab"),
        ("main_corridor", "main_corridor"),
        ("editing_room", "editing_room"),
        ("main_corridor", "main_corridor"),
        ("upper_stairs", "upper_stairs"),
        ("bridge", "bridge"),
        ("upper_stairs", "upper_stairs"),
        ("main_corridor", "main_corridor"),
        ("lower_stairs", "lower_stairs"),
        ("lower_corridor", "lower_corridor"),
        ("engineering_workshop", "engineering_workshop"),
    ]
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1, reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        game = Game.new(content=content)
        game.state.personal_storage_search_authorized.append("personal_storage_elena")
        token = pack_game(game, SAVE_SECRET.encode())
        page.add_init_script(f"localStorage.setItem({SLOT!r}, {token!r})")
        enter_investigation(page, local_game)

        visited = set()
        for check_room, next_target in route:
            if next_target is not None:
                move(page, next_target)
            page.locator(".eye-level-room canvas").wait_for(timeout=15000)
            if check_room in visited:
                continue
            scene_cfg = json.loads((ROOMS_DIR / check_room / "scene.json").read_text())
            assert page.locator(".stage-pin").count() == len(scene_cfg["people"]), check_room
            for target_id in scene_cfg["hotspots"]:
                sym = page.locator(f"button.hotspot[data-target={target_id}] .symbol").bounding_box()
                assert sym is not None, (check_room, target_id)
                cx = sym["x"] + sym["width"] / 2
                cy = sym["y"] + sym["height"] / 2
                hit = page.evaluate(
                    "([x, y]) => document.elementFromPoint(x, y)?.closest('.hotspot')?.dataset.target",
                    [cx, cy],
                )
                assert hit == target_id, (check_room, target_id, hit)
            visited.add(check_room)

        assert visited == set(BUILT_ROOMS) - {"wet_lab"}
        assert not errors
        assert not external


@pytest.mark.parametrize("width,height", [(1440, 900), (1280, 720)])
@pytest.mark.parametrize("webgl", [True, False], ids=["3d", "2d"])
def test_room_markers_stay_in_view(webgl_browser, local_game, content, width, height, webgl):
    """Check all controls, including generic rooms and both states of the Wet Lab exit."""
    failures = []
    motion = "no-preference" if webgl and width == 1440 else "reduce"
    with webgl_browser.new_page(viewport={"width": width, "height": height}, reduced_motion=motion) as page:
        if not webgl:
            page.add_init_script("""
                const getContext = HTMLCanvasElement.prototype.getContext;
                HTMLCanvasElement.prototype.getContext = function(type, ...args) {
                    return type.startsWith("webgl") ? null : getContext.call(this, type, ...args);
                };
            """)

        enter_investigation(page, local_game)
        rooms = [(room, True) for room in content.locations]
        rooms.extend([("dry_lab", False), ("main_corridor", False)])
        for room, lab_open in rooms:
            game = Game.new(content=content)
            game.state.location = room
            game.state.turn = 1
            game.state.flags.update(wet_lab_secured=True, wet_lab_inspection_authorized=lab_open)
            game.state.personal_storage_search_authorized.append("personal_storage_elena")
            token = pack_game(game, SAVE_SECRET.encode())
            page.evaluate("([key, value]) => localStorage.setItem(key, value)", [SLOT, token])
            enter_investigation(page, local_game)
            page.locator(f"body[data-room={room}]").wait_for()
            is_3d = webgl and room in BUILT_ROOMS
            if is_3d:
                page.locator(".eye-level-room canvas").wait_for(timeout=15000)
                page.keyboard.down("Space")
                page.wait_for_function(
                    """() => [...document.querySelectorAll('.hotspot:not(.stage-edge) .hotspot-label')]
                        .every(label => label.matches(':popover-open') && label.style.left)"""
                )
            elif room in BUILT_ROOMS:
                page.locator("#room-image").wait_for()

            controls = page.locator("button.hotspot")
            view = game.view()
            assert controls.count() == len(view["objects"]) + len(view["exits"]), room
            problems = controls.evaluate_all("""buttons => {
                const stage = document.querySelector('.scene').getBoundingClientRect();
                const failures = [];
                const labels = [...document.querySelectorAll('.hotspot-label:popover-open, .stage-pin-label:popover-open')]
                    .map(label => label.getBoundingClientRect());
                const drawn = element => element.getClientRects().length && getComputedStyle(element).visibility === 'visible';
                for (const button of buttons) {
                    const marker = button.querySelector('.symbol');
                    const label = button.querySelector('.hotspot-label');
                    for (const element of [marker, label]) {
                        if (element === label && !drawn(label)) continue;
                        const { left, top, right, bottom, width, height } = element.getBoundingClientRect();
                        const name = button.dataset.target + ' ' + element.className;
                        if (!drawn(element) || !width || !height || left < stage.left + 24 ||
                            right > stage.right - 24 || top < stage.top + 24 || bottom > stage.bottom - 24) {
                            failures.push([name, left, top, width, height]);
                        }
                        if (element === marker) {
                            if (Number(getComputedStyle(marker).opacity) === 0) failures.push([name, 'invisible']);
                            if (labels.some(label => left < label.right && right > label.left &&
                                                     top < label.bottom && bottom > label.top)) {
                                failures.push([name, 'covered by a label']);
                            }
                            const hit = document.elementFromPoint(left + width / 2, top + height / 2);
                            if (hit?.closest('.hotspot') !== button) failures.push([name, 'hit', hit?.outerHTML.slice(0, 200)]);
                        }
                    }
                }
                return failures;
            }""")
            failures.extend((room, lab_open, problem) for problem in problems)
            if is_3d:
                page.keyboard.up("Space")

            if room == "wet_lab":
                target = "wet_lab_viewing_panel"
            elif room == "dry_lab":
                target = "lab_internal_door" if lab_open else "wet_lab"
            else:
                continue
            button = page.locator(f"button.hotspot[data-target={target}]")
            label = button.locator(".hotspot-label").text_content()
            box = button.locator(".symbol").bounding_box()
            page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.locator("#observation").wait_for()
            page.locator("body[data-mode=ready]").wait_for()
            assert page.locator("#caption-subject").inner_text().casefold() == label.casefold()

    assert not failures, failures


def test_ship_map_traversal_and_dialog(webgl_browser, local_game, playwright):
    with webgl_browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce") as page:
        errors = capture_errors(page)
        external = capture_external_requests(page, local_game)
        enter_investigation(page, local_game)
        move(page, "crew_quarters")
        move(page, "main_corridor")

        # Corridors render as first-person 3D WebGL rooms (never the cutaway profile map).
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)
        assert not page.locator(".scene.traversal-map-room").count()
        assert page.locator("#hotspots button.hotspot").count() == 8
        assert page.locator(".stage-edge[data-target=crew_quarters]").count() == 1

        move(page, "mess_hall")
        page.locator(".eye-level-room canvas").wait_for(timeout=15000)

        page.locator("#ship-map-open").click()
        dialog = page.locator("#ship-map-dialog")
        playwright.expect(dialog).to_be_visible()
        dialog_img = dialog.locator(".ship-map-img")
        playwright.expect(dialog_img).to_be_visible()
        assert dialog_img.evaluate("img => img.complete && img.naturalWidth > 0")
        assert dialog.locator(".ship-map-station").count() == 6
        playwright.expect(dialog.locator(".ship-map-current")).to_contain_text("Mess Hall")

        page.keyboard.press("Escape")
        playwright.expect(dialog).to_be_hidden()

        page.keyboard.press("m")
        playwright.expect(dialog).to_be_visible()
        page.keyboard.press("Escape")
        playwright.expect(dialog).to_be_hidden()

        assert not errors
        assert not external
