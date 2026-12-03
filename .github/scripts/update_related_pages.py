#!/usr/bin/env python3
"""Compute "Related" pages for every tutorial, project and event.

Writes _data/related.yml, a map from a page URL to the URLs of the pages most
related to it. Pages must share at least one tag (tags are assigned by
update_tags.py from _data/tags.yml); they are ranked mostly by their shared tags
(rare tags count more) and then by the TF-IDF similarity of their text. Pages in other
folders come first; pages in the same folder (already linked by the sidebar
section menu) follow as fallback candidates.

The file is read by _includes/related_pages at build time. Pure standard
library, so the workflow needs no dependencies.

Usage: python3 .github/scripts/update_related_pages.py [--max N]
"""
import argparse
import sys
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_tags import list_value, split_front_matter  # noqa: E402
COLLECTIONS = ("tutorials", "projects", "events")
OUTPUT = ROOT / "_data" / "related.yml"
MAX_RELATED = 20       # candidates stored per page; the include shows up to 6 not already in Latest Articles
MIN_SCORE = 0.09       # minimum combined score for pages of other folders
TAG_WEIGHT = 0.7       # share of the score from tags (the rest from text similarity)
MIN_SAME_FOLDER_SCORE = 0.0   # same-folder fallback candidates (a shared tag is still required)

STOPWORDS = set("""
a about above after again against all also am an and any are as at be because been
before being below between both but by can could did do does doing down during each
few for from further had has have having he her here hers him his how i if in into is
it its itself just let me more most my myself no nor not now of off on once only or
other our ours out over own same she should so some such than that the their theirs
them then there these they this those through to too under until up very was we were
what when where which while who whom why will with would you your yours yourself
use used using one two new get make need see like way first also well can't don't
it's let's i'm you'll we'll here's that's page read click link image images
""".split())

FRONT_MATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


def parse_front_matter(text):
    """Minimal parser: top level `key: value` scalars only (enough for this use)."""
    m = FRONT_MATTER.match(text)
    if not m:
        return {}, text
    data = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if km and km.group(2):
            data[km.group(1)] = km.group(2).strip().strip("\"'")
    return data, text[m.end():]


def clean(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)          # code blocks
    text = re.sub(r"\{%.*?%\}|\{\{.*?\}\}", " ", text, flags=re.S)  # Liquid
    text = re.sub(r"<style.*?</style>|<script.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)                        # HTML tags
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)           # images
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)        # links: keep text
    text = re.sub(r"https?://\S+", " ", text)
    return text.lower()


def tokens(text):
    words = re.findall(r"[a-z][a-z0-9+#]*(?:[-_.][a-z0-9]+)*", text)
    return [w for w in words if len(w) > 2 and w not in STOPWORDS]


def load_pages():
    pages = []
    for coll in COLLECTIONS:
        base = ROOT / f"_{coll}"
        for path in sorted(base.rglob("*.md")):
            rel = path.relative_to(base)
            if len(rel.parts) < 2:        # section index pages, e.g. _tutorials/ros2.md
                continue
            text = path.read_text(encoding="utf-8")
            fm, body = parse_front_matter(text)
            raw_fm = split_front_matter(text)[0] or ""
            if fm.get("noindex", "false").lower() == "true" or fm.get("published") == "false":
                continue
            url = fm.get("permalink") or f"/{coll}/{rel.with_suffix('').as_posix()}/"
            title = fm.get("title", "")
            summary = " ".join(fm.get(k, "") for k in ("description", "excerpt"))
            # Title and summary describe the page best: weight them more than the body
            words = tokens(clean(f"{title} {title} {title} {summary} {summary} {body}"))
            pages.append({"url": url, "folder": (coll,) + rel.parts[:-1], "tf": Counter(words),
                          "tags": set(list_value(raw_fm, "tags"))})
    return pages


def vectors(pages):
    df = Counter()
    for p in pages:
        df.update(p["tf"].keys())
    n = len(pages)
    for p in pages:
        total = sum(p["tf"].values()) or 1
        vec = {w: (c / total) * math.log((1 + n) / (1 + df[w])) for w, c in p["tf"].items() if df[w] > 1}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        p["vec"] = {w: v / norm for w, v in vec.items()}


def tag_idf(pages):
    df = Counter(t for p in pages for t in p["tags"])
    n = len(pages)
    return {t: math.log((1 + n) / (1 + c)) + 1.0 for t, c in df.items()}


def tag_similarity(a, b, idf):
    """IDF-weighted cosine of two tag sets: sharing a rare tag counts more than a common one."""
    shared = a & b
    if not shared:
        return 0.0
    num = sum(idf[t] ** 2 for t in shared)
    den = math.sqrt(sum(idf[t] ** 2 for t in a) * sum(idf[t] ** 2 for t in b))
    return num / den if den else 0.0


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(w, 0.0) for w, v in a.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=MAX_RELATED)
    args = ap.parse_args()

    pages = load_pages()
    vectors(pages)
    idf = tag_idf(pages)

    lines = [
        "# Generated by .github/scripts/update_related_pages.py; do not edit by hand.",
        "# Page URL -> most similar pages, best match first.",
    ]
    for p in sorted(pages, key=lambda x: x["url"]):
        scored = sorted(
            ((TAG_WEIGHT * tag_similarity(p["tags"], q["tags"], idf) + (1 - TAG_WEIGHT) * cosine(p["vec"], q["vec"]),
              q["url"], q["folder"] == p["folder"])
             for q in pages if q["url"] != p["url"] and p["tags"] & q["tags"]),
            key=lambda s: (-s[0], s[1]),
        )
        # Other folders first (the sidebar already links the same folder), then the
        # closest pages of the same folder as fallback: the include skips pages shown
        # in "Latest Articles", so it needs spare candidates.
        picks = [u for s, u, same in scored if not same and s >= MIN_SCORE]
        picks += [u for s, u, same in scored if same and s >= MIN_SAME_FOLDER_SCORE]
        picks = picks[: args.max]
        if picks:
            lines.append(f'"{p["url"]}":')
            lines.extend(f'  - "{u}"' for u in picks)
        else:
            lines.append(f'"{p["url"]}": []')

    content = "\n".join(lines) + "\n"
    old = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
    if content != old:
        OUTPUT.write_text(content, encoding="utf-8")
        print(f"Updated {OUTPUT.relative_to(ROOT)} ({len(pages)} pages)")
    else:
        print("Related pages unchanged")


if __name__ == "__main__":
    main()
