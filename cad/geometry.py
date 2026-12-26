"""Bench machine: millimetres, +Y to rear, cup centre on XY origin."""
from pathlib import Path
import cadquery as cq

OUT = Path(__file__).resolve().parent
STEEL, DARK, LIGHT, GREEN = "bac4c5", "263936", "e7e8dd", "577658"
MINT, GOLD, BLACK, GLASS = "a2b799", "c08246", "17201f", "add4ce"
parts = {}
moving = set()
prints = set()
DOOR = set()


def box(x, y, z, w, d, h, radius=0):
    p = cq.Workplane("XY").box(w, d, h, centered=(True, True, False))
    if radius:
        p = p.edges("|Z").fillet(radius)
    return p.val().translate((x, y, z))


def rod(a, b, r):
    v = cq.Vector(*b) - cq.Vector(*a)
    return cq.Solid.makeCylinder(r, v.Length, cq.Vector(*a), v.normalized())


def cyl(x, y, z, radius, length):
    return rod((x, y, z), (x, y, z+length), radius)


def add(name, shape, color=STEEL, group=None):
    assert name not in parts
    parts[name] = (shape, color)
    if group is not None:
        group.add(name)
