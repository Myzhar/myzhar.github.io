#!/usr/bin/env python3
"""Generate the header/teaser images of the ROS 2 tutorials.

Every image is 1600x900: the ROS 2 logo, the tutorial title in glowing
text, and a background drawing of the tutorial's subject, each tutorial
with its own hue.

Usage:  python3 _scripts/ros2-teasers/make_teasers.py [slug ...]
Needs:  inkscape, ImageMagick (convert), Pillow, the Ubuntu fonts.
Writes: assets/images/ros2/<file>.jpg (the SVG sources go to /tmp unless
        --keep-svg DIR is given).
"""
import colorsys
import os
import re
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape

from PIL import ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(ROOT, "assets", "images", "ros2")
LOGO_SVG = os.path.join(OUT_DIR, "ROS2_TM_Color.svg")
FONT_FILE = "/usr/share/fonts/truetype/ubuntu/Ubuntu[wdth,wght].ttf"

W, H = 1600, 900
TITLE_FONT = "Ubuntu"
MONO = "Ubuntu Mono"


# --------------------------------------------------------------------------
# colour and text helpers
# --------------------------------------------------------------------------
def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, l, s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


_font = ImageFont.truetype(FONT_FILE, 100)
_font.set_variation_by_name("Bold")


def text_width(s, size):
    return _font.getlength(s) * size / 100.0


def logo_paths():
    src = open(LOGO_SVG, encoding="utf-8").read()
    ds = re.findall(r'<path[^>]*?\sd="([^"]+)"', src, re.S)
    return ds[:-2]  # drop the two TM glyphs


LOGO = logo_paths()


class Art:
    """Small SVG builder for the drawing in the background."""

    def __init__(self, c):
        self.c = c
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=26, fill=None, anchor="start", font=MONO,
             weight="normal", opacity=1.0):
        fill = fill or self.c["light"]
        self.add(
            f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'opacity="{opacity}" xml:space="preserve">{escape(s)}</text>')

    def box(self, x, y, w, h, label=None, size=26, rx=14, fill_op=0.10,
            stroke=None, dash=None, sw=3, label_fill=None, font=MONO):
        stroke = stroke or self.c["accent"]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{self.c["accent"]}" fill-opacity="{fill_op}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>')
        if label:
            self.text(x + w / 2, y + h / 2 + size * 0.35, label, size,
                      label_fill, "middle", font)

    def line(self, x1, y1, x2, y2, arrow=True, dash=None, sw=3, op=1.0,
             both=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = ' marker-end="url(#arr)"' if arrow else ""
        if both:
            m += ' marker-start="url(#arrs)"'
        self.add(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{self.c["accent"]}" stroke-width="{sw}" '
            f'opacity="{op}"{d}{m}/>')

    def path(self, d, arrow=True, dash=None, sw=3, op=1.0):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        m = ' marker-end="url(#arr)"' if arrow else ""
        self.add(
            f'<path d="{d}" fill="none" stroke="{self.c["accent"]}" '
            f'stroke-width="{sw}" opacity="{op}"{da}{m}/>')

    def circle(self, x, y, r, fill_op=0.15, sw=3, label=None, size=24):
        self.add(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.c["accent"]}" '
            f'fill-opacity="{fill_op}" stroke="{self.c["accent"]}" '
            f'stroke-width="{sw}"/>')
        if label:
            self.text(x, y + size * 0.35, label, size, None, "middle")

    def terminal(self, x, y, w, lines, size=26, title=None, lh=1.45):
        h = 56 + len(lines) * size * lh + 12
        self.box(x, y, w, h, rx=16, fill_op=0.08)
        self.add(f'<line x1="{x}" y1="{y + 40}" x2="{x + w}" y2="{y + 40}" '
                 f'stroke="{self.c["accent"]}" stroke-width="2" opacity="0.6"/>')
        for i in range(3):
            self.add(f'<circle cx="{x + 24 + i * 24}" cy="{y + 20}" r="7" '
                     f'fill="{self.c["accent"]}" opacity="{0.9 - i * 0.25}"/>')
        if title:
            self.text(x + w / 2, y + 28, title, 20, self.c["dim2"], "middle")
        for i, ln in enumerate(lines):
            fill = self.c["white"] if ln.startswith("$") else self.c["light"]
            self.text(x + 24, y + 56 + size + i * size * lh - 6, ln, size,
                      fill)
        return h

    def svg(self):
        return "\n".join(self.parts)


