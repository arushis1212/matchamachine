"""Independent cabinet placement study, negative space and stock checks. Stdlib only."""
from dataclasses import dataclass
from html import escape
from itertools import combinations
from pathlib import Path
import argparse
import xml.etree.ElementTree as ET

W, H = 545, 775  # AX 1059.000 mounting plate, coordinates from upper left
ROWS = (174, 400, 625)
OFFSET = 8  # test vertical registration uncertainty against the horizontal ducts
KERF = 3
TARGET_DEPTH = 230
SHEET = Path(__file__).with_suffix(".svg")


@dataclass(frozen=True)
class Box:
    name: str
    x: float
    y: float
    w: float
    h: float
    kind: str
    depth: float = 60

    @property
    def right(self):
        return self.x + self.w

    @property
    def bottom(self):
        return self.y + self.h

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def overlap(self, other):
        return (self.x < other.right and self.right > other.x
                and self.y < other.bottom and self.bottom > other.y)


def mounted(name, row, left, width, height, depth, kind):
    return Box(name, left, ROWS[row - 1] - height / 2, width, height, kind, depth)


RAILS = [mounted(f"R{i}{bay}", i, x, width, 35, 7.5, "rail")
         for i in range(1, 4) for bay, x, width in (("L", 70, 155), ("R", 285, 190))]
DUCTS = [
    Box("AC", 20, 20, 40, 735, "line"),
    Box("DC", 235, 20, 40, 735, "dc"),
    Box("SIG", 485, 20, 40, 735, "signal"),
    Box("D1", 150, 20, 80, 40, "dc"),
    Box("D2", 280, 20, 200, 40, "dc"),
    Box("D3", 65, 265, 165, 40, "line"),
    Box("D4", 280, 265, 200, 40, "dc"),
    Box("D5", 70, 495, 160, 40, "dc"),
    Box("D6", 280, 495, 200, 40, "signal"),
    Box("D7", 70, 715, 160, 40, "dc"),
    Box("D8", 280, 715, 200, 40, "signal"),
]
DEVICES = [
    mounted("IN", 1, 83, 54, 100, 110, "reserve"),
    mounted("PS", 1, 160, 48, 124, 127, "power"),
    mounted("F", 1, 297, 36, 100, 110, "reserve"),
    mounted("K1", 1, 356, 45, 58, 93, "power"),
    mounted("K2", 1, 416, 45, 58, 93, "power"),
    mounted("S1", 2, 82, 45, 101.4, 120, "logic"),
    mounted("I/O", 2, 127, 22.5, 101.4, 120, "future"),
    mounted("MM", 2, 149.5, 22.5, 101.4, 111, "future"),
    mounted("+35", 2, 172, 35, 101.4, 120, "spare"),
    mounted("LA", 2, 315, 45, 89.4, 104.8, "future"),
    mounted("LB", 2, 380, 45, 89.4, 104.8, "future"),
    mounted("24 V", 3, 82, 130, 100, 110, "reserve"),
    mounted("FIELD", 3, 298, 72, 100, 110, "reserve"),
    mounted("+88", 3, 375, 88, 100, 120, "spare"),
]
# Allow space for segregation hardware. No construction or insulation rating implied.
DIVIDER = Box("DIV", 64, 315, 4, 440, "line", 95)
STOCK = (
    ("Rail 01", tuple(rail.name for rail in RAILS)),
    ("Duct 01", ("AC", "DC", "D2", "D4", "D1")),
    ("Duct 02", ("SIG", "D3", "D5", "D7", "D6", "D8")),
)
SHAPES = {b.name: b for b in RAILS + DUCTS + DEVICES + [DIVIDER]}


