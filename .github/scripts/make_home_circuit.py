#!/usr/bin/env python3
"""Generate a PCB-trace background (SVG) for the home page banner.

Straight runs and 45-degree bends start from the left and right edges and end in a via;
a few traces are drawn brighter with a glow. The output is deterministic (fixed seed):
change the seed or the counts below to get a different layout.

Also writes <name>-glow.svg: the same traces, all bright and glowing. The banner shows it
only around the mouse pointer (assets/js/home-hero-glow.js), so the two files must come
from the same run.

The glow layer also hides the word MYZHAR, drawn in traces in the middle of the canvas, with
its pads wired to the nearest traces. It exists only there: the unlit image has no copy of
it, so it only shows under the mouse pointer. In the glow layer the traces stop at the edge
of the word, so they do not run through the letters.

For each of the two, a -light version with the same traces in the colours of the light theme
(<name>-light.svg and <name>-light-glow.svg).

Usage: python3 .github/scripts/make_home_circuit.py assets/images/home-hero-circuit.svg
"""
import random, sys
W, H, G = 1600, 640, 16          # canvas and routing grid
rnd = random.Random(7)
lanes, hot = [], []              # point lists

def route(x, y, dx, steps):
    """Walk from an edge: straight runs and 45-degree bends, ending in a via."""
    pts = [(x, y)]
    for _ in range(steps):
        run = rnd.choice([3, 4, 6, 8, 10]) * G
        x += dx * run
        pts.append((x, y))
        if rnd.random() < 0.7:
            d = rnd.choice([2, 3, 4]) * G
            dy = rnd.choice([-1, 1])
            if not (G * 2 < y + dy * d < H - G * 2):
                dy = -dy
            x += dx * d
            y += dy * d
            pts.append((x, y))
    return pts

