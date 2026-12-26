"""Dry TAL221 fit and load-path practice jig. All geometry is in mm."""
from pathlib import Path
from math import sqrt
import cadquery as cq

HERE = Path(__file__).resolve().parent
FIX, FREE = -20, 20
ROWS = (-3, 3)
# Global assembly coordinates. +X points from the lead end toward the pan.
BASE_H, FIX_Z, BEAM_TOP = 5.6, 10.0, 16.0
PAN_BOTTOM, PAN_TOP, LID_TOP = 19.8, 26.4, 28.8
PRINTS = ("base", "pan", "cap", "dummy")
COLORS = {
    "base": "#263E49", "pan": "#BDDBB0", "cap": "#43866C",
    "beam": "#CFD5D7", "screw": "#C68B36", "nut": "#DEB878",
}


def block(x, y, z, w, d, h, r=0):
    wp = cq.Workplane("XY", origin=(x, y, z)).box(w, d, h, centered=(True, True, False))
    return (wp.edges("|Z").fillet(r) if r else wp).val()


def disc(x, y, z, radius, h):
    return cq.Solid.makeCylinder(radius, h, (x, y, z))


def hexagon(x, y, z, across_flats, h):
    return (cq.Workplane("XY", origin=(x, y, z))
            .polygon(6, 2 * across_flats / sqrt(3)).extrude(h).val())


def pair(shape, x, z, diameter, depth):
    for y in ROWS:
        shape = shape.cut(disc(x, y, z, diameter / 2, depth))
    return shape


def base():
    plate = block(0, 0, 0, 100, 60, BASE_H, 8)
    land = block(FIX, 0, BASE_H, 6, 12, FIX_Z - BASE_H, 0.8)
    # One oblong counterbore gives clearance for both adjacent heads.
    body = plate.fuse(land).cut(block(FIX, 0, -1, 7, 13, 4.6, 3.4))
    # Optional strain-relief tie loops through these two slots. The underside stays flat.
    for y in (-9, 9):
        body = body.cut(block(-37, y, -1, 4, 3.6, BASE_H + 2, 1))
    body = body.cut(block(-37, 0, -1, 6, 24, 2.6, 1))
    return pair(body, FIX, 0, 3.4, 11)


def beam(dummy=False):
    # Conservative sensor envelope. The central gauge, leads and coating are intentionally omitted.
    # The dummy has clearance on both ends for a no-tap print and uses extra nuts on the fixed end.
    body = block(0, 0, FIX_Z, 47, 12, 6)
    if dummy:
        for y in (-7, 7):
            body = body.cut(block(0, y, FIX_Z - 1, 30, 6, 8, 2))
    body = pair(body, FIX, FIX_Z - 1, 3.4 if dummy else 3.0, 8)
    return pair(body, FREE, FIX_Z - 1, 3.4 if dummy else 3.2, 8)


def pan():
    flange = disc(FREE, 0, PAN_BOTTOM, 18, PAN_TOP - PAN_BOTTOM)
    pad = block(FREE, 0, BEAM_TOP, 6, 12, PAN_BOTTOM - BEAM_TOP, 0.8)
    body = flange.fuse(pad).cut(block(FREE, 0, PAN_TOP - 3.6, 7, 13, 5, 3.4))
    return pair(body, FREE, BEAM_TOP - 1, 3.4, 12)


def cap():
    # Lift-off lid closes the head recess and centers the test mass over the load land.
    outer = disc(FREE, 0, PAN_TOP - 3.8, 20.5, 6.2)
    return outer.cut(disc(FREE, 0, PAN_TOP - 4.8, 18.5, 4.8))


def screw(x, y, z, length, up):
    shaft = disc(x, y, z if up else z - length, 1.5, length)
    head = disc(x, y, z - 3 if up else z, 2.75, 3)
    socket = hexagon(x, y, z - 4 if up else z + 1.7, 2.5, 2.3)
    return shaft.fuse(head).cut(socket)


def nut(x, y, z):
    # Parallel flats face one another across Y. The six-mm pitch is tight.
    return hexagon(x, y, z, 5.5, 2.4).cut(disc(x, y, z - 1, 1.5, 4.4))


def assembly(dummy=False):
    parts = {"base": base(), "dummy" if dummy else "beam": beam(dummy), "pan": pan(), "cap": cap()}
    for i, y in enumerate(ROWS):
        parts[f"screw_fixed_{i}"] = screw(FIX, y, 3.6, 16 if dummy else 10, True)
        if dummy:
            parts[f"nut_fixed_{i}"] = nut(FIX, y, BEAM_TOP)
        parts[f"screw_free_{i}"] = screw(FREE, y, PAN_TOP - 3.6, 16, False)
        parts[f"nut_free_{i}"] = nut(FREE, y, FIX_Z - 2.4)
    return parts


def print_shapes():
    result = {"base": base(), "dummy": beam(True), "pan": pan(), "cap": cap()}
    for name, shape in result.items():
        if name in ("pan", "cap"):
            shape = shape.rotate((0, 0, 0), (1, 0, 0), 180)
        bb = shape.BoundingBox()
        yield name, shape.translate((-bb.center.x, -bb.center.y, -bb.zmin))


def export():
    model = cq.Assembly(name="dry_scale_practice")
    for name, shape in assembly().items():
        model.add(shape, name=name, color=cq.Color(COLORS[name.split("_")[0]]))
    model.export(str(HERE / "jig.step"))
    for name, shape in print_shapes():
        shape.exportStl(str(HERE / f"jig_{name}.stl"), tolerance=0.02, angularTolerance=0.12, relative=False)


if __name__ == "__main__":
    export()