def check():
    if len(SHAPES) != len(RAILS) + len(DUCTS) + len(DEVICES) + 1:
        raise ValueError("Duplicate name")
    for b in SHAPES.values():
        if b.x < 20 or b.y < 20 or b.right > W - 20 or b.bottom > H - 20:
            raise ValueError(f"Outside 20 mm margin: {b.name}")
    for items in (DUCTS + DEVICES + [DIVIDER], DUCTS + RAILS + [DIVIDER]):
        for a, b in combinations(items, 2):
            if a.overlap(b):
                raise ValueError(f"Collision: {a.name}, {b.name}")
    for b in DEVICES:
        if sum(r.x + 10 <= b.x and r.right - 10 >= b.right and r.cy == b.cy
               for r in RAILS) != 1:
            raise ValueError(f"Rail support or end allowance: {b.name}")
    # Check the nearest horizontal obstruction on each side. Treat the entire
    # Pilz group as one bank, including the unallocated expansion position.
    required = {"PS": (40, 20), "K1": (10, 10), "K2": (10, 10),
                "S1": (30, 30), "I/O": (30, 30), "MM": (30, 30), "+35": (30, 30),
                "LA": (20, 20), "LB": (20, 20)}
    gaps = {}
    for b in DEVICES:
        # Use full-width duct edges, even where a horizontal duct is interrupted.
        top = max(d.bottom for d in DUCTS if d.w > d.h and d.bottom <= b.cy)
        bottom = min(d.y for d in DUCTS if d.w > d.h and d.y >= b.cy)
        above, below = b.y - top - OFFSET, bottom - b.bottom - OFFSET
        minimum = required.get(b.name, (20, 20))
        if above < minimum[0] or below < minimum[1]:
            raise ValueError(f"Insufficient vertical gap: {b.name}")
        gaps[b.name] = (round(above, 1), round(below, 1))
    for left, right, required_gap in (("IN", "PS", 15), ("PS", "DC", 15),
                                      ("K1", "K2", 10), ("LA", "LB", 0),
                                      ("AC", "S1", 20), ("+35", "DC", 20)):
        if SHAPES[right].x - SHAPES[left].right < required_gap:
            raise ValueError(f"Insufficient lateral gap: {left}, {right}")
    depth = 7.5 + max(b.depth for b in DEVICES) + 50
    if depth > TARGET_DEPTH:
        raise ValueError("Insufficient depth reserve")
    names = [name for _, pieces in STOCK for name in pieces]
    if sorted(names) != sorted(b.name for b in RAILS + DUCTS):
        raise ValueError("Stock coverage")
    remnants = []
    for label, pieces in STOCK:
        left = 2000 - sum(max(SHAPES[n].w, SHAPES[n].h) + KERF for n in pieces)
        if left < 0:
            raise ValueError(f"Overlength {label}")
        remnants.append(left)
    return gaps, depth, remnants


INK, MUTED, RULE = "#173d36", "#496761", "#b8c8bf"
PAPER, WHITE, ACCENT = "#f7f6ef", "#ffffff", "#a84f22"
COLORS = {"power": "#a64c26", "logic": "#165245", "future": "#d5e7df",
          "spare": "#fffdf6", "reserve": "#ebece6", "rail": "#cbd5d0",
          "dc": "#d8e5e0", "line": "#f2dac7", "signal": "#dbe6ef"}