# --------------------------------------------------------------------------
# one drawing per tutorial: band y 470..880, full width
# --------------------------------------------------------------------------
def art_understanding(a):
    # a ROS 2 computation graph: nodes (ellipses) linked by topics (boxes)
    nodes = {"camera": (190, 560), "detector": (620, 560),
             "planner": (1040, 560), "controller": (1420, 700),
             "lidar": (190, 810), "slam": (620, 810), "nav2": (1040, 810)}
    for name, (x, y) in nodes.items():
        a.add(f'<ellipse cx="{x}" cy="{y}" rx="110" ry="42" '
              f'fill="{a.c["accent"]}" fill-opacity="0.14" '
              f'stroke="{a.c["accent"]}" stroke-width="3"/>')
        a.text(x, y + 9, "/" + name, 26, a.c["white"], "middle")
    topics = [("camera", "detector", "/image"),
              ("detector", "planner", "/objects"),
              ("lidar", "slam", "/scan"), ("slam", "nav2", "/map")]
    for s, d, t in topics:
        (x1, y1), (x2, y2) = nodes[s], nodes[d]
        mx = (x1 + x2) / 2
        a.line(x1 + 112, y1, mx - 78, y2, False)
        a.box(mx - 78, y1 - 22, 156, 44, t, 22, rx=8, fill_op=0.05)
        a.line(mx + 78, y1, x2 - 118, y2)
    a.path("M 1150 560 C 1300 560 1420 600 1420 650")
    a.path("M 1150 810 C 1300 810 1420 800 1420 750")
    a.text(1300, 595, "/cmd_vel", 22, a.c["light"], "middle")
    a.path("M 1040 605 L 1040 760", dash="10 8")
    a.text(1060, 690, "action", 22, a.c["light"])


def art_installing(a):
    a.terminal(250, 480, 1100, [
        "$ sudo apt update && sudo apt install ros-jazzy-desktop",
        "Unpacking ros-jazzy-rclcpp ...",
        "Setting up ros-jazzy-desktop ...",
        "",
        "$ source /opt/ros/jazzy/setup.bash",
        "$ printenv ROS_DISTRO",
        "",
    ], size=27, title="ubuntu@robot: ~")
    # progress bar on the empty line
    x, y = 274, 480 + 56 + 3 * 27 * 1.45 + 4
    a.add(f'<rect x="{x}" y="{y}" width="700" height="22" rx="11" '
          f'fill="none" stroke="{a.c["accent"]}" stroke-width="2"/>')
    a.add(f'<rect x="{x + 4}" y="{y + 4}" width="560" height="14" rx="7" '
          f'fill="{a.c["accent"]}"/>')
    a.text(x + 720, y + 20, "80%", 24, a.c["white"])
    a.text(274, 480 + 56 + 27 + 6 * 27 * 1.45 - 6, "jazzy", 27,
           a.c["light"])
    for i, (d, y) in enumerate([("Humble", 540), ("Jazzy", 650),
                                ("Lyrical", 760)]):
        a.box(40, y, 170, 70, d, 30, rx=35, fill_op=0.16 if i == 1 else 0.06,
              font=TITLE_FONT)
        a.box(1390, y, 170, 70, ["22.04", "24.04", "26.04"][i], 30, rx=35,
              fill_op=0.16 if i == 1 else 0.06, font=TITLE_FONT)


def art_starting(a):
    a.terminal(50, 490, 660, [
        "$ ros2 run demo_nodes_cpp talker",
        "[INFO] [talker]: Publishing: 'Hello World: 1'",
        "[INFO] [talker]: Publishing: 'Hello World: 2'",
        "[INFO] [talker]: Publishing: 'Hello World: 3'",
        "^C[INFO] [rclcpp]: signal_handler(signum=2)",
    ], size=24, title="terminal 1")
    a.terminal(890, 490, 660, [
        "$ ros2 run demo_nodes_cpp listener",
        "[INFO] [listener]: I heard: [Hello World: 1]",
        "[INFO] [listener]: I heard: [Hello World: 2]",
        "[INFO] [listener]: I heard: [Hello World: 3]",
        "",
    ], size=24, title="terminal 2")
    a.line(722, 650, 878, 650, sw=4)
    a.text(800, 632, "/chatter", 22, a.c["light"], "middle")
    a.text(800, 830,
           "$ ros2 launch test_launch_pkg talker_listener.launch.py", 28,
           a.c["white"], "middle")


def art_workspaces(a):
    tree = ["ros2_ws/", "├── src/", "│   ├── my_cpp_pkg/",
            "│   │   ├── package.xml", "│   │   └── CMakeLists.txt",
            "│   └── my_py_pkg/", "├── build/", "├── install/", "└── log/"]
    for i, t in enumerate(tree):
        a.text(90, 520 + i * 40, t, 29,
               a.c["white"] if i == 0 else a.c["light"])
    # underlay / overlay layers
    for i, (lbl, sub) in enumerate([("overlay", "~/ros2_ws/install"),
                                    ("underlay", "/opt/ros/jazzy")]):
        y = 520 + i * 130
        a.add(f'<path d="M 760 {y + 100} L 820 {y} L 1520 {y} '
              f'L 1460 {y + 100} Z" fill="{a.c["accent"]}" '
              f'fill-opacity="{0.20 - i * 0.08}" stroke="{a.c["accent"]}" '
              f'stroke-width="3"/>')
        a.text(1140, y + 46, lbl, 34, a.c["white"], "middle", TITLE_FONT,
               "bold")
        a.text(1140, y + 82, sub, 24, a.c["light"], "middle")
    a.text(760, 850, "$ colcon build --symlink-install", 30, a.c["white"])


