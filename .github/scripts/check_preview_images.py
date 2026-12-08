#!/usr/bin/env python3
"""Check the image each page shows when its link is shared (Facebook, LinkedIn, X, ...).

The preview image is chosen like the theme's _includes/seo.html does:
header.og_image, else header.overlay_image, else header.image, else header.teaser.
Pages without any of them use site.og_image (the logo) and site.og_image_alt.

For every page with its own preview image, this reports:
- a missing header.og_image_alt (the description read by screen readers in the preview);
- an SVG preview image: social platforms don't show SVG, so add header.og_image
  pointing to a JPG or PNG copy (1200x630) and keep the SVG for the page itself;
- a local image file that doesn't exist.

Exits with 1 when something is reported, so the "Content checks" workflow fails.
Needs PyYAML.

Usage: python3 .github/scripts/check_preview_images.py
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ["_posts", "_tutorials", "_projects", "_events", "_pages"]
MAX_ALT = 150


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    return yaml.safe_load(parts[1]) or {}


def pages():
    yield ROOT / "index.md"
    for folder in CONTENT:
        yield from sorted((ROOT / folder).rglob("*.md"))


def main():
    problems = []
    for path in pages():
        fm = front_matter(path)
        if fm is None or fm.get("published") is False:
            continue
        header = fm.get("header") or {}
        image = (header.get("og_image") or header.get("overlay_image")
                 or header.get("image") or header.get("teaser"))
        if not image:
            continue
        rel = path.relative_to(ROOT)
        alt = str(header.get("og_image_alt") or "").strip()
        if not alt:
            problems.append(f"{rel}: no header.og_image_alt for {image}")
        elif len(alt) > MAX_ALT:
            problems.append(f"{rel}: header.og_image_alt is {len(alt)} characters, keep it under {MAX_ALT}")
        if str(image).lower().endswith(".svg"):
            problems.append(f"{rel}: preview image {image} is an SVG; add header.og_image with a JPG or PNG copy")
        if str(image).startswith("/") and not (ROOT / str(image).lstrip("/")).is_file():
            problems.append(f"{rel}: preview image {image} not found")

    for problem in problems:
        print(problem)
    if problems:
        print(f"\n{len(problems)} problem(s) with link preview images.")
        return 1
    print("Link preview images: all pages OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