def draw():
    gaps, depth, remnants = check()
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1640" height="1300" '
           'viewBox="0 0 1640 1300" role="img" aria-labelledby="title desc">',
           '<title id="title">External protection cabinet, revision 04</title>',
           '<desc id="desc">Plate plan, rail and duct stock, reserved space for two '
           'temperature limiters. Dimensional study only.</desc>']

    def rect(x, y, w, h, fill, stroke="none", sw=1, r=0, dash="none"):
        svg.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" '
                   f'rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                   f'stroke-dasharray="{dash}"/>')

    def label(x, y, content, size=18, color=INK, weight=400, anchor="start", angle=0):
        svg.append(f'<text x="{x:g}" y="{y:g}" font-family="Arial, Helvetica, sans-serif" '
                   f'font-size="{size}" font-weight="{weight}" fill="{color}" '
                   f'text-anchor="{anchor}" transform="rotate({angle} {x:g} {y:g})">'
                   f'{escape(str(content))}</text>')

    def line(x, y, end_x, end_y, color=RULE, sw=1):
        svg.append(f'<path d="M{x:g} {y:g} L{end_x:g} {end_y:g}" '
                   f'stroke="{color}" stroke-width="{sw}"/>')

    def dim(x, y, length, vertical=False):
        x2, y2 = (x, y + length) if vertical else (x + length, y)
        line(x, y, x2, y2, MUTED)
        for u, v in ((x, y), (x2, y2)):
            line(u - 4, v + 4, u + 4, v - 4, MUTED, 1.4)
        label((x + x2)/2 - (8 if vertical else 0), (y + y2)/2 - (0 if vertical else 7),
              length, 15, MUTED, 700, "middle", -90 if vertical else 0)

    rect(0, 0, 1640, 1300, PAPER)
    label(62, 51, "MATCHA    /    04     •     MECHANICAL REVIEW", 18, ACCENT, 700)
    label(62, 109, "Independent control cabinet", 49, INK, 700)
    label(1570, 60, "RITTAL AX 1059.000", 22, INK, 700, "end")
    label(1570, 98, "800 H   ×   600 W   ×   400 D    /    mm", 22, MUTED, 400, "end")
    line(62, 142, 1570, 142, INK, 1.6)
    line(829, 172, 829, 1190)
    svg.append('<g transform="translate(111 214) scale(1.2)">')
    rect(0, 0, W, H, WHITE, INK, 1.5, 4)
    dim(0, -15, W)
    dim(-20, 0, H, True)
    for rail in RAILS:
        rect(rail.x, rail.y, rail.w, rail.h, COLORS["rail"], "#9aaba5")
        for i in range(7):
            xx = rail.x + 6 + (rail.w - 12)*i/6
            rect(xx - 3.5, rail.cy - 2.5, 7, 5, WHITE, r=2)
    for d in DUCTS:
        rect(d.x, d.y, d.w, d.h, COLORS[d.kind], r=2)
        if d.h > d.w:
            for yy in range(int(d.y) + 6, int(d.bottom), 9):
                for xx in (d.x, d.right - 5):
                    line(xx, yy, xx + 5, yy, WHITE, 2)
            text = {"AC": "INPUT   /   735", "DC": "24 V   /   735", "SIG": "SIGNAL   /   735"}[d.name]
            label(d.cx + 4, d.cy, text, 13, MUTED, 700, "middle", -90)
        else:
            for xx in range(d.x + 6, d.right, 9):
                for yy in (d.y, d.bottom - 5):
                    line(xx, yy, xx, yy + 5, WHITE, 2)
            label(d.cx, d.cy + 4, f"{d.name}  /  {d.w}", 12, MUTED, 700, "middle")
    rect(DIVIDER.x, DIVIDER.y, DIVIDER.w, DIVIDER.h, ACCENT)
    for b in DEVICES:
        solid = b.kind in ("power", "logic")
        dashed = b.kind in ("reserve", "spare")
        fg = WHITE if solid else INK
        rect(b.x, b.y, b.w, b.h, COLORS[b.kind], MUTED if not solid else "none",
             1.1, 2.2, "4 3" if dashed else "none")
        for y in (b.y + 7, b.bottom - 7):
            line(b.x + 5, y, b.right - 5, y, fg, 1)
        narrow = b.w < 36
        label(b.cx + (4 if narrow else 0), b.cy + (0 if narrow else 5), b.name,
              13.5, fg, 700, "middle", -90 if narrow else 0)
    for i, y in enumerate(ROWS, 1):
        label(10, y + 4, i, 13, INK, 700, "middle")
        line(529, y, 542, y, MUTED)
        label(551, y + 4, y, 13, MUTED, 700)
    label(82, 99, "01   POWER", 11.5, ACCENT, 700)
    label(82, 335, "02   SUPERVISION", 11.5, ACCENT, 700)
    label(82, 565, "03   TERMINALS", 11.5, ACCENT, 700)
    label(292, 335, "FUTURE LIMITERS", 11.5, MUTED, 700)
    label(292, 565, "FIELD   /   RESERVE", 11.5, MUTED, 700)
    svg.append('</g>')
    label(112, 1181, "Backplate elevation    /    Row centres measured from top edge", 18, MUTED)
    x = 877
    label(x, 198, "01    /    Equipment", 27, INK, 700)
    key = [
        ("PS", "PULS CP20.241   ·   protective supply", "power"),
        ("K1, K2", "Siemens 3RT2015-1BB42   ·   monitored pair", "power"),
        ("S1", "Pilz PNOZ m B0   ·   independent controller", "logic"),
        ("I/O, MM", "Pilz 772142 and 772170   ·   optional", "future"),
        ("LA, LB", "JUMO 00548737   ·   reserve two rail positions", "future"),
        ("IN, F", "Input and branch protection   ·   space only", "reserve"),
        ("+35, +88", "Unallocated rail width   ·   123 mm total", "spare"),
    ]
    for i, (code, desc, kind) in enumerate(key):
        y = 240 + i * 37
        rect(x, y - 16, 19, 19, COLORS[kind], MUTED, .8, 3)
        label(x + 32, y, code, 18, INK, 700)
        label(x + 148, y, desc, 18, MUTED)
    line(x, 495, 1570, 495)
    label(x, 540, "02    /    Stock study", 27, INK, 700)
    label(1570, 540, "2,000 mm lengths", 18, MUTED, 400, "end")
    for i, (name, values) in enumerate(STOCK):
        y = 584 + 85 * i
        label(x, y, name, 18, INK, 700)
        label(x + 115, y, "  +  ".join(str(max(SHAPES[n].w, SHAPES[n].h))
                                       for n in values), 18, MUTED)
        label(1570, y, f"{remnants[i]} left", 18, INK, 700, "end")
        xx = x
        rect(x, y + 14, 693, 19, "#e3e5de", r=2)
        for j, n in enumerate(values):
            width = max(SHAPES[n].w, SHAPES[n].h) * 693/2000
            rect(xx, y + 14, width, 19, (INK, "#698c7f")[j % 2], r=2)
            xx += width + KERF * 693/2000
    label(x, 820, "TH35 × 7.5 rail   ·   40 × 60 duct   ·   3 mm allowance per piece", 18, MUTED)
    line(x, 848, 1570, 848)
    label(x, 895, "03    /    Vertical clearance", 27, INK, 700)
    label(1570, 895, "Includes ±8 mm shift", 18, MUTED, 400, "end")
    for i, (name, title) in enumerate((("PS", "Supply"), ("S1", "Logic bank"),
                                       ("LA", "Each limiter"), ("K1", "Each contactor"))):
        y = 975 + i*34
        label(x, y, title, 19)
        for j, amount in enumerate(gaps[name]):
            label(1380 + 190*j, y, f"{amount:g} mm", 19, INK, 700, "end")
    for heading, pos in (("ABOVE", 1380), ("BELOW", 1570)):
        label(pos, 942, heading, 16, MUTED, 700, "end")
    line(x, 1101, 1570, 1101)
    label(x, 1135, f"{depth:g} mm depth allocation including 50 mm service space", 18, INK)
    label(x, 1170, "Verify 230 mm clear from plate face to closed door hardware.", 18, MUTED)
    line(62, 1210, 1570, 1210, INK, 1.4)
    label(62, 1256, "PLACEMENT STUDY ONLY", 19, ACCENT, 700)
    label(1570, 1256, "No wiring, drilling pattern or authorization to build or energize", 19, MUTED, 400, "end")
    svg.append('</svg>')
    output = "\n".join(svg) + "\n"
    ET.fromstring(output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = draw()
    if args.check:
        if SHEET.read_text(encoding="utf-8") != content:
            raise SystemExit("Review and regenerate cabinet.svg")
    else:
        SHEET.write_text(content, encoding="utf-8")
    print("PASS: plate margins, overlap, DIN support, spacing, depth allocation and stock")
    print("Gaps, depth, remnants (mm):", check())
