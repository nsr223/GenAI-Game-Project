"""Build a SHARP-baked 3D mesh room directory (albedo.webp, depth.png, fallback.webp, scene.json) from one master painting.

Run:
    uv run python -m tools.build_room_3d <room_id> <master_image>
"""
from __future__ import annotations

import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory

from dotenv import load_dotenv
import httpx
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ROOMS_DIR = ROOT / "frontend/static/rooms"
DEFAULT_ROOMS_CONFIG = ROOMS_DIR / "rooms.json"
DEFAULT_SHARP_BIN = Path("/tmp/sharp-exp/.venv/bin/sharp")
DEFAULT_SHARP_PYTHON = Path("/tmp/sharp-exp/.venv/bin/python")
SAM_URL = "https://fal.run/fal-ai/sam-3/image"
WIDTH, HEIGHT = 2048, 960
SIZE = (WIDTH, HEIGHT)
DEPTH_WIDTH, DEPTH_HEIGHT = 1024, 480
DEFAULT_FOCAL_PX = 1568.3014


def json_bytes(value: object) -> bytes:
    """Serialize JSON deterministically for hashing and file output."""
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()


def compact_json_bytes(value: object) -> bytes:
    """Serialize compact JSON deterministically for cache keys."""
    return (json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n").encode()


def image_bytes(image: Image.Image, fmt: str = "PNG", **options: object) -> bytes:
    """Encode a PIL image to bytes in memory."""
    buf = BytesIO()
    image.save(buf, fmt, **options)
    return buf.getvalue()


def default_cache_dir() -> Path:
    """Return the XDG cache directory for 3D room builds."""
    base = Path(os.getenv("XDG_CACHE_HOME") or Path.home() / ".cache")
    return base / "beneath-the-surface/build-room-3d"


class CachedSAM3:
    """Cached SAM 3 segmentation client with zero network calls on cache hits."""

    def __init__(self, client: httpx.Client | None, cache_dir: Path, fal_key: str | None = None):
        self.client = client
        self.cache_dir = cache_dir / "sam"
        self.fal_key = fal_key
        self.api_calls = 0

    def segment(self, jpeg_bytes: bytes, phrase: str, *, size=SIZE, box=None) -> list[tuple[int, float | None, np.ndarray]]:
        """Return list of (instance_index, score, bool_mask[H, W]) for a phrase."""
        params = {
            "prompt": phrase,
            "apply_mask": False,
            "sync_mode": True,
            "output_format": "png",
            "return_multiple_masks": True,
            "max_masks": 6,
            "include_scores": True,
            "include_boxes": True,
        }
        if box is not None:
            params.pop("prompt")
            params["box_prompts"] = [dict(zip(("x_min", "y_min", "x_max", "y_max"), box))]
        identity = [SAM_URL, params, [sha256(jpeg_bytes).hexdigest()]]
        cache_path = self.cache_dir / (sha256(compact_json_bytes(identity)).hexdigest() + ".json")

        if cache_path.is_file():
            answer = json.loads(cache_path.read_bytes())
        else:
            key = (self.fal_key or "").strip()
            if not key:
                raise RuntimeError(f"Missing FAL_KEY for uncached SAM 3 phrase {phrase!r}")
            if self.client is None:
                raise RuntimeError(f"No HTTP client available for uncached SAM 3 phrase {phrase!r}")
            payload = {**params, "image_url": "data:image/jpeg;base64," + base64.b64encode(jpeg_bytes).decode()}
            self.api_calls += 1
            resp = self.client.post(SAM_URL, json=payload, headers={"Authorization": f"Key {key}"})
            if resp.is_error:
                raise ValueError(f"SAM 3 for {phrase!r} failed with HTTP {resp.status_code}")
            response = resp.json()
            downloads = {}
            for item in response.get("masks", []):
                url = item["url"]
                if not url.startswith("data:"):
                    self.api_calls += 1
                    dl = self.client.get(url)
                    if dl.is_error:
                        raise ValueError(f"SAM 3 mask download failed with HTTP {dl.status_code}")
                    downloads[url] = base64.b64encode(dl.content).decode()
            answer = {"response": response, "downloads": downloads}
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=self.cache_dir, delete=False) as tmp:
                tmp.write(compact_json_bytes(answer))
            Path(tmp.name).replace(cache_path)

        response = answer["response"]
        scores = response.get("scores") or [item.get("score") for item in (response.get("metadata") or [])]
        results = []
        for idx, item in enumerate(response.get("masks", [])):
            url = item["url"]
            encoded = url.split(",", 1)[1] if url.startswith("data:") else answer["downloads"][url]
            with Image.open(BytesIO(base64.b64decode(encoded))) as mask_im:
                mask = np.asarray(mask_im.convert("L").resize(size, Image.Resampling.NEAREST)) >= 128
            results.append((idx, scores[idx] if idx < len(scores) else None, mask))
        return results


