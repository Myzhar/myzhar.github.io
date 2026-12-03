#!/usr/bin/env python3
"""Shrink oversized JPEG and PNG images in assets/images, keeping their file names.

- Images whose longest side is over MAX_SIDE pixels are resized to MAX_SIDE.
- JPEGs over MAX_BYTES are re-encoded at JPEG_QUALITY when that saves at least MIN_SAVING.
- Camera rotation (EXIF orientation) is applied to the pixels, then metadata is dropped,
  so photos keep the orientation they had in the browser.
- A file is only rewritten when the result is smaller, so running the script again
  changes nothing (no repeated re-compression).

GIFs, SVGs and WebPs are left alone. Needs Pillow. Used by the
"Update front matter dates" workflow on every push that adds or changes images.

Usage: python3 .github/scripts/optimize_images.py [paths...]   (default: all of assets/images)
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "assets" / "images"
MAX_SIDE = 1600
MAX_BYTES = 200_000
JPEG_QUALITY = 82
MIN_SAVING = 0.15


def encode(img, fmt):
    buf = io.BytesIO()
    if fmt == "JPEG":
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        img.save(buf, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
    else:
        img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def optimize(path):
    original = path.stat().st_size
    with Image.open(path) as im:
        fmt = im.format
        if fmt not in ("JPEG", "PNG"):
            return None
        too_big = max(im.size) > MAX_SIDE
        heavy_jpeg = fmt == "JPEG" and original > MAX_BYTES
        if not (too_big or heavy_jpeg):
            return None
        img = ImageOps.exif_transpose(im)
        if too_big:
            img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        data = encode(img, fmt)

    if too_big and len(data) < original:
        pass                                    # always worth it when the image was resized
    elif len(data) > original * (1 - MIN_SAVING):
        return None                             # re-encoding alone saves too little
    path.write_bytes(data)
    return original, len(data)


def main():
    targets = [Path(p) for p in sys.argv[1:]] or sorted(IMAGES.rglob("*"))
    before = after = count = 0
    for path in targets:
        if not path.is_file() or path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        try:
            res = optimize(path)
        except OSError as err:
            print(f"skip {path}: {err}")
            continue
        if res:
            count += 1
            before += res[0]
            after += res[1]
            print(f"{res[0] // 1024:6d} KB -> {res[1] // 1024:5d} KB  {path.relative_to(ROOT)}")
    print(f"{count} image(s) optimized, {before / 1e6:.1f} MB -> {after / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