def art_pubsub(a):
    a.box(50, 610, 320, 110, None)
    a.text(210, 655, "Publisher · C++", 32, a.c["white"], "middle",
           TITLE_FONT, "bold")
    a.text(210, 693, "/temperature_publisher", 22, a.c["light"], "middle")
    a.box(560, 630, 420, 70, "/cpu_temperature", 30, rx=35, fill_op=0.05)
    a.line(372, 665, 552, 665, sw=4)
    for i, v in enumerate(["41.5", "42.0", "42.5"]):
        a.box(396 + i * 50, 612, 40, 30, None, rx=6, fill_op=0.5)
    for j, (y, lang) in enumerate([(520, "C++"), (720, "Python")]):
        a.box(1210, y, 350, 110, None)
        a.text(1385, y + 45, "Subscriber · " + lang, 32, a.c["white"],
               "middle", TITLE_FONT, "bold")
        a.text(1385, y + 83, "/temperature_subscriber", 22, a.c["light"],
               "middle")
        a.path(f"M 982 665 C 1100 665 1100 {y + 55} 1202 {y + 55}", sw=4)
    a.text(70, 800, "create_publisher<sensor_msgs::msg::Temperature>(", 23,
           a.c["light"], opacity=0.85)
    a.text(70, 832, "    \"cpu_temperature\", 10)", 23, a.c["light"],
           opacity=0.85)
    a.text(70, 545, "$ ros2 topic echo /cpu_temperature", 26, a.c["white"])


def art_middleware(a):
    rows = [(["rclcpp", "rclpy"], 0.08), (["rcl"], 0.10), (["rmw"], 0.18),
            (["Fast DDS", "Cyclone DDS", "Connext", "Zenoh"], 0.10)]
    y = 490
    for labels, op in rows:
        n = len(labels)
        total, gap = 900, 20
        w = (total - gap * (n - 1)) / n
        for i, l in enumerate(labels):
            a.box(350 + i * (w + gap), y, w, 72, l, 32, rx=10, fill_op=op,
                  font=TITLE_FONT, label_fill=a.c["white"])
        if y < 760:
            a.line(800, y + 74, 800, y + 96, sw=3)
        y += 100
    a.text(330, 534, "client libs", 22, a.c["light"], "end")
    a.text(330, 738, "RMW layer", 22, a.c["light"], "end")
    a.text(330, 838, "middleware", 22, a.c["light"], "end")
    # network mesh on the sides
    import random
    rnd = random.Random(7)
    for side in (0, 1):
        pts = [(rnd.randint(25, 175) + side * 1400, rnd.randint(490, 870))
               for _ in range(9)]
        for i, p in enumerate(pts):
            for q in pts[i + 1:i + 3]:
                a.line(p[0], p[1], q[0], q[1], False, sw=1.5, op=0.6)
            a.circle(p[0], p[1], 7, 0.8, 2)


def art_parameters(a):
    yaml = ["/camera_driver:", "  ros__parameters:", "    rate_hz: 30",
            "    frame_id: \"camera_link\"", "    exposure: 0.6",
            "    auto_white_balance: true"]
    a.box(60, 490, 640, 330, None, rx=16, fill_op=0.06)
    a.text(84, 525, "params.yaml", 22, a.c["dim2"])
    for i, t in enumerate(yaml):
        a.text(90, 580 + i * 42, t, 30, a.c["white"] if ":" == t[-1]
               else a.c["light"])
    # dynamic reconfigure: sliders and a toggle
    for i, (lbl, frac) in enumerate([("rate_hz", 0.5), ("exposure", 0.6)]):
        y = 540 + i * 100
        a.text(800, y, lbl, 28, a.c["white"])
        a.add(f'<line x1="800" y1="{y + 30}" x2="1500" y2="{y + 30}" '
              f'stroke="{a.c["accent"]}" stroke-width="4" opacity="0.4"/>')
        a.add(f'<line x1="800" y1="{y + 30}" x2="{800 + 700 * frac}" '
              f'y2="{y + 30}" stroke="{a.c["accent"]}" stroke-width="6"/>')
        a.circle(800 + 700 * frac, y + 30, 16, 0.9, 3)
    a.text(800, 740, "auto_white_balance", 28, a.c["white"])
    a.add(f'<rect x="1400" y="712" width="100" height="44" rx="22" '
          f'fill="{a.c["accent"]}" fill-opacity="0.5" '
          f'stroke="{a.c["accent"]}" stroke-width="3"/>')
    a.circle(1476, 734, 16, 0.95, 2)
    a.text(800, 840, "$ ros2 param set /camera_driver rate_hz 60", 28,
           a.c["white"])


