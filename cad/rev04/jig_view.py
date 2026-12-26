"""Render the practice assembly and exploded stack using the parent CAD renderer."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib.font_manager as fm
import jig

sys.path.insert(0, str(jig.HERE.parent))
from render import render

INK, MUTED, ACCENT, RULE = "#173B34", "#486760", "#A45923", "#C4D1C8"
PAGE = Image.new("RGB", (2000, 1330), "#F6F6EF")
PEN = ImageDraw.Draw(PAGE)


def label(x, y, body, size=25, bold=False, color=INK, anchor="la"):
    font = fm.findfont(fm.FontProperties(family="DejaVu Sans", weight="bold" if bold else "normal"))
    PEN.text((x, y), body, fill=color, font=ImageFont.truetype(font, size), anchor=anchor)


def line(*points, color=RULE, width=2):
    PEN.line(points, fill=color, width=width)


def model(explode=False):
    data = {}
    offsets = {"base": 0, "beam": 22, "pan": 42, "cap": 91, "screw_fixed": -24,
               "screw_free": 74, "nut_free": 14}
    for name, shape in jig.assembly().items():
        vertices, faces = shape.tessellate(.06, .20)
        xyz = np.array([point.toTuple() for point in vertices])
        if explode:
            xyz[:, 2] += offsets[name if name in offsets else name[:-2]]
        tris = np.array(faces, np.int32)
        pts = xyz[tris]
        normal = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-10)
        data[name] = xyz, tris, normal, jig.COLORS[name.split("_")[0]][1:]
    return data


def draw():
    label(72, 56, "MATCHA   /   04       •       DRY BENCH", 25, True, ACCENT)
    label(72, 102, "Single-cell practice jig", 64, True)
    label(1928, 60, "SEN-14727     /     100 g TAL221", 26, True, MUTED, "ra")
    label(1928, 123, "Cold, dry test masses only   ·   Dimensions in mm", 26, False, INK, "ra")
    line((72, 210), (1928, 210))
    line((1000, 250), (1000, 1240))
    label(72, 243, "01    /    ASSEMBLED", 26, True, ACCENT)
    label(1054, 243, "02    /    EXPLODED", 26, True, ACCENT)
    assembled = render(model(), 1010, 552, 7.65, (.53, -1, .54), (0, 0, 11))
    PAGE.paste(assembled, (16, 300), assembled)
    exploded = render(model(True), 865, 1058, 6.50, (.55, -1, .44), (0, 0, 50))
    PAGE.paste(exploded, (1023, 228), exploded)

    # Beam plan with axis marks. The gauge body is shown as a bounding box.
    label(72, 869, "03    /    SENSOR MOUNTING PATTERN", 24, True, ACCENT)
    x, y, s = 512, 1072, 14
    PEN.rectangle((x - 23.5*s, y - 6*s, x + 23.5*s, y + 6*s), fill="#E6EAE7", outline=MUTED, width=3)
    for side in (-1, 1):
        a = x + side * 20*s
        for row in (-1, 1):
            b = y + row * 3*s
            r = (1.5 if side == -1 else 1.6)*s
            PEN.ellipse((a-r,b-r,a+r,b+r), fill="#F6F6EF", outline=INK,width=3)
            line((a-26,b),(a+26,b),color=MUTED)
            line((a,b-26),(a,b+26),color=MUTED)
        line((a,942),(a,1000),color=MUTED)
        line((a-8,965),(a+8,949),color=MUTED,width=3)
    line((232,957),(792,957),color=MUTED)
    label(512, 950, "40", 25, True, INK, "ms")
    for row in (-1, 1):
        b = y + row*3*s
        line((820,b),(898,b),color=MUTED)
        line((873,b+8),(889,b-8),color=MUTED,width=3)
    line((881,1030),(881,1114),color=MUTED)
    label(902,1072,"6",25,True,INK,"lm")
    label(178, 1180, "M3 tapped pair", 23, True)
    label(178, 1216, "Wired end · fixed", 23, False, MUTED)
    label(850, 1180, "Ø3.2 clearance pair", 23, True, INK, "ra")
    label(850, 1216, "Pan end · free", 23, False, MUTED, "ra")

    for yy, title, detail in [(329,"Lift-off cap","Ø41"),
                              (470,"2 × M3 × 16","From above"),
                              (667,"Pan","Ø36"),
                              (826,"Beam","47 × 12 × 6"),
                              (918,"2 × M3 nuts","Flats parallel")]:
        label(1910, yy, title, 24, True, INK, "ra")
        label(1910, yy + 34, detail, 22, False, MUTED, "ra")
    label(1054, 1190, "Base   100 × 60", 24, True)
    label(1054, 1226, "2 × M3 × 10 from below", 22, False, MUTED)
    PAGE.save(jig.HERE / "jig.png", optimize=True)


if __name__ == "__main__":
    draw()
