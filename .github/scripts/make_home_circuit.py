#!/usr/bin/env python3
"""Generate a PCB-trace background (SVG) for the home page banner.

Straight runs and 45-degree bends start from the left and right edges and end in a via;
a few traces are drawn brighter with a glow. The output is deterministic (fixed seed):
change the seed or the counts below to get a different layout.

Also writes <name>-glow.svg: the same traces, all bright and glowing. The banner shows it
only around the mouse pointer (assets/js/home-hero-glow.js), so the two files must come
from the same run.

Usage: python3 .github/scripts/make_home_circuit.py assets/images/home-hero-circuit.svg
"""
import random, sys
W, H, G = 1600, 640, 16          # canvas and routing grid
rnd = random.Random(7)
paths, vias, hot = [], [], []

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
    d = "M" + " L".join(f"{px},{py}" for px, py in pts)
    paths.append(d)
    vias.append(pts[-1])
    if rnd.random() < 0.22:
        hot.append(d)

out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
       '<defs><filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter></defs>',
       '<g fill="none" stroke="#f5d547" stroke-width="2" stroke-linejoin="round" stroke-opacity="0.16">']
out += [f'<path d="{d}"/>' for d in paths]
out.append('</g><g fill="#0f1012" stroke="#f5d547" stroke-width="2" stroke-opacity="0.3">')
out += [f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in vias]
out.append('</g><g fill="none" stroke="#f5d547" stroke-width="2.5" stroke-linejoin="round" stroke-opacity="0.55" filter="url(#g)">')
out += [f'<path d="{d}"/>' for d in hot]
out.append('</g><g fill="none" stroke="#fbe98f" stroke-width="1.5" stroke-linejoin="round" stroke-opacity="0.6">')
out += [f'<path d="{d}"/>' for d in hot]
out.append('</g></svg>')
open(sys.argv[1], "w").write("\n".join(out) + "\n")

# Glow layer: every trace and via lit, with the same canvas so both images line up
glow = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">',
        '<defs><filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter></defs>',
        '<g fill="none" stroke="#f5d547" stroke-width="4" stroke-linejoin="round" stroke-opacity="0.8" filter="url(#g)">']
glow += [f'<path d="{d}"/>' for d in paths]
glow.append('</g><g fill="none" stroke="#fbe98f" stroke-width="2" stroke-linejoin="round" stroke-opacity="0.95">')
glow += [f'<path d="{d}"/>' for d in paths]
glow.append('</g><g fill="#0f1012" stroke="#fbe98f" stroke-width="2.5">')
glow += [f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in vias]
glow.append('</g></svg>')
open(sys.argv[1].removesuffix(".svg") + "-glow.svg", "w").write("\n".join(glow) + "\n")