def art_namespaces(a):
    a.box(700, 490, 200, 60, "/", 34, rx=30, font=TITLE_FONT)
    robots = [(380, "/robot1"), (1220, "/robot2")]
    for rx_, rn in robots:
        a.path(f"M 800 552 C 800 590 {rx_} 570 {rx_} 606")
        a.box(rx_ - 120, 610, 240, 60, rn, 30, rx=30)
        for k, child in enumerate(["camera", "lidar"]):
            cx = rx_ - 170 + k * 340
            a.path(f"M {rx_} 672 C {rx_} 700 {cx} 690 {cx} 720")
            a.box(cx - 100, 724, 200, 54, child, 26, rx=10, fill_op=0.06)
    a.text(800, 830, "/robot1/camera/image_raw   /robot2/lidar/scan", 28,
           a.c["white"], "middle")
    a.text(800, 872, "--ros-args -r __ns:=/robot1 -r __node:=front_camera",
           24, a.c["light"], "middle", opacity=0.85)


def art_services(a):
    # service
    a.text(400, 505, "SERVICE", 26, a.c["white"], "middle", TITLE_FONT, "bold")
    a.box(60, 540, 220, 90, "client", 30)
    a.box(520, 540, 220, 90, "server", 30)
    a.line(284, 568, 512, 568, sw=4)
    a.text(398, 556, "request", 22, a.c["light"], "middle")
    a.line(516, 604, 288, 604, sw=4)
    a.text(398, 630, "response", 22, a.c["light"], "middle")
    a.text(400, 700, "$ ros2 service call /check_sensor", 24, a.c["light"],
           "middle")
    a.text(400, 735, "std_srvs/srv/Trigger", 24, a.c["light"], "middle")
    # action
    a.text(1200, 505, "ACTION", 26, a.c["white"], "middle", TITLE_FONT, "bold")
    a.box(860, 540, 220, 200, "client", 30)
    a.box(1320, 540, 220, 200, "server", 30)
    for i, (lbl, right) in enumerate([("goal", True), ("feedback", False),
                                      ("result", False)]):
        y = 580 + i * 60
        if right:
            a.line(1084, y, 1312, y, sw=4)
        else:
            a.line(1316, y, 1088, y, sw=4, dash="10 6" if i == 1 else None)
        a.text(1200, y - 12, lbl, 22, a.c["light"], "middle")
    a.add(f'<rect x="1000" y="790" width="400" height="26" rx="13" '
          f'fill="none" stroke="{a.c["accent"]}" stroke-width="2"/>')
    a.add(f'<rect x="1004" y="794" width="250" height="18" rx="9" '
          f'fill="{a.c["accent"]}"/>')
    a.text(1420, 812, "62%", 24, a.c["white"])
    a.text(1200, 860, "$ ros2 action send_goal --feedback /stress_test",
           24, a.c["light"], "middle")


def art_interfaces(a):
    # three interface files: a message, a service and an action
    files = [
        ("CpuStatus.msg", ".msg", [
            "uint8 LEVEL_WARN=1",
            "std_msgs/Header header",
            "uint16 core_count",
            "float32[] core_load",
            "float64 temperature",
            "uint8 level 0",
            "string<=64 message"]),
        ("SetCpuLimits.srv", ".srv", [
            "float64 warn_temperature 70.0",
            "float64 error_temperature 85.0",
            "---",
            "bool success",
            "string message",
            "CpuStatus status"]),
        ("StressTest.action", ".action", [
            "float64 duration",
            "---",
            "float64 max_temperature",
            "float64 elapsed",
            "---",
            "float64 temperature",
            "float64 elapsed"]),
    ]
    w, h, gap, y = 480, 380, 40, 486
    x0 = (W - 3 * w - 2 * gap) / 2
    for i, (name, ext, lines) in enumerate(files):
        x = x0 + i * (w + gap)
        f = 46  # folded corner
        a.add(f'<path d="M {x} {y} L {x + w - f} {y} L {x + w} {y + f} '
              f'L {x + w} {y + h} L {x} {y + h} Z" fill="{a.c["accent"]}" '
              f'fill-opacity="0.08" stroke="{a.c["accent"]}" '
              f'stroke-width="3" stroke-linejoin="round"/>')
        a.add(f'<path d="M {x + w - f} {y} L {x + w - f} {y + f} '
              f'L {x + w} {y + f}" fill="{a.c["accent"]}" fill-opacity="0.25" '
              f'stroke="{a.c["accent"]}" stroke-width="3" '
              f'stroke-linejoin="round"/>')
        a.text(x + 26, y + 40, name, 26, a.c["white"], font=TITLE_FONT,
               weight="bold")
        a.add(f'<line x1="{x}" y1="{y + 62}" x2="{x + w}" y2="{y + 62}" '
              f'stroke="{a.c["accent"]}" stroke-width="2" opacity="0.6"/>')
        ly = y + 104
        for ln in lines:
            if ln == "---":
                a.add(f'<line x1="{x + 26}" y1="{ly - 14}" x2="{x + w - 26}" '
                      f'y2="{ly - 14}" stroke="{a.c["accent"]}" '
                      f'stroke-width="2" stroke-dasharray="10 8"/>')
                ly += 30
                continue
            a.text(x + 26, ly, ln, 23, a.c["light"])
            ly += 38
        # file type badge in the bottom right corner
        bw = text_width(ext, 30) + 36
        a.box(x + w - bw - 20, y + h - 66, bw, 48, ext, 30, rx=24,
              fill_op=0.22, font=TITLE_FONT, label_fill=a.c["white"])


