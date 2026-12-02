#!/usr/bin/env python3
"""Update Jekyll front matter dates for the pages touched by a push.

For every content file (Markdown with front matter) changed in the pushed range:
  - last_modified_at is set to the push time;
  - if the file was added in the range and has no `date:` yet, `date:` is set
    to the push time (publication date and time).

Only the date lines are touched: the rest of the front matter is kept as is.

Usage: update_front_matter_dates.py BEFORE_SHA AFTER_SHA
"""
import os
import re
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

# Folders and files that hold site content; everything else (layouts, includes,
# config, assets, workflows) is ignored.
CONTENT_PREFIXES = ("_posts/", "_tutorials/", "_projects/", "_events/", "_pages/")
CONTENT_FILES = ("index.md",)
TIMEZONE = os.environ.get("SITE_TIMEZONE", "Europe/Rome")

FRONT_MATTER = re.compile(r"\A---[ \t]*\n(.*?\n)---[ \t]*\n", re.S)


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def changed_files(before, after):
    """Return {path: status} for the range, A = added, M = modified, R = renamed."""
    if not before or set(before) == {"0"}:
        # New branch or first push: compare with the parent of the last commit
        before = f"{after}~1"
    out = git("diff", "--name-status", "--no-renames", before, after)
    files = {}
    for line in out.splitlines():
        status, path = line.split("\t", 1)
        files[path] = status[0]
    return files


def is_content(path):
    return path.endswith((".md", ".markdown", ".html")) and (
        path.startswith(CONTENT_PREFIXES) or path in CONTENT_FILES
    )


def set_key(front_matter, key, value, only_if_missing=False):
    line = f"{key}: {value}\n"
    pattern = re.compile(rf"^{re.escape(key)}:.*\n", re.M)
    if pattern.search(front_matter):
        if only_if_missing:
            return front_matter
        return pattern.sub(line, front_matter, count=1)
    # Insert after the title (or excerpt/description) line, else at the top
    for anchor in ("title", "description", "excerpt"):
        m = re.search(rf"^{anchor}:.*\n", front_matter, re.M)
        if m:
            return front_matter[: m.end()] + line + front_matter[m.end():]
    return line + front_matter


def main():
    before, after = sys.argv[1], sys.argv[2]
    stamp = datetime.now(ZoneInfo(TIMEZONE)).strftime("%Y-%m-%d %H:%M:%S %z")
    # Jekyll accepts "+0100"; keep the "+01:00" form already used in the site
    stamp = stamp[:-2] + ":" + stamp[-2:]

    updated = []
    for path, status in sorted(changed_files(before, after).items()):
        if status == "D" or not is_content(path) or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        m = FRONT_MATTER.match(text)
        if not m:
            continue
        fm = m.group(1)
        new_fm = set_key(fm, "last_modified_at", stamp)
        if status == "A":
            new_fm = set_key(new_fm, "date", stamp, only_if_missing=True)
        if new_fm != fm:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text[: m.start(1)] + new_fm + text[m.end(1):])
            updated.append(f"{status} {path}")

    print("\n".join(updated) if updated else "No content pages to update.")


if __name__ == "__main__":
    main()
