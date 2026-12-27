#!/usr/bin/env python3
"""Split the tutorials into three groups by visitors in the last 30 days, using the GoatCounter API.

Writes _data/top_tutorials.yml with three lists of URLs: `top` (most visited
third), `mid` and `low` (least visited third, including the tutorials with no
visits). _includes/featured_tutorials reads it to build the "Featured Tutorials"
cards on the home page, where the browser picks 1 random tutorial from `top`,
2 from `mid` and 2 from `low` at each visit. The 404 page lists the `top` group.

Tutorials with `featured: false` in the front matter are left out.

Each group is sorted by URL and the file stores no counts, so it changes, and
the site is rebuilt, only when a tutorial moves to another group, or every
STAMP_DAYS days to renew its "Last checked" date. When GoatCounter is down the
current file is kept, but the script fails once that date is more than
MAX_AGE_DAYS days old, so a long outage can't go unnoticed.

Hysteresis: to keep tutorials from flipping between groups every day on small
or tied counts, a tutorial moves up only when it has more than GROUP_MARGIN
visitors more than the tutorial it replaces; on a smaller difference, or a
tie, both keep the group they had in the previous file. Tutorials that are new
to the file start with no advantage.

Environment:
  GOATCOUNTER_TOKEN  API key with permission to read statistics (required)
  GOATCOUNTER_CODE   site code, e.g. "myzhar" (default: goatcounter_code in _config.yml)
  TOP_DAYS           period in days (default 30)
  GROUP_MARGIN       visitors needed, beyond a tie, to take a place in a higher group (default 1)
"""
import datetime as dt
import http.client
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
GROUPS = ("top", "mid", "low")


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


def previous_groups():
    """Group index (0 = top, 1 = mid, 2 = low) of each URL in the current data file.

    Empty when the file is missing or in the old format (a plain ranked list).
    """
    prev, group = {}, None
    if not OUTPUT.exists():
        return prev
    for line in OUTPUT.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(\w+):\s*$", line)
        if m:
            group = GROUPS.index(m.group(1)) if m.group(1) in GROUPS else None
            continue
        m = re.match(r'^\s+-\s*"?([^"\n]+)"?\s*$', line)
        if m and group is not None:
            prev[m.group(1).strip()] = group
    return prev


def normalize(path):
    path = urllib.parse.urlsplit(path).path.lower()
    return path if path.endswith("/") else path + "/"


RETRIES = 5          # retries after the first attempt
RETRY_WAIT = 15      # seconds before the first retry, doubled each time (at most 7 min 45 s in total)
RETRY_CODES = {404, 429, 500, 502, 503, 504}
BATCH = 80           # paths per request; the API returns at most 100
STAMP_DAYS = 3       # renew the "Last checked" date when it is this old
MAX_AGE_DAYS = 6     # fail, instead of warning, when the ranking is older than this


class GoatCounterUnavailable(Exception):
    """GoatCounter kept failing with transient errors after all the retries."""


def request_json(req, label):
    """GET a GoatCounter API URL, retrying transient errors.

    GoatCounter sometimes answers 404 "not found" for a valid stats request and
    succeeds a minute later, and sometimes closes the connection without an
    answer, so 404, rate limits, server errors and connection errors are all
    retried. Other HTTP errors, like 401 for a bad token, stop the script at once.
    """
    wait = RETRY_WAIT
    for attempt in range(1, RETRIES + 2):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as err:
            body = err.read().decode("utf-8", "replace")[:500]
            if err.code not in RETRY_CODES:
                sys.exit(f"GoatCounter API error {err.code} for {label} "
                         f"(attempt {attempt}/{RETRIES + 1}): {body}")
            msg = f"GoatCounter API error {err.code} for {label}: {body.strip()}"
        except (OSError, http.client.HTTPException) as err:
            # URLError, timeouts, and connections closed without an answer (RemoteDisconnected)
            msg = f"GoatCounter API unreachable for {label}: {err!r}"
        if attempt > RETRIES:
            raise GoatCounterUnavailable(f"{msg} (attempt {attempt}/{RETRIES + 1})")
        print(f"{msg}; retry {attempt}/{RETRIES} in {wait} s", file=sys.stderr, flush=True)
        time.sleep(wait)
        wait *= 2