def read_sharp_ply(ply_path: Path) -> tuple[np.ndarray, np.ndarray, float]:
    """Read Three.js-space Gaussian positions, sigmoid opacities, and focal_px from a SHARP PLY."""
    header_lines: list[str] = []
    with ply_path.open("rb") as handle:
        while True:
            raw = handle.readline()
            if not raw:
                raise ValueError(f"Invalid PLY header in {ply_path}")
            line = raw.decode("ascii", errors="replace").strip()
            header_lines.append(line)
            if line == "end_header":
                break
        counts: dict[str, int] = {}
        for line in header_lines:
            parts = line.split()
            if len(parts) == 3 and parts[0] == "element":
                counts[parts[1]] = int(parts[2])
        n_verts = counts.get("vertex", 0)
        if n_verts <= 0:
            raise ValueError(f"No vertices in {ply_path}")
        verts = np.fromfile(handle, dtype=np.float32, count=n_verts * 14).reshape(-1, 14)
        focal_px = DEFAULT_FOCAL_PX
        if counts.get("extrinsic") == 16 and counts.get("intrinsic") == 9:
            np.fromfile(handle, dtype=np.float32, count=16)
            intrinsic = np.fromfile(handle, dtype=np.float32, count=9).reshape(3, 3)
            if np.isfinite(intrinsic[0, 0]) and intrinsic[0, 0] > 1.0:
                focal_px = float(intrinsic[0, 0])

    # OpenCV (+X right, +Y down, +Z forward) -> Three.js (+X right, +Y up, -Z forward)
    pos_three = np.column_stack((verts[:, 0], -verts[:, 1], -verts[:, 2])).astype(np.float32)
    opacities = 1.0 / (1.0 + np.exp(-np.clip(verts[:, 6], -30.0, 30.0)))
    return pos_three, opacities, focal_px


def run_sharp_or_cache(
    master_png: bytes,
    cache_dir: Path,
    *,
    sharp_bin: Path = DEFAULT_SHARP_BIN,
    ply_override: Path | None = None,
    skip_sharp: bool = False,
) -> Path:
    """Return cached or freshly inferred SHARP PLY path (never stored in frontend/static)."""
    if ply_override is not None:
        if not ply_override.is_file():
            raise FileNotFoundError(f"PLY override not found: {ply_override}")
        return ply_override

    img_hash = sha256(master_png).hexdigest()
    sharp_cache = cache_dir / "sharp"
    cached_ply = sharp_cache / f"{img_hash}.ply"
    if cached_ply.is_file():
        return cached_ply

    if skip_sharp:
        raise FileNotFoundError(f"--skip-sharp specified, but no cached PLY at {cached_ply}")
    if not sharp_bin.is_file():
        raise FileNotFoundError(f"SHARP binary not found at {sharp_bin}")

    sharp_cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="sharp_build_") as tmp:
        tmp_path = Path(tmp)
        in_dir = tmp_path / "in"
        out_dir = tmp_path / "out"
        in_dir.mkdir()
        out_dir.mkdir()
        (in_dir / "frame.png").write_bytes(master_png)
        subprocess.run(
            [str(sharp_bin), "predict", "-i", str(in_dir), "-o", str(out_dir)],
            check=True,
        )
        produced = sorted(out_dir.glob("*.ply"))
        if not produced:
            raise RuntimeError("SHARP completed without producing a .ply file")
        with NamedTemporaryFile(dir=sharp_cache, delete=False) as pending:
            pending.write(produced[0].read_bytes())
        Path(pending.name).replace(cached_ply)
    return cached_ply