def art_launch(a):
    code = ["def generate_launch_description():",
            "    namespace = LaunchConfiguration('namespace')",
            "    return LaunchDescription([",
            "        DeclareLaunchArgument('namespace',",
            "            default_value='demo_namespace'),",
            "        Node(package='demo_nodes_cpp',",
            "             executable='talker', namespace=namespace),",
            "    ])"]
    a.box(50, 480, 880, 390, None, rx=16, fill_op=0.06)
    a.text(74, 512, "talker_listener_adv.launch.py", 22, a.c["dim2"])
    for i, t in enumerate(code):
        a.text(74, 560 + i * 40, t, 26,
               a.c["white"] if i in (0, 3) else a.c["light"])
    a.box(1000, 500, 540, 64, None, rx=12, fill_op=0.10)
    a.text(1020, 541, "$ ros2 launch test_launch_pkg", 26, a.c["white"])
    a.text(1020, 600, "   namespace:=custom_namespace", 26, a.c["white"])
    for i, n in enumerate(["/custom_namespace/talker",
                           "/custom_namespace/listener"]):
        y = 650 + i * 76
        a.path(f"M 1060 616 L 1060 {y + 28} L 1110 {y + 28}", sw=3)
        a.box(1116, y, 420, 56, n, 26, rx=10)


def art_composition(a):
    a.box(130, 500, 1340, 300, None, rx=22, fill_op=0.05, dash="16 10")
    a.text(160, 545, "/my_container  ·  component_container  ·  1 process",
           28, a.c["white"])
    names = [("TalkerComponent", 0.16), ("ListenerComponent", 0.16),
             ("+ load", 0.0)]
    for i, (lbl, op) in enumerate(names):
        x = 190 + i * 450
        a.box(x, 600, 320, 140, None, rx=14, fill_op=op,
              dash="10 8" if op == 0 else None)
        a.text(x + 160, 660, lbl, 30, a.c["white"], "middle", TITLE_FONT,
               "bold")
        a.text(x + 160, 705, "composition_demo" if op else "next component",
               22, a.c["light"], "middle")
        if i == 0:
            a.line(x + 324, 670, x + 444, 670, sw=5)
            a.text(x + 384, 650, "zero-copy", 20, a.c["light"], "middle")
    a.text(800, 860, "$ ros2 component load /my_container composition_demo "
           "composition_demo::TalkerComponent", 24, a.c["light"], "middle")


def art_lifecycle(a):
    states = {"Unconfigured": (230, 600), "Inactive": (800, 600),
              "Active": (1370, 600), "Finalized": (800, 810)}
    for s, (x, y) in states.items():
        a.box(x - 150, y - 42, 300, 84, s, 32, rx=42,
              fill_op=0.22 if s == "Active" else 0.08, font=TITLE_FONT,
              label_fill=a.c["white"])
    a.path("M 382 585 L 642 585")
    a.text(512, 570, "configure", 22, a.c["light"], "middle")
    a.path("M 646 618 L 386 618")
    a.text(512, 650, "cleanup", 22, a.c["light"], "middle")
    a.path("M 952 585 L 1212 585")
    a.text(1082, 570, "activate", 22, a.c["light"], "middle")
    a.path("M 1216 618 L 956 618")
    a.text(1082, 650, "deactivate", 22, a.c["light"], "middle")
    for x0 in (230, 800, 1370):
        a.path(f"M {x0} 646 C {x0} 760 {700 if x0 < 800 else 900 if x0 > 800 else 800} 780 "
               f"{650 if x0 < 800 else 950 if x0 > 800 else 800} {800 if x0 != 800 else 762}",
               dash="8 8", sw=2)
    a.text(450, 760, "shutdown", 22, a.c["light"], "middle")
    a.box(560, 482, 480, 52, "nav2_lifecycle_manager", 26, rx=10,
          fill_op=0.05, dash="8 6", sw=2)


