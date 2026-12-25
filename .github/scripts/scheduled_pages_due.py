#!/usr/bin/env python3
"""List the scheduled pages whose publication date fell in the last WINDOW hours.

Jekyll doesn't build pages dated in the future, and GitHub Pages only rebuilds
on a push: a post merged before its `date:` stays hidden until the next build.
The "Publish scheduled pages" workflow runs this script every hour and requests
a Pages build when it prints any page.

Usage: scheduled_pages_due.py [WINDOW_HOURS]   (default 2, so a delayed or
skipped hourly run is covered by the next one; an extra build is harmless)
Writes "due=true|false" to $GITHUB_OUTPUT when it is set.
"""
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_front_matter_dates import (  # noqa: E402
    CONTENT_FILES, CONTENT_PREFIXES, FRONT_MATTER, TIMEZONE, is_content, publication_date,
)


def main():
    window = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    tz = ZoneInfo(TIMEZONE)
    now = datetime.now(tz)
    since = now - timedelta(hours=window)

    paths = list(CONTENT_FILES)
    for prefix in CONTENT_PREFIXES:
        paths += [str(p) for p in Path(prefix).rglob("*") if p.is_file()]

    due = []
    for path in sorted(paths):
        if not is_content(path) or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            m = FRONT_MATTER.match(f.read())
        if not m:
            continue
        published = publication_date(path, m.group(1), tz)
        if published and since < published <= now:
            due.append(f"{published.isoformat()} {path}")

    print("\n".join(due) if due else f"No scheduled pages due since {since.isoformat()}.")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"due={'true' if due else 'false'}\n")


if __name__ == "__main__":
    main()