def fetch_hits(code, token, days, urls):
    """Visitors per path for the last `days` days, for the given URLs only.

    Asks for the tutorials by name, with and without the final slash, in batches
    that fit in one answer. Lists must be comma-separated: when a parameter is
    repeated, GoatCounter uses only the first value and ignores the others.
    """
    end = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = end - dt.timedelta(days=days)
    names = sorted({n for u in urls for n in (u, u.rstrip("/"))})
    counts = {}
    for i in range(0, len(names), BATCH):
        params = [("start", start.strftime("%Y-%m-%dT%H:%M:%SZ")),
                  ("end", end.strftime("%Y-%m-%dT%H:%M:%SZ")),
                  ("limit", "100"), ("path_by_name", "true"),
                  ("include_paths", ",".join(names[i:i + BATCH]))]
        url = f"https://{code}.goatcounter.com/api/v0/stats/hits?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}",
                                                   "Content-Type": "application/json"})
        data = request_json(req, url.split("?")[0])
        if data.get("more"):
            sys.exit("GoatCounter returned more pages than requested: is include_paths ignored?")
        for hit in data.get("hits") or []:
            if not hit.get("event"):
                key = normalize(hit["path"])
                counts[key] = counts.get(key, 0) + int(hit.get("count", 0))
    found = sum(1 for u in urls if counts.get(u))
    if found < len(urls) / 2:
        # A partial answer would scramble the groups without any error
        sys.exit(f"GoatCounter returned visitors for only {found} of {len(urls)} tutorials: "
                 "keeping the current ranking")
    return counts


def last_checked():
    """Date of the "Last checked" comment in the data file, or None."""
    m = re.search(r"^# Last checked: (\d{4}-\d{2}-\d{2})$",
                  OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else "", re.M)
    return dt.date.fromisoformat(m.group(1)) if m else None


def groups_changed(groups, prev):
    return {u: GROUPS.index(name) for name, urls in groups.items() for u in urls} != prev


def main():
    token = os.environ.get("GOATCOUNTER_TOKEN")
    if not token:
        sys.exit("GOATCOUNTER_TOKEN is not set: add it as a repository secret")
    code = os.environ.get("GOATCOUNTER_CODE") or config_value("goatcounter_code")
    days = int(os.environ.get("TOP_DAYS", "30"))
    margin = int(os.environ.get("GROUP_MARGIN", "1"))

    tutorials = tutorial_urls()
    today = dt.datetime.now(dt.timezone.utc).date()
    checked = last_checked()
    try:
        counts = fetch_hits(code, token, days, tutorials)
    except GoatCounterUnavailable as err:
        if checked is None or (today - checked).days > MAX_AGE_DAYS:
            sys.exit(f"::error title=Tutorial ranking out of date::{err}. "
                     f"Last checked: {checked or 'unknown'}.")
        # Keep yesterday's ranking: a GoatCounter hiccup is not worth a failed run,
        # and the next scheduled run will update the groups
        print(f"::warning title=GoatCounter unavailable::{err}. "
              f"Keeping the current {OUTPUT.relative_to(ROOT)}.")
        return
    prev = previous_groups()

    # Each group above the previous one adds `margin` to the score, so at a group boundary
    # the tutorial that was above wins unless the other one has more than `margin` visitors
    # more. On equal scores, the higher previous group wins; new tutorials count as `low`.
    def rank_key(u):
        p = prev.get(u, len(GROUPS) - 1)
        return (-(counts.get(u, 0) + margin * (len(GROUPS) - 1 - p)), p, u)

    ranked = sorted(tutorials, key=rank_key)

    # Thirds; the remainder goes to the less visited groups (19 -> 6, 6, 7)
    n_top = len(ranked) // 3
    n_mid = (len(ranked) - n_top) // 2
    groups = dict(zip(GROUPS, (ranked[:n_top], ranked[n_top:n_top + n_mid], ranked[n_top + n_mid:])))

    for name, urls in groups.items():
        print(f"{name}:")
        for u in urls:
            was = GROUPS[prev[u]] if u in prev else "new"
            print(f"  {counts.get(u, 0):6d}  {u}" + ("" if was == name else f"  (was {was})"))

    if checked is None or (today - checked).days >= STAMP_DAYS or groups_changed(groups, prev):
        checked = today
    content = (
        "# Generated by .github/scripts/update_top_tutorials.py; do not edit by hand.\n"
        f"# Tutorials split into thirds by visitors in the last {days} days (GoatCounter):\n"
        "# top = most visited, low = least visited. Each group is sorted by URL.\n"
        f"# Last checked: {checked}\n"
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