def bake_depth_map(
    pos_three: np.ndarray,
    opacities: np.ndarray,
    focal_px: float,
    out_w: int = DEPTH_WIDTH,
    out_h: int = DEPTH_HEIGHT,
) -> tuple[bytes, float, float]:
    """Project SHARP Gaussians into a smoothed 16-bit inverse-depth PNG and return (png_bytes, z_min, z_max)."""
    z_cv = -pos_three[:, 2]
    active = (opacities > 0.25) & (z_cv > 0.2)
    if not active.any():
        active = z_cv > 0.2
    act_pos = pos_three[active]
    act_z = z_cv[active]

    sx = out_w / WIDTH
    sy = out_h / HEIGHT
    u_px = np.rint((WIDTH * 0.5 + (act_pos[:, 0] / act_z) * focal_px) * sx).astype(np.int32)
    v_px = np.rint((HEIGHT * 0.5 - (act_pos[:, 1] / act_z) * focal_px) * sy).astype(np.int32)
    in_bounds = (u_px >= 0) & (u_px < out_w) & (v_px >= 0) & (v_px < out_h)
    u_px = u_px[in_bounds]
    v_px = v_px[in_bounds]
    act_z = act_z[in_bounds]

    depth = np.full((out_h, out_w), np.inf, dtype=np.float32)
    if len(act_z):
        np.minimum.at(depth, (v_px, u_px), act_z)
    else:
        depth.fill(3.0)

    # Fill unprojected holes via nearest-valid 8-neighbor dilation.
    invalid = ~np.isfinite(depth)
    while invalid.any():
        filled = depth.copy()
        padded = np.pad(depth, 1, mode="constant", constant_values=np.inf)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            nbr = padded[1 + dy : 1 + dy + out_h, 1 + dx : 1 + dx + out_w]
            filled = np.minimum(filled, nbr)
        if np.array_equal(filled, depth):
            break
        depth = filled
        invalid = ~np.isfinite(depth)
    depth = np.where(np.isfinite(depth), depth, 3.0)

    # 3x3 median filter removes isolated single-pixel depth spikes.
    padded_med = np.pad(depth, 1, mode="edge")
    med_stack = np.stack(
        [
            padded_med[1 + dy : 1 + dy + out_h, 1 + dx : 1 + dx + out_w]
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
        ],
        axis=0,
    )
    depth = np.median(med_stack, axis=0).astype(np.float32)

    # Light 5x5 bilateral pass in inverse-depth space for smooth normals with crisp edges.
    inv_d = 1.0 / np.maximum(depth, 0.2)
    inv_min = float(inv_d.min())
    inv_max = float(inv_d.max())
    inv_span = max(inv_max - inv_min, 1e-4)
    u_f = ((inv_d - inv_min) / inv_span).astype(np.float32)
    pad_u = np.pad(u_f, 2, mode="edge")
    num = np.zeros_like(u_f)
    den = np.zeros_like(u_f)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            ws = float(np.exp(-(dx * dx + dy * dy) / (2.0 * 1.5 * 1.5)))
            nbr = pad_u[2 + dy : 2 + dy + out_h, 2 + dx : 2 + dx + out_w]
            diff = nbr - u_f
            wr = np.exp(-(diff * diff) / (2.0 * 0.045 * 0.045))
            w = ws * wr
            num += w * nbr
            den += w
    u_smooth = np.clip(num / np.maximum(den, 1e-6), 0.0, 1.0)
    inv_d = inv_min + u_smooth * inv_span
    depth = 1.0 / np.maximum(inv_d, 1e-4)

    z_min = max(0.2, float(depth.min()))
    z_max = max(z_min + 1e-3, float(depth.max()))
    inv_z_min = 1.0 / z_min
    inv_z_max = 1.0 / z_max
    u_norm = (1.0 / depth - inv_z_max) / (inv_z_min - inv_z_max)
    u16 = np.rint(np.clip(u_norm, 0.0, 1.0) * 65535.0).astype(np.uint16)
    png_bytes = image_bytes(Image.fromarray(u16), "PNG", optimize=True)
    return png_bytes, z_min, z_max


