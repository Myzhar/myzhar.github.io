#!/usr/bin/env python3
"""Assign tags and categories to every post, tutorial, project and event.

Tags come only from the list in _data/tags.yml. For each page, every tag gets a
score from how often its keywords appear in the title, the description/excerpt
and the body. Then:

- a tag is added when its score reaches ADD_SCORE;
- a tag the page already has is kept while its score stays at KEEP_SCORE or more
  (a lower bar, so tags don't flip on small edits);
- tags not in _data/tags.yml are converted through their aliases, or removed;
- tags listed under `pinned_tags:` in the page's front matter are always kept;
- at most MAX_TAGS tags are kept, highest score first; pages always keep at least
  MIN_TAGS tags when enough tags reach MIN_FILL_SCORE.

Categories are not typed by hand: tutorials, projects and events get their
collection ("Tutorials", "Projects", "Events"); posts get "News" or "Site Updates".

Usage:
  python3 .github/scripts/update_tags.py            rewrite front matter where needed
  python3 .github/scripts/update_tags.py --check    only report, exit 1 if changes are needed
  python3 .github/scripts/update_tags.py --scores   print the score table
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VOCAB = ROOT / "_data" / "tags.yml"

ADD_SCORE = 5.5
KEEP_SCORE = 4.0
MAX_TAGS = 6
MIN_TAGS = 2
MIN_FILL_SCORE = 2.0   # weakest score accepted to reach MIN_TAGS

COLLECTIONS = {"tutorials": "Tutorials", "projects": "Projects", "events": "Events"}
POST_UPDATE_WORDS = ("updates", "website", "tutorials", "projects")  # old post categories of site announcements

FRONT_MATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)


# --------------------------------------------------------------------------- vocabulary
def load_vocab():
    """Parse _data/tags.yml (simple, known structure: no external YAML dependency)."""
    tags, cur = [], None
    for line in VOCAB.read_text(encoding="utf-8").splitlines():
        if line.startswith("- name:"):
            cur = {"name": _unquote(line.split(":", 1)[1]), "keywords": [], "aliases": []}
            tags.append(cur)
        elif cur and line.strip().startswith(("keywords:", "aliases:")):
            key, val = line.strip().split(":", 1)
            cur[key] = [v.replace("\\\\", "\\") for v in re.findall(r'"((?:[^"\\]|\\.)*)"', val)]
    return tags


def _unquote(v):
    return v.strip().strip('"').strip("'")


def keyword_regex(kw):
    if kw.startswith("re:"):
        return re.compile(kw[3:])
    # All-caps keywords (ABS, PLA, SPI, ICP...) are matched case-sensitively
    flags = 0 if (sum(c.isupper() for c in kw) >= 2 and not any(c.islower() for c in kw)) else re.I
    return re.compile(r"(?<![\w])" + re.escape(kw) + r"(?![\w])", flags)


# --------------------------------------------------------------------------- pages
def content_files():
    for path in sorted((ROOT / "_posts").rglob("*.md")):
        yield path, "posts"
    for coll in COLLECTIONS:
        base = ROOT / f"_{coll}"
        for path in sorted(base.rglob("*.md")):
            if len(path.relative_to(base).parts) >= 2:   # skip section index pages
                yield path, coll


def split_front_matter(text):
    m = FRONT_MATTER.match(text)
    return (m.group(1), text[m.end():]) if m else (None, text)


def scalar(fm, key):
    m = re.search(rf"^{key}:\s*(.+)$", fm, re.M)
    return _unquote(m.group(1)) if m else ""


def list_value(fm, key):
    """Values of a front matter list, written either as a block list or inline [a, b]."""
    m = re.search(rf"^{key}:[ \t]*(.*)\n((?:[ \t]+-.*\n?|[ \t]*\n)*)", fm + "\n", re.M)
    if not m:
        return []
    inline = m.group(1).strip()
    if inline.startswith("["):
        return [_unquote(v) for v in inline.strip("[]").split(",") if v.strip()]
    if inline:
        return [_unquote(inline)]
    return [_unquote(l.strip()[1:]) for l in m.group(2).splitlines() if l.strip().startswith("-")]


def set_list(fm, key, values):
    """Replace (or add) a front matter list, written as a block list."""
    block = f"{key}:\n" + "".join(f'  - "{v}"\n' for v in values)
    pattern = re.compile(rf"^{key}:[ \t]*.*\n(?:[ \t]+-.*\n|[ \t]*\n(?=[ \t]+-))*", re.M)
    fm_nl = fm + "\n"
    if pattern.search(fm_nl):
        fm_nl = pattern.sub(lambda _: block, fm_nl, count=1)
    else:
        fm_nl += block
    return fm_nl.rstrip("\n")


def clean(text):
    text = re.sub(r"\{%.*?%\}|\{\{.*?\}\}", " ", text, flags=re.S)
    text = re.sub(r"<style.*?</style>|<script.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", " ", text)
    return text


# --------------------------------------------------------------------------- scoring
def score_tags(vocab, title, summary, body):
    words = max(len(body.split()), 300)
    scores = {}
    for tag in vocab:
        regs = [keyword_regex(k) for k in tag["keywords"]]
        in_title = sum(1 for r in regs if r.search(title))
        in_summary = sum(1 for r in regs if r.search(summary))
        body_hits = sum(len(r.findall(body)) for r in regs)
        density = body_hits * 1000.0 / words            # keyword hits per 1000 words
        scores[tag["name"]] = round(4 * min(in_title, 2) + 2 * min(in_summary, 2) + min(density, 24) / 3, 1)
    return scores


def choose_tags(vocab, scores, current, pinned=()):
    names = {t["name"] for t in vocab}
    alias = {a.lower(): t["name"] for t in vocab for a in t["aliases"]}
    alias.update({t["name"].lower(): t["name"] for t in vocab})
    existing = {alias[c.lower()] for c in current if c.lower() in alias}

    pins = [alias[p.lower()] for p in pinned if p.lower() in alias]
    chosen = [n for n in names if n not in pins and
              (scores[n] >= ADD_SCORE or (n in existing and scores[n] >= KEEP_SCORE))]
    chosen.sort(key=lambda n: (-scores[n], n))
    chosen = (pins + chosen)[:max(MAX_TAGS, len(pins))]
    if len(chosen) < MIN_TAGS:
        extra = sorted((n for n in names if n not in chosen and scores[n] >= MIN_FILL_SCORE), key=lambda n: (-scores[n], n))
        chosen += extra[: MIN_TAGS - len(chosen)]
    # Stable, readable order: as in _data/tags.yml
    order = [t["name"] for t in vocab]
    return sorted(chosen, key=order.index)


def choose_categories(kind, current):
    if kind in COLLECTIONS:
        return [COLLECTIONS[kind]]
    for c in current:                       # already normalized: keep it
        if c in ("News", "Site Updates"):
            return [c]
    lowered = [c.lower() for c in current]
    if "news" in lowered or not any(w in lowered for w in POST_UPDATE_WORDS):
        return ["News"]
    return ["Site Updates"]


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--scores", action="store_true")
    args = ap.parse_args()

    vocab = load_vocab()
    changed = []
    for path, kind in content_files():
        text = path.read_text(encoding="utf-8")
        fm, body = split_front_matter(text)
        if fm is None:
            continue
        title = scalar(fm, "title")
        summary = " ".join(scalar(fm, k) for k in ("description", "excerpt"))
        scores = score_tags(vocab, title, summary, clean(body))
        old_tags, old_cats = list_value(fm, "tags"), list_value(fm, "categories")
        tags = choose_tags(vocab, scores, old_tags, list_value(fm, "pinned_tags"))
        cats = choose_categories(kind, old_cats)

        rel = path.relative_to(ROOT).as_posix()
        if args.scores:
            top = sorted(scores.items(), key=lambda kv: -kv[1])[:9]
            print(f"{rel}\n  tags: {tags}\n  " + ", ".join(f"{n} {s}" for n, s in top))

        if tags != old_tags or cats != old_cats:
            new_fm = set_list(set_list(fm, "categories", cats), "tags", tags)
            changed.append((rel, old_tags, tags))
            if not args.check and not args.scores:
                path.write_text(text.replace(fm, new_fm, 1), encoding="utf-8")

    for rel, old, new in changed:
        removed = [t for t in old if t not in new]
        added = [t for t in new if t not in old]
        print(f"{rel}: +{added} -{removed}")
    print(f"{len(changed)} page(s) {'need' if args.check else 'with'} tag/category changes")
    if args.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
