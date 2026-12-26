"""Bench machine: millimetres, +Y to rear, cup centre on XY origin."""
from pathlib import Path
from math import cos, sin, pi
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


def scale(prefix, x, y, z, radius):
    """Thin beam between pads at opposing ends, fixed side at negative X."""
    add(prefix+"_fixed", box(x-19, y, z, 8, 12, 4), BLACK)
    add(prefix+"_TAL221", box(x, y, z+4, 47, 12, 6))
    add(prefix+"_isolator", box(x+19, y, z+10, 8, 12, 4), DARK)
    add(prefix+"_plate", cyl(x, y, z+14, radius, 4))


def structure():
    pan = box(0,22,-23,330,252,20,13).cut(box(0,22,-21,326,248,22,11))
    add("secondary_pan",pan,STEEL)
    for x in (-122,122):
        for y in (-63,107):
            add(f"foot_{x}_{y}",cyl(x,y,-21,11,21),BLACK)
    add("chassis", box(0, 22.5, 0, 296, 217, 22, 17), DARK)
    # Split rear column, concealed actuator and guide cheeks.
    column = box(0, 102, 22, 82, 52, 293, 9)
    column = column.cut(box(0, 102, 69, 50, 44, 242))
    column = column.cut(box(0, 78, 192, 27, 14, 113))
    add("mast", column, LIGHT)
    add("lift_motor", box(0, 102, 69, 42, 42, 89, 3), DARK)
    add("lift_spindle", cyl(0, 102, 158, 4, 146))
    add("lift_top_bearing", cyl(0, 102, 304, 10, 7), DARK)
    for i in [-1, 1]:
        x = i*106
        add(f"post_{i}", box(x, 102, 22, 52, 32, 124, 6), LIGHT)
        add(f"guide_{i}", box(24*i, 73, 166, 10, 6, 140, 1))
        deck = box(91*i, 31, 146, 88, 166, 5, 7)
        add(f"cantilever_{i}", deck, DARK)
        add(f"bridge_leg_{i}", box(67*i, 0, 22, 10, 80, 9, 2), DARK)
    add("bridge", box(0, 0, 31, 144, 80, 3, 5))
    tray = box(0, -7, 22, 120, 114, 7, 8).cut(box(0, -7, 23, 116, 110, 9, 6))
    add("catch_tray", tray)
    scale("cup", 0, 0, 34, 45)
    add("cup", cyl(0, 0, 52, 41, 61).cut(cyl(0, 0, 53, 40, 63)))
    # Interlocked front screen, removable for service. Dry rear caps are the only prints.
    for i in [-1, 1]:
        add(f"side_guard_{i}", box(140*i, 22, 22, 3, 162, 133), GLASS)
        add(f"stile_{i}", box(139*i, -64, 22, 10, 10, 133, 2), GREEN)
        cap = box(106*i, 124, 60, 48, 12, 72, 3)
        cap = cap.cut(box(106*i, 122, 63, 42, 10, 66, 1))
        for z in [66, 126]:
            cap = cap.cut(rod((106*i, 126, z), (106*i, 131, z), 1.8))
        add(f"rear_cable_cover_{i}", cap, GREEN, prints)
    add("lift_out_guard", box(0, -71, 23, 280, 4, 130), GLASS, DOOR)
    add("guard_pull", box(0, -77, 129, 62, 8, 14, 3), GREEN, DOOR)
    add("coded_target", box(125, -65, 114, 14, 8, 25, 1), MINT, DOOR)
    add("guard_switch", box(125, -56, 114, 18, 8, 25, 1), BLACK)
    add("switch_bracket", box(136, -55, 22, 4, 8, 117), GREEN)
    for i, c in [(-1, MINT), (1, GOLD)]:
        add(f"control_{i}", rod((i*23, -86, 11), (i*23, -87, 11), 7), c)


def lift():
    nut = box(0, 102, 212, 24, 28, 16, 2).cut(cyl(0, 102, 210, 4.1, 21))
    add("nut", nut, GOLD, moving)
    add("neck", box(0, 79, 212, 23, 18, 16), DARK, moving)
    add("slide", box(0, 66, 210, 66, 8, 20, 1), DARK, moving)
    add("boom", box(0, 25, 212, 42, 74, 16, 8), GREEN, moving)
    add("whisk_motor", cyl(0, 8, 170, 15, 42), DARK, moving)
    add("collet", cyl(0, 8, 160, 7, 10), GOLD, moving)
    add("shaft", cyl(0, 8, 63.6, 2, 96.4), STEEL, moving)
    add("hub", cyl(0, 8, 60, 4, 3.6), STEEL, moving)
    ring = cq.Solid.makeTorus(17.2, .7, (0, 8, 60.8))
    for k in range(4):
        a = k*pi/2
        spoke = rod((0, 8, 60.8), (17.2*cos(a), 8+17.2*sin(a), 60.8), .5)
        ring = ring.fuse(spoke).cut(cyl(0, 8, 59, 4, 6))
    add("spring_core", ring, STEEL, moving)
    # End-on section loops represent the swept envelope of a purchased coil.
    coils = []
    for k in range(48):
        a = (k + .5)*pi/24
        coils.append(cq.Solid.makeTorus(2.4, .4, (17.2*cos(a), 8+17.2*sin(a), 60.8),
                                       (-sin(a), cos(a), 0)))
    add("spring_sections", cq.Compound.makeCompound(coils), STEEL, moving)