def largest_contour(mask: np.ndarray) -> list[tuple[int, int]]:
    """Trace the longest exterior pixel boundary of a boolean mask."""
    closed = np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(11))) >= 128
    edges: dict[tuple[int, int], list[tuple[int, int]]] = {}
    padded = np.pad(closed, 1)
    h, w = closed.shape
    for dx, dy, start, end in (
        (0, -1, (0, 0), (1, 0)),
        (1, 0, (1, 0), (1, 1)),
        (0, 1, (1, 1), (0, 1)),
        (-1, 0, (0, 1), (0, 0)),
    ):
        adj = padded[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + w]
        for y, x in np.argwhere(closed & ~adj).tolist():
            a, b = (x + start[0], y + start[1]), (x + end[0], y + end[1])
            edges.setdefault(a, []).append(b)
    paths: list[list[tuple[int, int]]] = []
    while edges:
        start = point = next(iter(edges))
        following = edges[point][0]
        path = [start]
        while True:
            edges[point].remove(following)
            if not edges[point]:
                del edges[point]
            if following == start:
                break
            dx, dy = following[0] - point[0], following[1] - point[1]
            point = following
            turn = (point[0] - dy, point[1] + dx)
            following = turn if turn in edges[point] else edges[point][0]
            if following != (point[0] + dx, point[1] + dy):
                path.append(point)
        paths.append(path)
    if not paths:
        return []
    return max(paths, key=lambda p: abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]))))


def rdp_closed(points: list[tuple[int, int]], epsilon: float = 5.0) -> list[list[int]]:
    """Simplify a closed 2D polygon using Ramer-Douglas-Peucker."""
    if len(points) <= 4:
        return [[int(x), int(y)] for x, y in points]

    arr = np.asarray(points, dtype=np.float64)
    # Split at the pair of points farthest from point[0]
    dists = np.linalg.norm(arr - arr[0], axis=1)
    split = int(np.argmax(dists))

    def simplify_open(seq: np.ndarray) -> np.ndarray:
        if len(seq) <= 2:
            return seq
        a, b = seq[0], seq[-1]
        ab = b - a
        norm = np.linalg.norm(ab)
        if norm < 1e-6:
            d = np.linalg.norm(seq - a, axis=1)
        else:
            d = np.abs(ab[0] * (a[1] - seq[:, 1]) - (a[0] - seq[:, 0]) * ab[1]) / norm
        idx = int(np.argmax(d))
        if d[idx] > epsilon:
            left = simplify_open(seq[: idx + 1])
            right = simplify_open(seq[idx:])
            return np.vstack((left[:-1], right))
        return np.vstack((a, b))

    first = simplify_open(arr[: split + 1])
    second = simplify_open(np.vstack((arr[split:], arr[0:1])))
    merged = np.vstack((first[:-1], second[:-1]))
    return [[int(round(x)), int(round(y))] for x, y in merged]


def interior_marker(mask: np.ndarray) -> tuple[float, float]:
    """Find a reliable visual center strictly inside the boolean mask."""
    # Erode progressively so the marker sits away from thin rims/corners.
    cur = mask.copy()
    im = Image.fromarray(cur.astype(np.uint8) * 255)
    for _ in range(6):
        eroded = np.asarray(im.filter(ImageFilter.MinFilter(9))) >= 128
        if eroded.sum() < 50:
            break
        cur = eroded
        im = Image.fromarray(cur.astype(np.uint8) * 255)
    ys, xs = np.where(cur)
    cx, cy = float(xs.mean()), float(ys.mean())
    best = int(np.argmin((xs - cx) ** 2 + (ys - cy) ** 2))
    return float(xs[best]) + 0.5, float(ys[best]) + 0.5


