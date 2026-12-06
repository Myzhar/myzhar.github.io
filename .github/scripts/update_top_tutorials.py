#!/usr/bin/env python3
"""Rank the tutorials by visitors in the last 30 days, using the GoatCounter API.

Writes _data/top_tutorials.yml with the URLs of the most visited tutorials, read
by _includes/featured_tutorials to build the "Featured Tutorials" cards on the
home page. When fewer tutorials than needed have visits, the list is completed
with the `featured_tutorials_fallback` URLs from index.md.

The file stores only the ranking (no counts), so it changes, and the site is
rebuilt, only when the ranking changes.

Environment:
  GOATCOUNTER_TOKEN  API key with permission to read statistics (required)
  GOATCOUNTER_CODE   site code, e.g. "myzhar" (default: goatcounter_code in _config.yml)
  TOP_COUNT          number of tutorials to list (default 5)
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
    """URL of every tutorial page (section index pages and noindex pages excluded)."""
    urls = set()
    base = ROOT / "_tutorials"
    for path in base.rglob("*.md"):
        rel = path.relative_to(base)
        if len(rel.parts) < 2:
            continue
        fm = front_matter(path)
        if re.search(r"^noindex:\s*true", fm, re.M) or re.search(r"^published:\s*false", fm, re.M):
            continue
        pm = re.search(r'^permalink:\s*"?([^"\n]+)"?', fm, re.M)
        urls.add(pm.group(1).strip() if pm else f"/tutorials/{rel.with_suffix('').as_posix()}/")
    return urls


def fallback_urls():
    m = re.search(r"^featured_tutorials_fallback:\s*\n((?:\s+-\s.*\n)+)", (ROOT / "index.md").read_text(encoding="utf-8"), re.M)
    return re.findall(r'-\s*"?([^"\n]+)"?', m.group(1)) if m else []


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
    top = int(os.environ.get("TOP_COUNT", "5"))
    days = int(os.environ.get("TOP_DAYS", "30"))

    tutorials = tutorial_urls()
    counts = fetch_hits(code, token, days)
    ranked = sorted((u for u in tutorials if counts.get(u, 0) > 0), key=lambda u: (-counts[u], u))

    for u in ranked[:top]:
        print(f"{counts[u]:6d}  {u}")

    picks = ranked[:top]
    for u in fallback_urls():
        if len(picks) >= top:
            break
        if u in tutorials and u not in picks:
            picks.append(u)

    content = (
        "# Generated by .github/scripts/update_top_tutorials.py; do not edit by hand.\n"
        f"# Most visited tutorials in the last {days} days (GoatCounter), most visited first.\n"
        + "".join(f'- "{u}"\n' for u in picks)
    )
    old = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
    if content != old:
        OUTPUT.write_text(content, encoding="utf-8")
        print(f"Updated {OUTPUT.relative_to(ROOT)}")
    else:
        print("Ranking unchanged")


if __name__ == "__main__":
    main()
