#!/usr/bin/env python3
"""Draw the animated SVG diagrams of the ROS 2 executors tutorial.

Usage:  python3 _scripts/ros2-executors/make_diagrams.py
Writes: assets/images/tutorials/ros2_executors_callback_groups/*.svg

Every diagram is complete without animation too: readers who ask for reduced
motion see the static drawing.
"""
import os
from xml.sax.saxutils import escape

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "images", "tutorials",
                   "ros2_executors_callback_groups")
FONT = "'Courier New', monospace"
# name: (stroke, fill, light text)
COL = {
    "blue": ("#3b82f6", "#0c1f3d", "#93c5fd"),
    "orange": ("#fb923c", "#2a1606", "#fdba74"),
    "violet": ("#c084fc", "#1f1030", "#d8b4fe"),
    "cyan": ("#22d3ee", "#0b2530", "#67e8f9"),
    "green": ("#22c55e", "#0f2a1c", "#86efac"),
    "red": ("#ef4444", "#3a1010", "#fca5a5"),
    "grey": ("#64748b", "#161b22", "#cbd5e1"),
}


class Svg:
    def __init__(self, w, h, title, desc, dur):
        self.w, self.h, self.title, self.desc, self.dur = w, h, title, desc, dur
        self.static, self.anim = [], []

    def text(self, x, y, s, size=18, fill="#e2e8f0", anchor="start",
             bold=False, extra="", layer=None):
        layer = self.static if layer is None else layer
        layer.append(
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}"'
            f'{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""}'
            f'{extra}>{escape(s)}</text>')

    def rect(self, x, y, w, h, col, rx=12, sw=2.5, dash=None, op=1.0):
        st, fi, _ = COL[col]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.static.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fi}" stroke="{st}" stroke-width="{sw}"{d} opacity="{op}"/>')

    def path(self, d, col, arrow=True, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#a-{col})"' if arrow else ""
        self.static.append(f'<path d="{d}" fill="none" stroke="{COL[col][0]}" '
                           f'stroke-width="2.5" opacity="0.75"{da}{m}/>')

    def _window(self, t0, t1, peak="1", fade=0.08):
        """Return an <animate> that shows the element from t0 to t1 seconds."""
        D = self.dur
        pts = [(0, 0), (max(t0 - fade, 0.001), 0), (t0 + 0.001, peak),
               (t1, peak), (min(t1 + fade, D - 0.001), 0), (D, 0)]
        keys = ";".join(f"{t / D:.4f}" for t, _ in pts)
        vals = ";".join(str(v) for _, v in pts)
        return (f'<animate attributeName="opacity" dur="{D}s" '
                f'repeatCount="indefinite" values="{vals}" keyTimes="{keys}"/>')

    def glow(self, x, y, w, h, col, t0, t1, rx=12, peak="1"):
        st = COL[col][0]
        self.anim.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{st}" fill-opacity="0.28" stroke="{COL[col][2]}" '
            f'stroke-width="4" opacity="0">{self._window(t0, t1, peak)}</rect>')

    def flash_text(self, x, y, s, size, col, t0, t1, anchor="middle"):
        self.anim.append(
            f'<g opacity="0">{self._window(t0, t1)}'
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="bold" fill="{COL[col][2]}" '
            f'text-anchor="{anchor}">{escape(s)}</text></g>')

    def dot(self, d, col, t0, t1, label=""):
        D = self.dur
        k = f"0;{t0 / D:.4f};{t1 / D:.4f};1"
        lab = (f'<text y="-18" text-anchor="middle" font-family="{FONT}" '
               f'font-size="17" font-weight="bold" fill="{COL[col][2]}">'
               f'{escape(label)}</text>') if label else ""
        self.anim.append(
            f'<g opacity="0"><circle r="14" fill="{COL[col][0]}" opacity="0.35"/>'
            f'<circle r="8" fill="{COL[col][2]}"/>{lab}'
            f'<animateMotion path="{d}" dur="{D}s" repeatCount="indefinite" '
            f'calcMode="linear" keyPoints="0;0;1;1" keyTimes="{k}"/>'
            f'{self._window(t0, t1)}</g>')

    def playhead(self, x0, x1, y0, y1, t0, t1):
        D = self.dur
        k = f"0;{t0 / D:.4f};{t1 / D:.4f};1"
        self.anim.append(
            f'<line x1="0" y1="{y0}" x2="0" y2="{y1}" stroke="#f8fafc" '
            f'stroke-width="3" opacity="0.85"><animateTransform '
            f'attributeName="transform" type="translate" dur="{D}s" '
            f'repeatCount="indefinite" values="{x0} 0;{x0} 0;{x1} 0;{x1} 0" '
            f'keyTimes="{k}"/></line>')

    def save(self, name):
        markers = "".join(
            f'<marker id="a-{n}" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="6" markerHeight="6" orient="auto">'
            f'<path d="M 0 1 L 9 5 L 0 9 z" fill="{c[0]}"/></marker>'
            for n, c in COL.items())
        nl = "\n"
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">
<title>{escape(self.title)}</title><desc>{escape(self.desc)}</desc>
<defs>{markers}</defs>
<style>@media (prefers-reduced-motion: reduce) {{ .anim {{ display: none; }} }}</style>
<rect width="{self.w}" height="{self.h}" fill="#0d1117"/>
<text x="{self.w / 2:g}" y="48" text-anchor="middle" font-family="{FONT}" font-size="28" font-weight="bold" fill="#e2e8f0">{escape(self.title)}</text>
{nl.join(self.static)}
<g class="anim">
{nl.join(self.anim)}
</g>
</svg>
'''
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote", name)


def executor_threads():
    """Same callbacks, one thread or three."""
    s = Svg(1500, 650, "One slow callback, one thread or three",
            "Timeline of the callbacks of a node. With a SingleThreadedExecutor "
            "one thread runs them one after the other, and the heartbeat waits "
            "for the slow image callback. With a MultiThreadedExecutor and "
            "callbacks in different groups, three threads run them in parallel "
            "and the heartbeat is on time.", 10)
    x0, sec = 250, 120  # x of time 0, pixels per unit

    def panel(y, title, lanes, note, col):
        h = 80 + 62 * len(lanes) + 44
        s.rect(30, y, 1440, h, "grey", sw=1.5)
        s.text(55, y + 38, title, 22, COL[col][2], bold=True)
        for i, bars in enumerate(lanes):
            ly = y + 64 + i * 62
            s.text(55, ly + 30, f"thread {i + 1}", 18, "#cbd5e1")
            s.static.append(f'<line x1="{x0}" y1="{ly + 24}" x2="1440" '
                            f'y2="{ly + 24}" stroke="#334155" stroke-width="2"/>')
            for a, b, label, c in bars:
                bx, bw = x0 + a * sec, (b - a) * sec - 4
                s.rect(bx, ly, bw, 48, c, rx=8)
                s.text(bx + bw / 2, ly + 30, label, 16, COL[c][2], "middle", True)
                s.glow(bx, ly, bw, 48, c, a * 0.95 + 0.3, b * 0.95 + 0.3, rx=8)
        s.text(55, y + h - 20, note, 18, "#e2e8f0")
        s.playhead(x0, x0 + 9.8 * sec, y + 56, y + 64 + 62 * len(lanes),
                   0.3, 9.8 * 0.95 + 0.3)
        return y + h

    y = panel(80, "SingleThreadedExecutor",
              [[(0, 1, "heartbeat", "green"), (1, 5, "image callback (slow)", "violet"),
                (5, 6, "heartbeat", "green"), (6, 7.5, "odometry", "orange"),
                (7.5, 9, "response", "cyan")]],
              "One callback at a time: the second heartbeat waits for the slow "
              "image callback.", "blue")
    panel(y + 30, "MultiThreadedExecutor, callbacks in different groups",
          [[(0, 1, "heartbeat", "green"), (2, 3, "heartbeat", "green"),
            (4, 5, "heartbeat", "green"), (6, 7, "heartbeat", "green"),
            (8, 9, "heartbeat", "green")],
           [(1, 5, "image callback (slow)", "violet")],
           [(1.5, 3, "odometry", "orange"), (3.2, 4.7, "response", "cyan")]],
          "Callbacks of different groups run in parallel: the slow callback "
          "no longer delays the heartbeat.", "green")
    s.h = 650
    s.text(x0, 634, "time →", 18, "#94a3b8")
    s.save("executor-threads.svg")


def interaction(fixed):
    """Nodes, callback groups and threads while a callback waits."""
    if fixed:
        title = "The fix: the waiting callback has its own group"
        desc = ("Animated diagram. In the sensor_supervisor node, the check "
                "timer is alone in its own callback group, while the client and "
                "the heartbeat are in the default group. Thread 1 of the "
                "MultiThreadedExecutor runs check_and_wait, which sends the "
                "request to slow_sensor and waits. Thread 2 takes the response, "
                "because the default group is free, and wakes up thread 1. "
                "Thread 3 runs the heartbeat in the meantime.")
    else:
        title = "The deadlock: everything in the default group"
        desc = ("Animated diagram. In the sensor_supervisor node, the check "
                "timer, the client and the heartbeat share the default callback "
                "group. Thread 1 of the MultiThreadedExecutor runs "
                "check_and_wait, which sends the request to slow_sensor and "
                "waits. The response arrives, but the group is busy, so threads "
                "2 and 3 stay idle, and after 3 seconds the wait times out.")
    s = Svg(1500, 860, title, desc, 12)

    # node on the left, with its groups
    s.rect(30, 85, 430, 485, "grey", sw=2)
    s.text(50, 117, "NODE sensor_supervisor", 19, "#e2e8f0", bold=True)
    chips = {"check": (175, "check timer", "orange"),
             "client": (330 if fixed else 295, "client response", "violet"),
             "beat": (440 if fixed else 415, "heartbeat timer", "green")}
    if fixed:
        s.rect(50, 135, 390, 130, "orange", dash="9 6", sw=2)
        s.text(66, 160, "check_group_", 16, COL["orange"][2])
        s.rect(50, 285, 390, 265, "blue", dash="9 6", sw=2)
        s.text(66, 312, "default group", 16, COL["blue"][2])
    else:
        s.rect(50, 135, 390, 415, "blue", dash="9 6", sw=2)
        s.text(66, 160, "default group", 16, COL["blue"][2])
    for yy, label, c in chips.values():
        s.rect(80, yy, 330, 74, c)
        s.text(245, yy + 44, label, 20, COL[c][2], "middle", True)

    # executor in the middle
    s.rect(610, 85, 430, 485, "blue", sw=2)
    s.text(630, 117, "MultiThreadedExecutor", 19, "#dbeafe", bold=True)
    ty = {1: 175, 2: 300, 3: 425}
    roles = ({1: "check_and_wait()", 2: "takes the response", 3: "heartbeat()"}
             if fixed else
             {1: "check_and_wait()", 2: "idle: group is busy",
              3: "idle: group is busy"})
    for n, yy in ty.items():
        s.rect(640, yy, 370, 92, "grey")
        s.text(660, yy + 32, f"THREAD {n}", 16, "#94a3b8", bold=True)
        s.text(660, yy + 66, roles[n], 20, "#e2e8f0", bold=True)

    # server on the right
    s.rect(1190, 150, 280, 140, "cyan")
    s.text(1330, 190, "NODE slow_sensor", 18, COL["cyan"][2], "middle", True)
    s.text(1330, 226, "/check_sensor", 20, "#ecfeff", "middle", True)
    s.text(1330, 260, "takes 1 s", 17, COL["cyan"][2], "middle")

    cy, by = chips["client"][0] + 37, chips["beat"][0] + 37
    p_run = "M 412 212 L 636 212"
    p_req = "M 1012 205 L 1186 205"
    p_resp = f"M 1330 292 C 1330 690, 500 690, 245 {600}"
    p_resp = f"M 1330 292 L 1330 595 L 530 595 L 530 {cy} L 414 {cy}"
    s.path(p_run, "orange")
    s.path(p_req, "orange")
    s.path(p_resp, "violet")
    s.text(1100, 192, "request", 16, COL["orange"][2], "middle")
    s.text(1200, 583, "response", 16, COL["violet"][2], "middle")

    steps_bad = [
        (0.3, 2.0, "1. Thread 1 runs the check timer: the default group is now busy"),
        (2.0, 4.2, "2. The callback sends the request, then waits for the response"),
        (4.2, 6.4, "3. The response arrives, and must run in the default group"),
        (6.4, 9.2, "4. The group is busy: no thread can run the response or the heartbeat"),
        (9.2, 11.8, "5. Timeout: thread 1 was waiting for something that only it was blocking")]
    steps_ok = [
        (0.3, 2.0, "1. Thread 1 runs the check timer: only check_group_ is busy"),
        (2.0, 4.2, "2. The callback sends the request, then waits for the response"),
        (4.2, 6.4, "3. The response arrives, and the default group is free"),
        (6.4, 9.2, "4. Thread 2 takes the response and completes the future"),
        (9.2, 11.8, "5. Thread 1 wakes up with the response: no deadlock")]
    steps = steps_ok if fixed else steps_bad
    s.rect(30, 620, 1440, 220, "grey", sw=1.5)
    for i, (a, b, t) in enumerate(steps):
        yy = 655 + i * 40
        s.glow(45, yy - 26, 1410, 37, "blue", a, b, rx=6)
        s.text(65, yy, t, 20, "#e2e8f0")

    gx, gy, gw, gh = 640, 175, 370, 92
    s.glow(80, 175, 330, 74, "orange", 0.3, 1.0)
    s.dot(p_run, "orange", 0.7, 1.6, "run")
    s.dot(p_req, "orange", 2.1, 3.0)
    s.glow(1190, 150, 280, 140, "cyan", 3.0, 4.4)
    s.dot(p_resp, "violet", 4.4, 6.3, "sensor OK")
    if fixed:
        p_take = f"M 412 {cy} L 570 {cy} L 570 346 L 636 346"
        s.path(p_take, "violet")
        s.path("M 1012 346 L 1090 346 L 1090 240 L 1014 240", "green")
        s.text(1104, 330, "wakes up", 16, COL["green"][2])
        s.path(f"M 412 {by} L 636 {by}", "green")
        s.glow(gx, gy, gw, gh, "orange", 1.6, 9.2)
        s.flash_text(900, 207, "WAITING", 17, "orange", 2.1, 9.0, "start")
        s.glow(80, cy - 37, 330, 74, "violet", 6.3, 7.0)
        s.dot(p_take, "violet", 6.6, 7.6)
        s.glow(gx, 300, gw, gh, "violet", 7.6, 8.8)
        s.dot("M 1012 346 L 1090 346 L 1090 240 L 1014 240", "green", 8.3, 9.2)
        s.glow(gx, gy, gw, gh, "green", 9.3, 11.6)
        s.flash_text(900, 207, "DONE", 17, "green", 9.3, 11.6, "start")
        for t in (0.6, 2.4, 4.2, 6.0, 7.8, 9.6):
            s.dot(f"M 412 {by} L 636 {by}", "green", t, t + 0.6)
            s.glow(gx, 425, gw, gh, "green", t + 0.6, t + 0.95)
    else:
        s.glow(gx, gy, gw, gh, "orange", 1.6, 9.2)
        s.flash_text(900, 207, "WAITING", 17, "orange", 2.1, 9.0, "start")
        s.glow(50, 135, 390, 415, "red", 1.6, 9.2, peak="0.45")
        s.flash_text(424, 160, "BUSY", 16, "red", 1.6, 9.2, "end")
        for a in (6.4, 7.4, 8.4):
            s.glow(80, cy - 37, 330, 74, "red", a, a + 0.5)
        s.glow(gx, gy, gw, gh, "red", 9.3, 11.6)
        s.flash_text(900, 207, "TIMEOUT", 17, "red", 9.3, 11.6, "start")
    s.save("separate-group.svg" if fixed else "deadlock.svg")


def timeline():
    """What the heartbeat and the check do in each configuration."""
    s = Svg(1500, 960, "One service call from a callback, in four configurations",
            "Timelines of four configurations, with the 10 Hz heartbeat and the "
            "service call, whose response arrives after 1 second. Waiting with "
            "everything in the default group: the heartbeat stops for 3 "
            "seconds, until the timeout. Python await in the default group: the "
            "heartbeat stops forever. Response in a callback: the heartbeat "
            "never stops. Waiting in a separate group with a multi-threaded "
            "executor: the heartbeat never stops.", 9)
    x0, sec = 300, 225  # the request is sent at second 0; the axis starts at -0.5
    X = lambda t: x0 + (t + 0.5) * sec
    rows = [
        ("Wait, default group", "any executor", "red",
         lambda t: 0 <= t < 3, (0, 3), "check_and_wait(): blocked", "No response after 3 s"),
        ("Python await, default group", "any executor", "red",
         lambda t: t >= 0, (0, 4.5), "the callback never completes, and the group stays busy", None),
        ("Response in a callback", "any executor, any group", "green",
         lambda t: False, (0, 0.06), None, None),
        ("Wait, separate group", "MultiThreadedExecutor", "green",
         lambda t: False, (0, 1), "check_and_wait()", None)]
    for i, (name, sub, col, blocked, bar, label, end) in enumerate(rows):
        y = 85 + i * 200
        s.rect(30, y, 1440, 182, col, sw=1.8)
        s.text(50, y + 32, name, 21, COL[col][2], bold=True)
        s.text(1450, y + 32, sub, 17, "#cbd5e1", "end")
        s.text(50, y + 78, "heartbeat", 18, COL["green"][2])
        s.text(50, y + 138, "service call", 18, COL["orange"][2])
        for k in range(0, 50):
            t = -0.45 + k * 0.1
            if t > 4.5:
                break
            if not blocked(t):
                s.static.append(
                    f'<rect x="{X(t) - 3:.1f}" y="{y + 56}" width="7" '
                    f'height="30" rx="2" fill="{COL["green"][0]}"/>')
        good = col == "green"
        bx, bw = X(bar[0]), (bar[1] - bar[0]) * sec
        s.rect(bx, y + 110, bw, 44, "orange", rx=6)
        if label:
            s.text(bx + (14 if good else sec + 24), y + 138, label, 16, COL["orange"][2], bold=True)
        if blocked(1):
            a, b = X(0), X(3 if bar[1] == 3 else 4.5)
            s.text((a + b) / 2, y + 78, "no heartbeat", 18, COL["red"][2],
                   "middle", True)
        rc = "violet" if good else "red"
        s.static.append(f'<circle cx="{X(1)}" cy="{y + 132}" r="10" '
                        f'fill="{COL[rc][0]}" stroke="#f8fafc" stroke-width="2"/>')
        if good:
            s.text(X(1) + 20, y + 138, "response: sensor OK", 16, COL["violet"][2],
                   bold=True)
        else:
            s.text(X(1), y + 174, "the response arrives, but can't run", 15,
                   COL["red"][2], "middle")
        if end:
            s.text(X(3) + 10, y + 138, end, 16, COL["red"][2], bold=True)
        s.playhead(X(-0.5), X(4.5), y + 48, y + 160, 0.2, 8.6)
        t_resp = 0.2 + 1.5 / 5 * 8.4
        s.anim.append(
            f'<circle cx="{X(1)}" cy="{y + 132}" r="20" fill="none" '
            f'stroke="{COL[rc][2]}" stroke-width="4" opacity="0">'
            f'{s._window(t_resp, t_resp + 0.8)}</circle>')
    for t in range(0, 5):
        s.text(X(t), 915, f"{t} s", 17, "#94a3b8", "middle")
    s.text(50, 915, "time since the request", 17, "#94a3b8")
    s.save("call-from-callback-timeline.svg")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    executor_threads()
    interaction(fixed=False)
    interaction(fixed=True)
    timeline()