def build_hotspots(
    room_cfg: dict,
    master_rgb: Image.Image,
    sam: CachedSAM3,
    pos_three: np.ndarray,
    opacities: np.ndarray,
    focal_px: float,
) -> dict[str, dict]:
    """Segment objects via SAM 3 and sample median 3D anchor/depth from SHARP Gaussians."""
    objects_cfg: dict[str, dict] = room_cfg["objects"]
    phrases: dict[str, list[str]] = {}
    hint_slices: dict[str, tuple[slice, slice]] = {}
    masks: dict[str, np.ndarray] = {}

    for obj_id, spec in objects_cfg.items():
        masks[obj_id] = np.zeros((HEIGHT, WIDTH), dtype=bool)
        x0, y0, x1, y1 = spec["hint_box"]
        px0 = max(0, min(WIDTH, int(round(x0 * WIDTH))))
        px1 = max(px0 + 1, min(WIDTH, int(round(x1 * WIDTH))))
        py0 = max(0, min(HEIGHT, int(round(y0 * HEIGHT))))
        py1 = max(py0 + 1, min(HEIGHT, int(round(y1 * HEIGHT))))
        hint_slices[obj_id] = (slice(py0, py1), slice(px0, px1))
        for phrase in spec["phrases"]:
            phrases.setdefault(phrase, []).append(obj_id)

    jpeg = image_bytes(master_rgb, "JPEG", quality=92)
    matched_any: dict[str, bool] = {obj_id: False for obj_id in objects_cfg}
    for phrase, candidates in phrases.items():
        instances = sam.segment(jpeg, phrase)
        for _, _, mask in instances:
            overlaps = [int(np.count_nonzero(mask[hint_slices[cid]])) for cid in candidates]
            best_idx = int(np.argmax(overlaps))
            best_count = overlaps[best_idx]
            total = max(1, int(mask.sum()))
            if best_count == 0 or best_count / total < 0.15:
                continue
            cid = candidates[best_idx]
            masks[cid] |= mask
            matched_any[cid] = True

    missing = [cid for cid, ok in matched_any.items() if not ok]
    if missing:
        raise ValueError(f"No SAM 3 mask matched hint_box for: {', '.join(missing)}")

    # Project active SHARP Gaussians to 2048x960 pixels (note Three.js y_t is +up, image v is +down).
    z_cv = -pos_three[:, 2]
    active = (opacities > 0.15) & (z_cv > 0.1)
    act_pos = pos_three[active]
    act_z_cv = z_cv[active]
    u_px = np.rint(WIDTH * 0.5 + (act_pos[:, 0] / act_z_cv) * focal_px).astype(np.int32)
    v_px = np.rint(HEIGHT * 0.5 - (act_pos[:, 1] / act_z_cv) * focal_px).astype(np.int32)
    in_bounds = (u_px >= 0) & (u_px < WIDTH) & (v_px >= 0) & (v_px < HEIGHT)
    act_pos = act_pos[in_bounds]
    u_px = u_px[in_bounds]
    v_px = v_px[in_bounds]

    hotspots: dict[str, dict] = {}
    for obj_id in objects_cfg:
        mask = masks[obj_id]
        ys, xs = np.where(mask)
        box = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
        poly = rdp_closed(largest_contour(mask), epsilon=5.0)
        if len(poly) < 3:
            poly = [[box[0], box[1]], [box[2], box[1]], [box[2], box[3]], [box[0], box[3]]]
        mx, my = interior_marker(mask)

        inside = mask[v_px, u_px]
        if inside.any():
            depth_z = float(np.median(act_pos[inside, 2]))
        else:
            depth_z = float(np.median(act_pos[:, 2]))

        ax = (mx - WIDTH * 0.5) / focal_px * (-depth_z)
        ay = -(my - HEIGHT * 0.5) / focal_px * (-depth_z)
        hotspots[obj_id] = {
            "anchor": [round(ax, 4), round(ay, 4), round(depth_z, 4)],
            "depth_z": round(depth_z, 4),
            "box": box,
            "polygon": poly,
        }
    return hotspots