def art_qos(a):
    rows = [("Reliability", "RELIABLE", "BEST_EFFORT", True),
            ("Durability", "VOLATILE", "TRANSIENT_LOCAL", False),
            ("Liveliness", "AUTOMATIC", "AUTOMATIC", True),
            ("Deadline", "100 ms", "200 ms", True)]
    a.box(60, 490, 560, 380, None, rx=16, fill_op=0.08)
    a.box(980, 490, 560, 380, None, rx=16, fill_op=0.08)
    a.text(340, 535, "Publisher · offered QoS", 28, a.c["white"], "middle",
           TITLE_FONT, "bold")
    a.text(1260, 535, "Subscriber · requested QoS", 28, a.c["white"],
           "middle", TITLE_FONT, "bold")
    for i, (pol, off, req, ok) in enumerate(rows):
        y = 610 + i * 70
        a.text(90, y, pol, 26, a.c["light"])
        a.text(590, y, off, 26, a.c["white"], "end")
        a.text(1010, y, pol, 26, a.c["light"])
        a.text(1510, y, req, 26, a.c["white"], "end")
        a.line(640, y - 9, 960, y - 9, False, dash="6 8", sw=2, op=0.7)
        a.circle(800, y - 9, 24, 0.25 if ok else 0.05, 3)
        a.text(800, y + 1, "✓" if ok else "✗", 30, a.c["white"], "middle",
               "DejaVu Sans", "bold")


def art_multimachine(a):
    # laptop
    a.box(90, 520, 330, 210, None, rx=12, fill_op=0.10)
    a.add(f'<path d="M 50 742 L 460 742 L 430 772 L 80 772 Z" '
          f'fill="{a.c["accent"]}" fill-opacity="0.25" '
          f'stroke="{a.c["accent"]}" stroke-width="3"/>')
    a.text(255, 590, "laptop", 30, a.c["white"], "middle", TITLE_FONT, "bold")
    a.text(255, 640, "ROS_DOMAIN_ID=42", 24, a.c["light"], "middle")
    a.text(255, 680, "/rviz2", 24, a.c["light"], "middle")
    # robot
    a.box(1180, 540, 340, 200, None, rx=20, fill_op=0.10)
    a.add(f'<rect x="1310" y="500" width="80" height="40" rx="8" '
          f'fill="{a.c["accent"]}" fill-opacity="0.3" '
          f'stroke="{a.c["accent"]}" stroke-width="3"/>')
    for x in (1240, 1460):
        a.circle(x, 760, 34, 0.2, 3)
    a.text(1350, 600, "robot", 30, a.c["white"], "middle", TITLE_FONT, "bold")
    a.text(1350, 650, "ROS_DOMAIN_ID=42", 24, a.c["light"], "middle")
    a.text(1350, 690, "/lidar_driver", 24, a.c["light"], "middle")
    # network and discovery waves
    a.box(720, 600, 160, 80, "Wi-Fi", 28, rx=12, font=TITLE_FONT)
    a.line(470, 640, 712, 640, both=True, sw=4, dash="14 8")
    a.line(888, 640, 1172, 640, both=True, sw=4, dash="14 8")
    for r in (60, 100, 140):
        a.add(f'<path d="M {800 - r} 590 A {r} {r} 0 0 1 {800 + r} 590" '
              f'fill="none" stroke="{a.c["accent"]}" stroke-width="3" '
              f'opacity="{1.1 - r / 160}"/>')
    a.text(800, 800, "discovery · multicast 239.255.0.1", 26, a.c["light"],
           "middle")
    a.text(800, 850, "$ ros2 multicast receive", 26, a.c["white"], "middle")


