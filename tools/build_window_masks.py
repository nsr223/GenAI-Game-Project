"""Generate glass masks with cached SAM 3: uv run python -m tools.build_window_masks."""
import argparse
import json
import os
from pathlib import Path

import httpx
import numpy as np
from dotenv import load_dotenv
from PIL import Image, ImageChops, ImageFilter

from tools.build_animation_masks import hint_box, segment_surface
from tools.build_room_3d import DEFAULT_ROOMS_CONFIG, ROOT, CachedSAM3, default_cache_dir, json_bytes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-dir", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--grow", type=int, default=2,
                        help="pixels to widen the glass mask outward before feathering (0 = raw SAM 3 edge)")
    args = parser.parse_args()
    if args.review_dir:
        args.review_dir.mkdir(parents=True, exist_ok=True)
    load_dotenv(ROOT / ".env")
    rooms = json.loads(DEFAULT_ROOMS_CONFIG.read_text())
    with httpx.Client(timeout=60) as client:
        sam = CachedSAM3(client, default_cache_dir(), os.environ.get("FAL_KEY"))
        for room, config in rooms.items():
            directory = DEFAULT_ROOMS_CONFIG.parent / room
            scene_path = directory / "scene.json"
            scene = json.loads(scene_path.read_text())
            if not (scene.get("windows") or scene.get("portholes")):
                continue
            image = Image.open(directory / scene["albedo"]).convert("RGB")
            glass = Image.new("L", image.size)
            for kind, phrases in (
                ("windows", ("window glass", "sea visible through window", "window pane")),
                ("portholes", ("porthole glass", "sea inside porthole", "round window glass")),
            ):
                specs = config.get(kind, [])
                if len(specs) != len(scene.get(kind, [])):
                    raise ValueError(f"{room}: {kind} entries differ in rooms.json and scene.json")
                for index, spec in enumerate(specs):
                    hint = hint_box(spec)
                    attempts = []
                    mask = segment_surface(sam, image, hint, phrases, attempts, request_limit=58)
                    print(room, kind, index, attempts, flush=True)
                    if mask is None:
                        raise RuntimeError(f"No glass mask for {room} {kind}[{index}]")
                    glass = ImageChops.lighter(glass, mask)
            if args.grow > 0:
                glass = glass.filter(ImageFilter.MaxFilter(2 * args.grow + 1))
            # Feather inside the segmentation, leaving the surrounding paint untouched.
            core = glass.filter(ImageFilter.MinFilter(3))
            feathered = Image.fromarray(np.asarray(glass) // 2 + np.ceil(np.asarray(core) / 2).astype(np.uint8))
            if args.review_dir:
                overlay = Image.composite(Image.new("RGB", image.size, "#00ff88"), image,
                                          glass.point(lambda p: p // 2))
                overlay.crop(tuple(v + delta for v, delta in zip(glass.getbbox(), (-15, -15, 15, 15)))).save(
                    args.review_dir / f"{room}.png"
                )
                glass.save(args.review_dir / f"{room}-raw.png")
            if args.apply:
                ref = {"src": "window_mask.png", "channel": 0}
                config["window_mask"] = scene["window_mask"] = ref
                feathered.save(directory / ref["src"], optimize=True)
                scene_path.write_bytes(json_bytes(scene))
        print(f"{sam.api_calls} uncached requests", flush=True)
    if args.apply:
        DEFAULT_ROOMS_CONFIG.write_bytes(json_bytes(rooms))


if __name__ == "__main__":
    main()
