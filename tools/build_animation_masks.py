"""Generate packed room animation masks from the actual albedo with cached SAM 3.

Run with uv run python -m tools.build_animation_masks. Use --review-dir to save
overlays for checking the model's boundaries before writing with --apply.
"""
import argparse
import json
import os
from pathlib import Path

import httpx
import numpy as np
from dotenv import load_dotenv
from PIL import Image, ImageFilter

from tools.build_room_3d import (
    DEFAULT_ROOMS_CONFIG, ROOT, CachedSAM3, default_cache_dir, image_bytes, json_bytes,
)

# Entries group effects on the same painted surface. The first slot supplies the
# search hint. A separate packed channel is written for each animation slot.
SURFACES = {
    "bridge": [
        ((0,), ("radar screen glass", "green radar display", "screen")),
        ((1,), ("blue weather display screen", "blue monitor screen", "screen")),
    ],
    "wet_lab": [
        ((0,), ("water inside glass tank", "water surface in aquarium", "aquarium glass")),
        ((1,), ("water inside glass tank", "water surface in aquarium", "aquarium glass")),
        ((3,), ("monitor screen glass", "black display screen", "screen")),
    ],
    "medical_bay": [
        ((0, 1), ("terminal screen glass", "black display screen", "screen")),
    ],
    "editing_room": [
        ((0, 2), ("laptop screen glass", "active laptop display", "screen")),
    ],
    "engineering_workshop": [
        ((0, 1), ("terminal screen glass", "black display screen", "screen")),
    ],
    "dry_lab": [
        ((0,), ("blue display screen", "monitor screen glass", "screen")),
        ((1, 3), ("blue display screen", "monitor screen glass", "screen")),
        ((2,), ("computer screen glass", "active display", "screen")),
    ],
}


def hint_box(spec):
    if "quad_px" in spec:
        x, y = zip(*spec["quad_px"])
        return min(x), min(y), max(x), max(y)
    x, y = spec["px"]
    r = spec["radius_px"]
    return x - r, y - r, x + r, y + r


def segment_surface(sam, image, hint, phrases, attempts, *, request_limit=96):
    left, top, right, bottom = hint
    margin = max(30, round(max(right - left, bottom - top) * 0.45))
    x0, y0 = max(0, left - margin), max(0, top - margin)
    crop = image.crop((x0, y0, min(image.width, right + margin), min(image.height, bottom + margin)))
    # Upscale small painted surfaces to give the model more detail at inference resolution.
    scale = 2
    source = crop.resize((crop.width * scale, crop.height * scale), Image.Resampling.BICUBIC)
    jpeg = image_bytes(source, "JPEG", quality=96, subsampling=0)
    box = tuple((v - o) * scale for v, o in zip(hint, (x0, y0, x0, y0)))
    a, b, c, d = box
    area = (d - b) * (c - a)
    for phrase in (*phrases, None):
        if sam.api_calls >= request_limit:
            raise RuntimeError(f"SAM 3 request limit reached ({request_limit})")
        candidates = sam.segment(jpeg, phrase or "", size=source.size, box=box if phrase is None else None)
        ranked = []
        for _, score, mask in candidates:
            overlap = mask[b:d, a:c].sum()
            union = area + mask.sum() - overlap
            if overlap:
                ranked.append((float(overlap / union), score, mask))
        label = f'“{phrase}”' if phrase else f"box {hint}"
        scores = [score for _, score, _ in candidates]
        if ranked:
            agreement, score, mask = max(ranked, key=lambda item: item[0])
            if agreement >= 0.32:
                attempts.append((label, scores, "selected", score))
                small = Image.fromarray(mask).resize(crop.size, Image.Resampling.NEAREST).convert("L")
                full = Image.new("L", image.size)
                full.paste(small, (x0, y0))
                return full
        attempts.append((label, scores, "no matching mask"))
    return None


def feather(mask):
    # Three nested erosions give a 3 px feather entirely within the segmented shape.
    first = mask.filter(ImageFilter.MinFilter(3))
    second = first.filter(ImageFilter.MinFilter(3))
    third = second.filter(ImageFilter.MinFilter(3))
    return Image.fromarray(np.asarray(first) // 3 + np.asarray(second) // 3 + np.asarray(third) // 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-dir", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.review_dir:
        args.review_dir.mkdir(parents=True, exist_ok=True)
    load_dotenv(ROOT / ".env")
    rooms = json.loads(DEFAULT_ROOMS_CONFIG.read_text())
    with httpx.Client(timeout=60) as client:
        sam = CachedSAM3(client, default_cache_dir(), os.environ.get("FAL_KEY"))
        for room, surfaces in SURFACES.items():
            previous = sam.api_calls
            directory = DEFAULT_ROOMS_CONFIG.parent / room
            scene_path = directory / "scene.json"
            scene = json.loads(scene_path.read_text())
            image = Image.open(directory / scene["albedo"]).convert("RGB")
            specs = rooms[room]["animations"]
            masks_by_slot = {}
            for slots, phrases in surfaces:
                hint = hint_box(specs[slots[0]])
                attempts = []
                mask = segment_surface(sam, image, hint, phrases, attempts)
                print(room, slots, attempts, "selected" if mask else "FAILED", flush=True)
                if mask is None:
                    for slot in slots:
                        specs[slot].pop("mask", None)
                        scene["animations"][slot].pop("mask", None)
                    continue
                mask = feather(mask)
                if args.review_dir:
                    x0, y0, x1, y1 = hint
                    box = (max(0, x0 - 50), max(0, y0 - 50), min(image.width, x1 + 50), min(image.height, y1 + 50))
                    overlay = Image.composite(Image.new("RGB", image.size, "#00ff88"), image, mask.point(lambda p: p // 2))
                    overlay.crop(box).save(args.review_dir / f"{room}-{slots[0]}.png")
                for slot in slots:
                    masks_by_slot[slot] = mask
            channels = []
            for slot, mask in sorted(masks_by_slot.items()):
                file, channel = divmod(len(channels), 4)
                src = f"anim_mask_{file + 1}.png" if file else "anim_mask.png"
                ref = {"src": src, "channel": channel, "bounds_px": list(mask.getbbox())}
                specs[slot]["mask"] = scene["animations"][slot]["mask"] = ref
                channels.append(mask)
            if args.apply:
                for start in range(0, len(channels), 4):
                    packed = channels[start:start + 4]
                    if len(packed) == 4:
                        image_out = Image.merge("RGBA", packed)
                    else:
                        packed += [Image.new("L", image.size)] * (3 - len(packed))
                        image_out = Image.merge("RGB", packed)
                    src = f"anim_mask_{start // 4 + 1}.png" if start else "anim_mask.png"
                    image_out.save(directory / src, optimize=True)
                scene_path.write_bytes(json_bytes(scene))
            print(f"{room}: {sam.api_calls - previous} uncached requests", flush=True)
    if args.apply:
        DEFAULT_ROOMS_CONFIG.write_bytes(json_bytes(rooms))


if __name__ == "__main__":
    main()