def build_portholes(
    porthole_specs: list[dict],
    pos_three: np.ndarray,
    opacities: np.ndarray,
    focal_px: float,
) -> list[dict]:
    """Lift 2D porthole specs to 3D {x, y, z, radius, beam_dir, range} using SHARP rim depth."""
    if not porthole_specs:
        return []
    z_cv = -pos_three[:, 2]
    active = (opacities > 0.15) & (z_cv > 0.1)
    act_pos = pos_three[active]
    act_z_cv = z_cv[active]
    u_px = WIDTH * 0.5 + (act_pos[:, 0] / act_z_cv) * focal_px
    v_px = HEIGHT * 0.5 - (act_pos[:, 1] / act_z_cv) * focal_px

    out: list[dict] = []
    for spec in porthole_specs:
        beam_raw = np.asarray(spec.get("beam_dir", [0.0, -0.2, 0.98]), dtype=np.float64)
        beam_norm = float(np.linalg.norm(beam_raw))
        beam_dir = [round(float(c), 4) for c in (beam_raw / (beam_norm if beam_norm > 1e-6 else 1.0))]
        if "px" in spec and "radius_px" in spec:
            cx, cy = spec["px"]
            r_px = float(spec["radius_px"])
            dist = np.hypot(u_px - cx, v_px - cy)
            rim = (dist >= r_px * 0.96) & (dist <= r_px * 1.18)
            z_rim = float(np.median(act_pos[rim, 2])) if rim.any() else float(np.median(act_pos[:, 2]))
            px_3d = (cx - WIDTH * 0.5) / focal_px * (-z_rim)
            py_3d = -(cy - HEIGHT * 0.5) / focal_px * (-z_rim)
            r_3d = r_px / focal_px * (-z_rim)
            out.append({
                "x": round(px_3d, 4),
                "y": round(py_3d, 4),
                "z": round(z_rim, 4),
                "radius": round(r_3d, 4),
                "beam_dir": beam_dir,
                "range": float(spec.get("range", 5.0)),
            })
        else:
            out.append({
                "x": float(spec["x"]),
                "y": float(spec["y"]),
                "z": float(spec["z"]),
                "radius": float(spec["radius"]),
                "beam_dir": beam_dir,
                "range": float(spec.get("range", 5.0)),
            })
    return out


def _project_depth_samples(pos_three, opacities, focal_px):
    """Return finite, visible Gaussian positions and their original-image pixels."""
    valid = np.isfinite(pos_three).all(axis=1) & (pos_three[:, 2] < -0.1)
    active = valid & (opacities > 0.15)
    points = pos_three[active if active.any() else valid]
    if not len(points):
        raise ValueError("No valid SHARP depth samples")
    pixels = points[:, :2] / -points[:, 2, None] * [focal_px, -focal_px] + [WIDTH / 2, HEIGHT / 2]
    return points, pixels


def _lift(pixel, z, focal_px):
    u, v = pixel
    return [round((u - WIDTH / 2) * -z / focal_px, 4),
            round(-(v - HEIGHT / 2) * -z / focal_px, 4), round(z, 4)]


def _region_depth(points, mask):
    return float(np.median(points[mask, 2] if mask.any() else points[:, 2]))


def _quad_masks(pixels, quad):
    """Convex containment and an 18px band on both sides of each finite edge."""
    corners = np.asarray(quad, dtype=float)
    if corners.shape != (4, 2) or not np.isfinite(corners).all():
        raise ValueError("quad_px must contain four finite pixel pairs")
    signs, distances = [], []
    for a, b in zip(corners, np.roll(corners, -1, axis=0)):
        edge = b - a
        length2 = float(edge @ edge)
        if length2 < 1e-8:
            raise ValueError("quad_px edges must have positive length")
        rel = pixels - a
        signs.append(edge[0] * rel[:, 1] - edge[1] * rel[:, 0])
        nearest = a + np.clip(rel @ edge / length2, 0, 1)[:, None] * edge
        distances.append(np.linalg.norm(pixels - nearest, axis=1))
    signs = np.asarray(signs)
    return (np.all(signs >= 0, axis=0) | np.all(signs <= 0, axis=0),
            np.min(distances, axis=0) <= 18)


def build_lights(light_specs, pos_three, opacities, focal_px):
    """Lift painted fixture centers; explicit legacy positions remain supported."""
    if not light_specs:
        return []
    points, pixels = _project_depth_samples(pos_three, opacities, focal_px)
    result = []
    for spec in light_specs:
        light = {key: value for key, value in spec.items() if key not in ("px", "z_offset")}
        light["intensity"] = float(spec.get("intensity", 1.0))
        if "px" in spec:
            z = _region_depth(points, np.linalg.norm(pixels - spec["px"], axis=1) <= 20)
            z = min(-0.3001, z + float(spec.get("z_offset", 0.08)))
            # Unproject at the nudged depth to keep the bulb on its painted pixel.
            light["pos"] = _lift(spec["px"], z, focal_px)
        result.append(light)
    return result