def dry():
    # Tube and hopper in one removable assembly. Hopper bore 36 x 40, side outlet.
    y = -16
    add("auger_drive", rod((-128, y, 174), (-97, y, 174), 16), GREEN)
    add("drive_foot", box(-113, y, 151, 26, 21, 10).cut(rod((-130,y,174),(-94,y,174),16)), DARK)
    add("saddle", box(-70, y, 151, 27, 14, 18).cut(rod((-98,y,174),(-19,y,174),8)), DARK)
    tube = rod((-97, y, 174), (-18, y, 174), 8)
    hopper = cyl(-70, y, 182, 20, 43)
    throat = cyl(-70, y, 174, 8, 9)
    drop = cyl(-26, y, 154, 8, 20)
    housing = tube.fuse(throat, hopper, drop)
    housing = housing.cut(rod((-98, y, 174), (-19, y, 174), 6.5))
    housing = housing.cut(cyl(-70, y, 184, 18, 43)).cut(cyl(-70, y, 174, 6, 12))
    housing = housing.cut(cyl(-26, y, 153, 6, 21))
    add("hopper_tube", housing, LIGHT)
    lid = cyl(-70, y, 225, 21, 4)
    add("dry_lid", lid, GREEN)
    add("lid_grip", cyl(-70, y, 229, 8, 7), GOLD)
    shaft = rod((-97, y, 174), (-20, y, 174), 5)
    helix = cq.Wire.makeHelix(8, 72, 5.6)
    flight = cq.Workplane("XZ").center(5.6, 0).rect(1.2, .9).sweep(helix, isFrenet=True).val()
    flight = flight.rotate((0,0,0), (0,1,0), 90).translate((-95, y, 174))
    add("feed_screw", cq.Compound.makeCompound([shaft,flight]))
    # External drive collar and agitator. Gear interface is reserved space.
    add("stirrer", cyl(-70, y, 186, 1.8, 39).fuse(box(-70,y,186,32,3,4)), STEEL)
    add("wiper_collar", cyl(-26, y, 147, 10, 7).cut(cyl(-26, y, 146, 6, 9)), GREEN)
    add("sweep_bar", rod((-32,y,149),(-20,y,149),1).intersect(cyl(-26,y,147,6,7)))
    add("mesh_0p6", cyl(-26, y, 147, 6, 1))
    add("isolation_gate", box(-27, y, 144, 20, 20, 3, 1), GOLD)
    add("gate_actuator", box(-43.5, y, 140, 13, 18, 6, 1), DARK)


def wet():
    x, y = 86, -16
    scale("kettle", x, y, 151, 31)
    body = cyl(x, y, 169, 30, 69).cut(cyl(x, y, 171, 28, 70))
    # Gravity take-off through the low wall. Port, valve and tube are envelopes.
    pipe = rod((58,y,175), (26,y,151), 3.0)
    add("kettle", body.cut(pipe))
    add("outlet_tube", pipe, STEEL)
    wrap = cyl(x,y,182,32,11).cut(cyl(x,y,181,30,13))
    add("heater_bond", wrap, GOLD)
    add("spreader",cyl(x,y,193,32,39).cut(cyl(x,y,192,30,41)),STEEL)
    jacket = cyl(x,y,181,35,53).cut(cyl(x,y,180,32,55))
    add("thermal_jacket", jacket, DARK)
    add("vented_lid", cyl(x,y,238,32,4).cut(cyl(x-12,y,237,3,6)).cut(cyl(x, y+12, 237, 4,6)), LIGHT)
    valve = cyl(26,y,139,8,16).cut(pipe)
    add("NC_valve",valve,GREEN)
    add("nozzle", cyl(26,y,133,4,6))
    # Cold feed ends free above the kettle, so no supporting load path through tubing.
    add("water_tank", cyl(98, 53, 151, 30, 71).cut(cyl(98,53,153,28,72)), GLASS)
    add("tank_lid", cyl(98,53,222,31,4).cut(cyl(87,53,221,4,7)).cut(cyl(109,53,221,3,7)), GREEN)
    add("pump_mount", box(37,47,146,20,42,5,2), DARK)
    add("pump", cyl(49,47,151,18,80), DARK)
    for name, path in [
        ("suction", [(87,53,156),(87,53,241),(47,53,241),(47,53,231)]),
        ("delivery", [(47,43,231),(47,43,253),(86,43,253),(86,-4,253),(86,-4,246)])
    ]:
        tube = rod(path[0], path[1], 3)
        for a,b in zip(path[1:], path[2:]):
            tube = tube.fuse(rod(a,b,3), cq.Solid.makeSphere(3,a, angleDegrees1=-90))
        add(name, tube, MINT)


def build():
    parts.clear()
    structure()
    lift()
    dry()
    wet()


def assembly():
    a = cq.Assembly(name="Matcha")
    for name, (shape,color) in parts.items():
        alpha = 0.24 if color == GLASS else 1
        a.add(shape, name=name, color=cq.Color(*[int(color[i:i+2],16)/255 for i in (0,2,4)], alpha))
    return a


if __name__ == "__main__":
    build()
    assembly().export(str(OUT / "machine.step"))
    for name in sorted(prints):
        parts[name][0].exportStl(str(OUT / (name+".stl")), tolerance=0.05)