starts = []
for i in range(14):                       # from the left edge, going right
    starts.append((0, G * rnd.randint(2, H // G - 2), 1))
for i in range(18):                       # from the right edge, going left (behind the photo)
    starts.append((W, G * rnd.randint(2, H // G - 2), -1))
for (x, y, dx) in starts:
    pts = route(x, y, dx, rnd.randint(2, 4))
    lanes.append(pts)
    if rnd.random() < 0.22:
        hot.append(pts)

def d_attr(pts):
    return "M" + " L".join(f"{x},{y}" for x, y in pts)

# --- Hidden word -------------------------------------------------------------------------
# MYZHAR in straight runs and 45-degree bends on a 40 x 60 letter cell, scaled so every
# corner falls on the routing grid. Each letter is a list of strokes; a stroke end that lies
# on no other stroke of the letter (the H bar, the Y joint and the R bowl and leg do) is a pad.
S = 3.2                                    # cell unit 10 -> 32 px, two grid steps
LW, LH, GAP = 128, 192, 5 * G
OX, OY = 14 * G, 14 * G                    # top-left of the M: the word is centred on the canvas
letters = [
    [[(0, 60), (0, 0), (20, 20), (40, 0), (40, 60)]],                                  # M
    [[(0, 0), (0, 10), (20, 30), (40, 10), (40, 0)], [(20, 30), (20, 60)]],            # Y
    [[(0, 0), (40, 0), (40, 10), (0, 50), (0, 60), (40, 60)]],                         # Z
    [[(0, 0), (0, 60)], [(40, 0), (40, 60)], [(0, 30), (40, 30)]],                     # H
    [[(0, 60), (0, 20), (20, 0), (40, 20), (40, 60)], [(0, 40), (40, 40)]],            # A
    [[(0, 60), (0, 0), (30, 0), (40, 10), (40, 20), (30, 30), (0, 30)],
     [(20, 30), (40, 50), (40, 60)]],                                                   # R
]

def on_segment(p, a, b):
    """True if point p lies on the segment a-b."""
    cross = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    return cross == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])

word, pads = [], []
for i, strokes in enumerate(letters):
    ox = OX + i * (LW + GAP)
    strokes = [[(ox + round(x * S), OY + round(y * S)) for x, y in st] for st in strokes]
    for st in strokes:
        word.append(st)
        segs = list(zip(st, st[1:]))
        for end, own in ((st[0], segs[1:]), (st[-1], segs[:-1])):   # own segments, less the one the end belongs to
            others = [seg for o in strokes if o is not st for seg in zip(o, o[1:])]
            if not any(on_segment(end, a, b) for a, b in own + others):
                pads.append(end)

# Keep-out box around the word: in the glow layer, traces stop at its edge
M = 2 * G
BX0, BY0 = OX - M, OY - M
BX1, BY1 = OX + 6 * LW + 5 * GAP + M, OY + LH + M

def inside(p, eps=0.5):
    return BX0 + eps < p[0] < BX1 - eps and BY0 + eps < p[1] < BY1 - eps

def clip(pts):
    """Cut a trace where it first enters the keep-out box (traces are straight or 45 degrees)."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        for k in range(1, n + 1):          # walk 1 px at a time: exact on 0 and 45 degree runs
            p = (a[0] + (b[0] - a[0]) * k // n, a[1] + (b[1] - a[1]) * k // n)
            if inside(p):
                last = (a[0] + (b[0] - a[0]) * (k - 1) // n, a[1] + (b[1] - a[1]) * (k - 1) // n)
                if last != out[-1]:
                    out.append(last)
                return out if len(out) > 1 else None
        out.append(b)
    return out

glow_lanes = [c for c in (clip(p) for p in lanes) if c]

# Wire each pad to a trace: straight out of the box (up from a top pad, down from a bottom
# pad), then a 45-degree run and a straight run to a grid point of a trace. Each trace takes
# one wire at most, and a wire may cross no trace, no other wire and not the box.
def segs_cross(p1, p2, q1, q2):
    def orient(a, b, c):
        v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return (v > 0) - (v < 0)
    def on(a, b, c):
        return min(a[0], b[0]) <= c[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= c[1] <= max(a[1], b[1])
    o1, o2, o3, o4 = orient(p1, p2, q1), orient(p1, p2, q2), orient(q1, q2, p1), orient(q1, q2, p2)
    if o1 != o2 and o3 != o4:
        return True
    return (o1 == 0 and on(p1, p2, q1)) or (o2 == 0 and on(p1, p2, q2)) or \
           (o3 == 0 and on(q1, q2, p1)) or (o4 == 0 and on(q1, q2, p2))

def walk(a, b):
    """Every pixel of a straight or 45-degree run."""
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    return [(a[0] + (b[0] - a[0]) * k // n, a[1] + (b[1] - a[1]) * k // n) for k in range(n + 1)] if n else [a]

def grid_points(pts):
    for a, b in zip(pts, pts[1:]):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) // G
        for k in range(n + 1):
            yield (a[0] + (b[0] - a[0]) * k // n, a[1] + (b[1] - a[1]) * k // n) if n else a

def wire_shapes(e, t):
    dx, dy = t[0] - e[0], t[1] - e[1]
    sx, sy = (dx > 0) - (dx < 0), (dy > 0) - (dy < 0)
    m = min(abs(dx), abs(dy))
    knee1 = (e[0] + sx * m, e[1] + sy * m)            # 45 degrees first
    knee2 = (t[0] - sx * m, t[1] - sy * m)            # straight first
    return [[e, knee1, t], [e, knee2, t]]

def clean(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if p != out[-1]:
            out.append(p)
    return out

def length(pts):
    return sum(max(abs(b[0] - a[0]), abs(b[1] - a[1])) for a, b in zip(pts, pts[1:]))

wires, wired = [], set()

def connect(nets, once):
    """Wire the pads still free to the nets (point lists), shortest wires first."""
    options, used = [], set()
    for pad in pads:
        if pad in wired:
            continue
        e = (pad[0], BY0 if pad[1] == OY else BY1)
        for ni, net in enumerate(nets):
            for t in grid_points(net):
                if inside(t, -0.5):
                    continue
                for shape in wire_shapes(e, t):
                    w = clean([pad] + shape)
                    options.append((length(w), pad, ni, w))
    options.sort(key=lambda o: o[0])
    for n, pad, ni, w in options:
        if pad in wired or (once and ni in used) or n > 40 * G:
            continue
        ws = list(zip(w, w[1:]))
        if any(inside(p) for a, b in ws[1:] for p in walk(a, b)):
            continue
        others = [s for nj, l in enumerate(nets) if nj != ni for s in zip(l, l[1:])]
        others += [s for o in wires if o is not nets[ni] for s in zip(o, o[1:])]
        if any(segs_cross(a, b, c, d) for a, b in ws for c, d in others):
            continue
        wires.append(w)
        used.add(ni)
        wired.add(pad)

# First one wire per trace, then the pads left over may share a trace or join a wire
connect(glow_lanes, once=True)
connect(glow_lanes + wires, once=False)

def save(suffix, lines, light):
    """Write <name><suffix>.svg and <name>-light<suffix>.svg, with the colours replaced as in light."""
    name, svg = sys.argv[1].removesuffix(".svg"), "\n".join(lines) + "\n"
    open(f"{name}{suffix}.svg", "w").write(svg)
    for dark, new in {**light, "#0f1012": "#e4dfd0"}.items():   # inside of the vias: $mz-black, $ui-band
        svg = svg.replace(dark, new)
    open(f"{name}-light{suffix}.svg", "w").write(svg)

# --- Unlit layer: the traces only ----------------------------------------------------------
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
       '<defs><filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter></defs>',
       '<g fill="none" stroke="#f5d547" stroke-width="2" stroke-linejoin="round" stroke-opacity="0.16">']
out += [f'<path d="{d_attr(p)}"/>' for p in lanes]
out.append('</g><g fill="#0f1012" stroke="#f5d547" stroke-width="2" stroke-opacity="0.3">')
out += [f'<circle cx="{p[-1][0]}" cy="{p[-1][1]}" r="5"/>' for p in lanes]
out.append('</g><g fill="none" stroke="#f5d547" stroke-width="2.5" stroke-linejoin="round" stroke-opacity="0.55" filter="url(#g)">')
out += [f'<path d="{d_attr(p)}"/>' for p in hot]
out.append('</g><g fill="none" stroke="#fbe98f" stroke-width="1.5" stroke-linejoin="round" stroke-opacity="0.6">')
out += [f'<path d="{d_attr(p)}"/>' for p in hot]
out.append('</g></svg>')
save("", out, {"#f5d547": "#8a6a10", "#fbe98f": "#8a6a10"})

# --- Glow layer: every trace lit, cut at the word, plus the word and its wires --------------
# Same canvas as the unlit layer, so both images line up. The letters are drawn wider than the
# traces and keep a pad at every end, wired or not, so the word stays readable among its wires.
lit = glow_lanes + wires
glow = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
        '<defs><filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter></defs>',
        '<g fill="none" stroke="#f5d547" stroke-width="4" stroke-linejoin="round" stroke-opacity="0.8" filter="url(#g)">']
glow += [f'<path d="{d_attr(p)}"/>' for p in lit]
glow.append('</g><g fill="none" stroke="#f5d547" stroke-width="10" stroke-linejoin="round" stroke-opacity="0.8" filter="url(#g)">')
glow += [f'<path d="{d_attr(p)}"/>' for p in word]
glow.append('</g><g fill="none" stroke="#fbe98f" stroke-width="2" stroke-linejoin="round" stroke-opacity="0.95">')
glow += [f'<path d="{d_attr(p)}"/>' for p in lit]
glow.append('</g><g fill="none" stroke="#fbe98f" stroke-width="5" stroke-linejoin="round" stroke-opacity="0.95">')
glow += [f'<path d="{d_attr(p)}"/>' for p in word]
glow.append('</g><g fill="#0f1012" stroke="#fbe98f" stroke-width="2.5">')
glow += [f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in [l[-1] for l in glow_lanes]]
glow += [f'<circle cx="{x}" cy="{y}" r="7"/>' for x, y in pads]
glow.append('</g></svg>')
save("-glow", glow, {"#f5d547": "#f0b400", "#fbe98f": "#8a5a00"})   # golden halo, dark amber line

print(f"{len(pads)} pads, {len(wires)} wired; not wired: {[p for p in pads if p not in wired]}", file=sys.stderr)