def art_diagnostics(a):
    # four status lights, one per diagnostic level, above a monitor tree
    lights = [("OK", "0"), ("WARN", "1"), ("ERROR", "2"), ("STALE", "3")]
    r, y, step = 56, 545, 300
    x0 = 800 - 1.5 * step
    for i, (name, value) in enumerate(lights):
        x = x0 + i * step
        stale = name == "STALE"
        a.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{a.c["accent"]}" '
              f'fill-opacity="{0.06 if stale else 0.12 + 0.1 * i}" '
              f'stroke="{a.c["accent"]}" stroke-width="4"'
              f'{" stroke-dasharray=" + chr(34) + "12 10" + chr(34) if stale else ""}/>')
        if name == "OK":
            a.path(f"M {x - 24} {y + 2} L {x - 6} {y + 22} L {x + 26} {y - 20}",
                   arrow=False, sw=9)
        elif name == "WARN":
            a.text(x, y + 26, "!", 74, a.c["white"], "middle", TITLE_FONT, "bold")
        elif name == "ERROR":
            a.path(f"M {x - 22} {y - 22} L {x + 22} {y + 22} "
                   f"M {x + 22} {y - 22} L {x - 22} {y + 22}", arrow=False, sw=9)
        else:
            a.text(x, y + 26, "?", 74, a.c["light"], "middle", TITLE_FONT, "bold")
        a.text(x + 4, y + r + 46, f"{name} = {value}", 30, a.c["white"], "middle")
    # the aggregated tree, as rqt_robot_monitor shows it
    a.box(330, 700, 940, 170, rx=16, fill_op=0.08)
    rows = [("Robot", "Warning", 0), ("Computer", "Warning", 1),
            ("CPU temperature", "CPU hot", 2), ("Disk space", "OK", 2)]
    for i, (name, msg, depth) in enumerate(rows):
        ty = 742 + i * 36
        a.text(370 + depth * 44, ty, ("└ " if depth else "") + name, 26,
               a.c["white"] if i == 2 else a.c["light"])
        a.text(1230, ty, msg, 26, a.c["light"], "end")



def art_executors(a):
    # the same callbacks on one thread and on three threads
    def lane(y, label, bars):
        a.text(70, y + 38, label, 26, a.c["light"])
        a.line(250, y + 29, 1530, y + 29, arrow=False, sw=2, op=0.4)
        for x, w, t, op in bars:
            a.box(x, y, w, 58, t, 24, rx=10, fill_op=op, label_fill=a.c["white"])
    a.text(70, 510, "SingleThreadedExecutor", 26, a.c["white"], font=TITLE_FONT,
           weight="bold")
    lane(528, "thread 1", [(250, 140, "timer", 0.35),
                           (400, 720, "waiting for the response ...", 0.10),
                           (1130, 140, "timer", 0.35),
                           (1280, 220, "response", 0.35)])
    a.text(70, 650, "MultiThreadedExecutor + callback groups", 26, a.c["white"],
           font=TITLE_FONT, weight="bold")
    lane(668, "thread 1", [(250 + i * 220, 140, "timer", 0.35) for i in range(6)])
    lane(738, "thread 2", [(400, 500, "waiting ...", 0.10)])
    lane(808, "thread 3", [(680, 220, "response", 0.35)])


# --------------------------------------------------------------------------
# tutorial list: (output file, hue, title lines, drawing)
# --------------------------------------------------------------------------
TUTORIALS = [
    ("understanding-ros2", 228, ["Understanding ROS 2"], art_understanding),
    ("installing-ros2", 80, ["Install ROS 2 on Ubuntu:",
                             "Jazzy, Lyrical and Humble"], art_installing),
    ("starting-ros2-nodes", 182, ["Starting ROS 2 Nodes"], art_starting),
    ("ros2-workspaces-packages-colcon", 112,
     ["ROS 2 Workspaces, Packages", "and colcon Explained"], art_workspaces),
    ("ros2-publisher-subscriber", 28,
     ["ROS 2 Publisher and Subscriber", "in C++ and Python"], art_pubsub),
    ("understanding-ros2-middleware", 2,
     ["ROS 2 Middleware Explained:", "DDS, Zenoh and RMW"], art_middleware),
    ("configure-ros2-nodes", 305,
     ["ROS 2 Parameters:", "YAML Files and Dynamic Reconfigure"],
     art_parameters),
    ("understanding-ros2-node-names-namespaces", 52,
     ["ROS 2 Namespaces and", "Node Names Explained"], art_namespaces),
    ("ros2-services-actions", 278,
     ["ROS 2 Services and Actions", "in C++ and Python"], art_services),
    ("ros2-custom-interfaces", 66,
     ["ROS 2 Custom Messages,", "Services and Actions"], art_interfaces),
    ("python-launch-explained", 333,
     ["ROS 2 Python Launch Files", "and Launch Arguments"], art_launch),
    ("ros2-node-composition-explained", 140,
     ["ROS 2 Composable Nodes", "and Component Containers"], art_composition),
    ("ros2-lifecycle-nodes", 252,
     ["ROS 2 Lifecycle Nodes and the", "Nav2 Lifecycle Manager"],
     art_lifecycle),
    ("understanding-ros2-qos", 160,
     ["ROS 2 QoS Profiles and", "Compatibility Explained"], art_qos),
    ("ros2-multi-machine-networking", 202,
     ["ROS 2 on Multiple Machines:", "ROS_DOMAIN_ID and Discovery"],
     art_multimachine),
    ("ros2-diagnostics", 40,
     ["ROS 2 Diagnostics:", "Monitor the Health of Your Robot"],
     art_diagnostics),
    ("ros2-executors-callback-groups", 352,
     ["ROS 2 Executors and Callback", "Groups: Avoid Deadlocks"], art_executors),
]