def build_windows(window_specs, pos_three, opacities, focal_px):
    """Lift convex storm panes at their rim depth, preserving exact image masks."""
    if not window_specs:
        return []
    points, pixels = _project_depth_samples(pos_three, opacities, focal_px)
    result = []
    for spec in window_specs:
        _, rim = _quad_masks(pixels, spec["quad_px"])
        z = _region_depth(points, rim)
        quad = [_lift(p, z, focal_px) for p in spec["quad_px"]]
        xyz = np.asarray(quad)
        beam = np.asarray(spec.get("beam_dir", [0, -0.2, 0.98]), dtype=float)
        if np.linalg.norm(beam) < 1e-8:
            raise ValueError("Window beam_dir must be nonzero")
        result.append({
            "quad": quad,
            "quad_uv": [[round(u / WIDTH, 7), round(1 - v / HEIGHT, 7)] for u, v in spec["quad_px"]],
            "center": np.round(xyz.mean(axis=0), 4).tolist(),
            "size": np.round(np.ptp(xyz[:, :2], axis=0), 4).tolist(),
            "beam_dir": np.round(beam / np.linalg.norm(beam), 4).tolist(),
            "range": float(spec.get("range", 5.5)),
        })
    return result


def build_animations(animation_specs, pos_three, opacities, focal_px):
    """Lift inexpensive shader overlays into the same camera space as the room."""
    if not animation_specs:
        return []
    points, pixels = _project_depth_samples(pos_three, opacities, focal_px)
    result = []
    for spec in animation_specs:
        if spec["type"] not in {
            "radar_sweep", "weather_pulse", "screen_flicker", "status_led",
            "water_ripple", "steam_wisp", "dust_motes", "diagnostic_trace",
        }:
            raise ValueError(f"Unknown animation type: {spec['type']}")
        item = {"type": spec["type"], "speed": float(spec.get("speed", 1.0)),
                "opacity": float(spec.get("opacity", 0.55))}
        z_offset = float(spec.get("z_offset", 0.015))
        if "color" in spec:
            item["color"] = spec["color"]
        if "quad_px" in spec:
            inside, _ = _quad_masks(pixels, spec["quad_px"])
            z = min(-0.3001, _region_depth(points, inside) + z_offset)
            item["quad"] = [_lift(p, z, focal_px) for p in spec["quad_px"]]
        else:
            nearby = np.linalg.norm(pixels - spec["px"], axis=1) <= 16
            z = min(-0.3001, _region_depth(points, nearby) + z_offset)
            item["pos"] = _lift(spec["px"], z, focal_px)
            item["radius"] = round(float(spec["radius_px"]) * -z / focal_px, 4)
        if "mask" in spec:
            item["mask"] = spec["mask"]
        result.append(item)
    return result


