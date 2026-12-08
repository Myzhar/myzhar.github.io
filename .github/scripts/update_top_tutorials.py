#!/usr/bin/env python3
"""Split the tutorials into three groups by visitors in the last 30 days, using the GoatCounter API.

Writes _data/top_tutorials.yml with three lists of URLs: `top` (most visited
third), `mid` and `low` (least visited third, including the tutorials with no
visits). _includes/featured_tutorials reads it to build the "Featured Tutorials"
cards on the home page, where the browser picks 1 random tutorial from `top`,
2 from `mid` and 2 from `low` at each visit. The 404 page lists the `top` group.

Tutorials with `featured: false` in the front matter are left out.

Each group is sorted by URL and the file stores no counts, so it changes, and
the site is rebuilt, only when a tutorial moves to another group.

Environment:
  GOATCOUNTER_TOKEN  API key with permission to read statistics (required)
  GOATCOUNTER_CODE   site code, e.g. "myzhar" (default: goatcounter_code in _config.yml)
  TOP_DAYS           period in days (default 30)
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "_data" / "top_tutorials.yml"


def config_value(key):
    m = re.search(rf'^{key}:\s*"?([^"\n#]+)"?', (ROOT / "_config.yml").read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else None


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    return m.group(1) if m else ""


def tutorial_urls():
    """URL of every tutorial page (section index, noindex and `featured: false` pages excluded)."""
    urls = set()
    base = ROOT / "_tutorials"
    for path in base.rglob("*.md"):
        rel = path.relative_to(base)
        if len(rel.parts) < 2:
            continue
        fm = front_matter(path)
        if re.search(r"^noindex:\s*true", fm, re.M) or re.search(r"^published:\s*false", fm, re.M) \
                or re.search(r"^featured:\s*false", fm, re.M):
            continue
        pm = re.search(r'^permalink:\s*"?([^"\n]+)"?', fm, re.M)
        urls.add(pm.group(1).strip() if pm else f"/tutorials/{rel.with_suffix('').as_posix()}/")
    return urls


def normalize(path):
    path = urllib.parse.urlsplit(path).path.lower()
    return path if path.endswith("/") else path + "/"


RETRIES = 5          # retries after the first attempt
RETRY_WAIT = 15      # seconds before the first retry, doubled each time (at most 7 min 45 s in total)
RETRY_CODES = {404, 429, 500, 502, 503, 504}


def request_json(req, label):
    """GET a GoatCounter API URL, retrying transient errors.

    GoatCounter sometimes answers 404 "not found" for a valid stats request and
    succeeds a minute later, so 404 is retried together with rate limits and
    server errors.
    """
    wait = RETRY_WAIT
    for attempt in range(1, RETRIES + 2):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as err:
            body = err.read().decode("utf-8", "replace")[:500]
            if err.code not in RETRY_CODES or attempt > RETRIES:
                sys.exit(f"GoatCounter API error {err.code} for {label} "
                         f"(attempt {attempt}/{RETRIES + 1}): {body}")
            msg = f"GoatCounter API error {err.code} for {label}: {body.strip()}"
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt > RETRIES:
                sys.exit(f"GoatCounter API unreachable for {label} (attempt {attempt}/{RETRIES + 1}): {err}")
            msg = f"GoatCounter API unreachable for {label}: {err}"
        print(f"{msg}; retry {attempt}/{RETRIES} in {wait} s", file=sys.stderr, flush=True)
        time.sleep(wait)
        wait *= 2


def fetch_hits(code, token, days):
    """Visitors per path for the last `days` days, following the API pagination."""
    end = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = end - dt.timedelta(days=days)
    counts, seen = {}, []
    while True:
        params = [("start", start.strftime("%Y-%m-%dT%H:%M:%SZ")),
                  ("end", end.strftime("%Y-%m-%dT%H:%M:%SZ")),
                  ("limit", "100")]
        params += [("exclude_paths", str(i)) for i in seen]
        url = f"https://{code}.goatcounter.com/api/v0/stats/hits?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}",
                                                   "Content-Type": "application/json"})
        data = request_json(req, url.split("?")[0])
        for hit in data.get("hits", []):
            seen.append(hit["path_id"])
            if not hit.get("event"):
                key = normalize(hit["path"])
                counts[key] = counts.get(key, 0) + int(hit.get("count", 0))
        if not data.get("more") or not data.get("hits"):
            return counts


def main():
    token = os.environ.get("GOATCOUNTER_TOKEN")
    if not token:
        sys.exit("GOATCOUNTER_TOKEN is not set: add it as a repository secret")
    code = os.environ.get("GOATCOUNTER_CODE") or config_value("goatcounter_code")
    days = int(os.environ.get("TOP_DAYS", "30"))

    tutorials = tutorial_urls()
    counts = fetch_hits(code, token, days)
    ranked = sorted(tutorials, key=lambda u: (-counts.get(u, 0), u))

    # Thirds; the remainder goes to the less visited groups (19 -> 6, 6, 7)
    n_top = len(ranked) // 3
    n_mid = (len(ranked) - n_top) // 2
    groups = {"top": ranked[:n_top],
              "mid": ranked[n_top:n_top + n_mid],
              "low": ranked[n_top + n_mid:]}

    for name, urls in groups.items():
        print(f"{name}:")
        for u in urls:
            print(f"  {counts.get(u, 0):6d}  {u}")

    content = (
        "# Generated by .github/scripts/update_top_tutorials.py; do not edit by hand.\n"
        f"# Tutorials split into thirds by visitors in the last {days} days (GoatCounter):\n"
        "# top = most visited, low = least visited. Each group is sorted by URL.\n"
        + "".join(f"{name}:\n" + "".join(f'  - "{u}"\n' for u in sorted(urls))
                  for name, urls in groups.items())
    )
    old = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
    if content != old:
        OUTPUT.write_text(content, encoding="utf-8")
        print(f"Updated {OUTPUT.relative_to(ROOT)}")
    else:
        print("Groups unchanged")


if __name__ == "__main__":
    main()