def build_svg(hue, lines, art_fn):
    # blues and violets look darker than other hues at the same lightness
    lift = 0.08 if 210 <= hue <= 290 else 0.0
    c = {"accent": hsl(hue, 1.0, 0.58 + lift), "light": hsl(hue, 1.0, 0.80 + lift / 2),
         "white": hsl(hue, 1.0, 0.94), "dim2": hsl(hue, 0.6, 0.65),
         "bg": hsl(hue, 0.65, 0.10), "bg2": hsl(hue, 0.5, 0.03)}
    a = Art(c)
    art_fn(a)

    # title sizing: same size for all lines, fit to 1440 px
    size = 150 if len(lines) == 1 else 108
    widest = max(text_width(t, size) for t in lines)
    if widest > 1440:
        size = size * 1440 / widest
    lh = size * 1.12
    y0 = 300 if len(lines) == 1 else 245
    title = []
    for i, t in enumerate(lines):
        y = y0 + i * lh
        fill = c["white"] if i == 0 else c["light"]
        title.append(
            f'<text x="800" y="{y:.1f}" font-family="{TITLE_FONT}" '
            f'font-weight="bold" font-size="{size:.1f}" text-anchor="middle" '
            f'fill="{c["accent"]}" stroke="{c["accent"]}" stroke-width="6" '
            f'filter="url(#tglow)" xml:space="preserve">{escape(t)}</text>')
        title.append(
            f'<text x="800" y="{y:.1f}" font-family="{TITLE_FONT}" '
            f'font-weight="bold" font-size="{size:.1f}" text-anchor="middle" '
            f'fill="{fill}" xml:space="preserve">{escape(t)}</text>')

    s = 0.62
    lx = 800 - (30 + 455) / 2 * s
    logo = "".join(f'<path d="{d}"/>' for d in LOGO)

    # faint dot grid for texture
    grid = []
    for gx in range(20, W, 40):
        for gy in range(20, H, 40):
            grid.append(f'<circle cx="{gx}" cy="{gy}" r="1.6"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <radialGradient id="bg" cx="50%" cy="38%" r="75%">
    <stop offset="0%" stop-color="{c["bg"]}"/>
    <stop offset="100%" stop-color="{c["bg2"]}"/>
  </radialGradient>
  <radialGradient id="halo" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c["accent"]}" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="{c["accent"]}" stop-opacity="0"/>
  </radialGradient>
  <filter id="tglow" x="-20%" y="-60%" width="140%" height="220%">
    <feGaussianBlur stdDeviation="14"/>
  </filter>
  <filter id="glow" x="-5%" y="-5%" width="110%" height="110%">
    <feGaussianBlur in="SourceGraphic" stdDeviation="5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="lglow" x="-20%" y="-40%" width="140%" height="180%">
    <feGaussianBlur in="SourceGraphic" stdDeviation="9" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
    <path d="M0,0 L10,5 L0,10 z" fill="{c["accent"]}"/>
  </marker>
  <marker id="arrs" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="5" markerHeight="5" orient="auto">
    <path d="M10,0 L0,5 L10,10 z" fill="{c["accent"]}"/>
  </marker>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g fill="{c["accent"]}" opacity="0.10">{"".join(grid)}</g>
<ellipse cx="800" cy="{y0 - size * 0.3 + (len(lines) - 1) * lh / 2:.0f}" rx="820" ry="260" fill="url(#halo)"/>
<g opacity="0.78" filter="url(#glow)">
{a.svg()}
</g>
<g transform="translate({lx:.1f},40) scale({s})" fill="{c["accent"]}" filter="url(#lglow)">{logo}</g>
{"".join(title)}
</svg>
'''


def main(argv):
    keep = None
    if "--keep-svg" in argv:
        i = argv.index("--keep-svg")
        keep = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
        os.makedirs(keep, exist_ok=True)
    wanted = set(argv)
    tmp = keep or tempfile.mkdtemp()
    for name, hue, lines, fn in TUTORIALS:
        if wanted and name not in wanted:
            continue
        svg_path = os.path.join(keep or tmp, name + ".svg")
        png_path = os.path.join(tmp, name + ".png")
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(build_svg(hue, lines, fn))
        subprocess.run(["inkscape", svg_path, "--export-type=png",
                        f"--export-filename={png_path}", "-w", str(W), "-h", str(H)],
                       check=True, capture_output=True)
        out = os.path.join(OUT_DIR, name + ".jpg")
        subprocess.run(["convert", png_path, "-strip", "-quality", "86",
                        "-sampling-factor", "4:2:0", out], check=True)
        print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
