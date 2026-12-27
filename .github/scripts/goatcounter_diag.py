import datetime as dt, json, os, sys, time, urllib.parse, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
import update_top_tutorials as m
end = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
base = [("start", (end - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")), ("end", end.strftime("%Y-%m-%dT%H:%M:%SZ")), ("limit", "100")]
def get(label, extra):
    for a in range(4):
        time.sleep(0.4)
        req = urllib.request.Request("https://myzhar.goatcounter.com/api/v0/stats/hits?" + urllib.parse.urlencode(base + extra),
            headers={"Authorization": "Bearer " + os.environ["GOATCOUNTER_TOKEN"], "Content-Type": "application/json"})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=15)); break
        except Exception as e:
            err = repr(e); time.sleep(2)
    else:
        print(label, "FAILED", err, flush=True); return [], None
    return d.get("hits") or [], d.get("more")
def summ(hits):
    c = {}
    for h in hits:
        if not h.get("event"):
            k = m.normalize(h["path"]); c[k] = c.get(k, 0) + h["count"]
    return {u: c[u] for u in T if u in c}
T = sorted(m.tutorial_urls()); names = [n for u in T for n in (u.rstrip("/"), u)]
p1, more = get("page1", []); ids1 = {h["path_id"] for h in p1}
print("page1", len(p1), "more", more, "tutorials", len(summ(p1)))
for lab, ex in (("repeated", [("exclude_paths", str(i)) for i in sorted(ids1)]), ("comma", [("exclude_paths", ",".join(map(str, sorted(ids1))))])):
    h, mo = get("exclude " + lab, ex); print("exclude", lab, "hits", len(h), "more", mo, "overlap with page1", len(ids1 & {x["path_id"] for x in h}))
res = {}
for lab, ex in (("repeated", [("include_paths", n) for n in names]), ("comma", [("include_paths", ",".join(names))]), ("brackets", [("include_paths[]", n) for n in names])):
    h, mo = get("include " + lab, [("path_by_name", "true")] + ex); res[lab] = summ(h); print("include", lab, "hits", len(h), "more", mo, "tutorials", len(res[lab]))
one = {}
for u in T:
    n = 0
    for v in (u, u.rstrip("/")):
        h, mo = get(v, [("path_by_name", "true"), ("include_paths", v)]); n += sum(x["count"] for x in h if m.normalize(x["path"]) == u and not x.get("event"))
    one[u] = n
ref = summ(p1)
print("tutorial | one by one | comma | page1")
for u in T: print(f"{one[u]:5} {res['comma'].get(u, '-'):>5} {ref.get(u, '-'):>5}  {u}")