def build_room_3d(
    room_id: str,
    master_path: Path,
    *,
    rooms_config: Path = DEFAULT_ROOMS_CONFIG,
    output_dir: Path | None = None,
    cache_dir: Path | None = None,
    sharp_bin: Path = DEFAULT_SHARP_BIN,
    ply_override: Path | None = None,
    skip_sharp: bool = False,
    sam_client: httpx.Client | None = None,
    fal_key: str | None = None,
) -> dict:
    """Build albedo.webp, depth.png, fallback.webp, and scene.json for one room."""
    rooms = json.loads(rooms_config.read_bytes())
    if room_id not in rooms:
        raise ValueError(f"Unknown room {room_id!r} (not found in {rooms_config})")
    room_cfg = rooms[room_id]

    with Image.open(master_path) as raw_im:
        if raw_im.size != SIZE:
            raise ValueError(f"Master image must be {WIDTH}x{HEIGHT}, got {raw_im.size}")
        master_rgb = raw_im.convert("RGB")

    cache = cache_dir or default_cache_dir()
    out_dir = output_dir or (ROOMS_DIR / room_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    master_png = image_bytes(master_rgb, "PNG")
    ply_path = run_sharp_or_cache(
        master_png, cache, sharp_bin=sharp_bin, ply_override=ply_override, skip_sharp=skip_sharp
    )
    pos_three, opacities, focal_px = read_sharp_ply(ply_path)

    depth_bytes, z_min, z_max = bake_depth_map(pos_three, opacities, focal_px)
    depth_path = out_dir / "depth.png"
    if not depth_path.is_file() or depth_path.read_bytes() != depth_bytes:
        depth_path.write_bytes(depth_bytes)

    albedo_path = out_dir / "albedo.webp"
    albedo_bytes = image_bytes(master_rgb, "WEBP", quality=92, method=6)
    if not albedo_path.is_file() or albedo_path.read_bytes() != albedo_bytes:
        albedo_path.write_bytes(albedo_bytes)

    fallback_path = out_dir / "fallback.webp"
    fallback_bytes = image_bytes(master_rgb, "WEBP", quality=90, method=6)
    if not fallback_path.is_file() or fallback_path.read_bytes() != fallback_bytes:
        fallback_path.write_bytes(fallback_bytes)

    if sam_client is not None:
        sam = CachedSAM3(sam_client, cache, fal_key=fal_key)
        hotspots = build_hotspots(room_cfg, master_rgb, sam, pos_three, opacities, focal_px)
    else:
        with httpx.Client(timeout=180) as client:
            sam = CachedSAM3(client, cache, fal_key=fal_key)
            hotspots = build_hotspots(room_cfg, master_rgb, sam, pos_three, opacities, focal_px)

    active_z = pos_three[opacities > 0.15, 2]
    target_z = round(float(np.median(active_z if len(active_z) else pos_three[:, 2])), 4)
    portholes = build_portholes(room_cfg.get("portholes", []), pos_three, opacities, focal_px)

    scene_doc: dict[str, object] = {
        "version": 2,
        "albedo": "albedo.webp",
        "depth": "depth.png",
        "z_min": round(z_min, 4),
        "z_max": round(z_max, 4),
        "fallback": "fallback.webp",
        "size": [WIDTH, HEIGHT],
        "focal_px": round(focal_px, 4),
        "target_z": target_z,
        "lights": build_lights(room_cfg.get("lights", []), pos_three, opacities, focal_px),
        "portholes": portholes,
        "windows": build_windows(room_cfg.get("windows", []), pos_three, opacities, focal_px),
        "animations": build_animations(room_cfg.get("animations", []), pos_three, opacities, focal_px),
        "hotspots": hotspots,
        "people": room_cfg.get("people", {}),
    }

    if "window_mask" in room_cfg:
        scene_doc["window_mask"] = room_cfg["window_mask"]

    scene_path = out_dir / "scene.json"
    scene_bytes = json_bytes(scene_doc)
    if not scene_path.is_file() or scene_path.read_bytes() != scene_bytes:
        scene_path.write_bytes(scene_bytes)
    return scene_doc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("room_id", help="Room key in frontend/static/rooms/rooms.json")
    parser.add_argument("master_image", type=Path, help="Path to 2048x960 master painting")
    parser.add_argument("--skip-sharp", action="store_true", help="Reuse cached PLY without running SHARP")
    parser.add_argument("--ply", type=Path, help="Explicit SHARP .ply path (skips SHARP inference)")
    parser.add_argument("--rooms-config", type=Path, default=DEFAULT_ROOMS_CONFIG)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--cache-dir", type=Path)
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    fal_key = os.getenv("FAL_KEY", "").strip() or None
    scene_doc = build_room_3d(
        args.room_id,
        args.master_image,
        rooms_config=args.rooms_config,
        output_dir=args.output_dir,
        cache_dir=args.cache_dir,
        ply_override=args.ply,
        skip_sharp=args.skip_sharp,
        fal_key=fal_key,
    )
    out_dir = args.output_dir or (ROOMS_DIR / args.room_id)
    albedo_kb = (out_dir / "albedo.webp").stat().st_size / 1024
    depth_kb = (out_dir / "depth.png").stat().st_size / 1024
    print(
        f"Built {args.room_id}: {out_dir / 'scene.json'} "
        f"(albedo={albedo_kb:.1f} KB, depth={depth_kb:.1f} KB, "
        f"z=[{scene_doc['z_min']}, {scene_doc['z_max']}], target_z={scene_doc['target_z']})"
    )
    for obj_id, spot in scene_doc["hotspots"].items():
        print(f"  {obj_id}: anchor={spot['anchor']}, box={spot['box']}, poly={len(spot['polygon'])} pts")


if __name__ == "__main__":
    main()
