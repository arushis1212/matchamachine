"""04B and 04C unpowered packaging study. All dimensions in mm. Run with the CAD environment."""
from pathlib import Path
from math import sin, cos, radians
import sys
import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import machine as old
from geometry import add, parts, moving, cyl, box, rod, DARK, STEEL, GREEN, LIGHT, GOLD, GLASS

DOOR = set()
FOIL = "c57243"
BODY = "648b82"
LOW = "b43d2d"
Z_DELTA = 62.5
CUSTOM = "--custom" in sys.argv
STEM = "custom" if CUSTOM else "layout"
XW = 185 if CUSTOM else 205
Y = -16


def base():
    add("bench", box(0, 25, 0, 680, 510, 12, 7), DARK)
    for i, x in enumerate([-320, 320]):
        for j, y in enumerate([-210, 260]):
            add(f"post{i}{j}", box(x,y,12,40,40,528), STEEL)
        add(f"side{i}", box(336*(-1 if i==0 else 1),25,12,6,430,528), GLASS)
    add("roof",box(0,25,540,680,510,6),GLASS)
    add("back",box(0,277,12,600,6,528),GLASS)
    opening = box(0,-227,105,210,14,84)
    add("front",box(0,-227,12,600,6,528).cut(opening).cut(box(131,-227,131,34,14,40)),GLASS)
    add("hatch",box(0,-233,94,234,6,108),GLASS,DOOR)
    add("hatch_lug",box(132.5,-233,129,31,6,45),STEEL,DOOR)
    add("hatch_link",box(131,-227,133,30.4,6,35.5),STEEL,DOOR)
    add("pull",box(0,-248,133,82,24,28,6),GREEN,DOOR)
    # Socket and tongue shown separated. Mating and bracket offsets require a supplier drawing.
    add("PSEN_6K000016_fixed",box(131,-148.8,74,30.4,30.4,157.5),DARK)
    add("PSEN_b_tongue",box(131,-196.5,133,30.4,55,35.5),GOLD,DOOR)
    add("fixed_bracket",box(153,-148.8,74,13.6,30.4,157.5),STEEL)
    add("fixed_stanchion",box(153,-148.8,12,13.6,30.4,62),STEEL)
    if CUSTOM:
        # Whole projection reserve. The control layout and cable exit need a supplier print.
        add("G1000001_body",box(-300,-250,128,40,40,293),GOLD)
        add("G1000001_operator_space",box(-300,-292.5,128,60,45,293),LOW)
    else:
        add("PIT_400453_case",box(-300,-255,218,72,50,103),GOLD)
        add("PIT_400453_cap",rod((-300,-280,269.5),(-300,-315,269.5),27.5),LOW)
    # Retracted roof gate, parked position translates by +135 in Y.
    add("access_shield",box(0,-135,183,140,130,3,4),BODY)
    for i in (-1,1):
        add(f"shield_rail{i}",box(73*i,-67.5,182,6,277,5),DARK)


def weighcell(label,x,y,z):
    # 232 mm length includes back connector. Plan is conservative except for cable service space.
    add(label+"_WZB1403_NC",box(x,y+19.5,z,150,232,73.5,4),BODY)
    add(label+"_receptor",cyl(x,y,z+73.5,21,26),STEEL)


def cup_and_axis():
    weighcell("LC1",0,0,12)
    add("weigh_plate",cyl(0,0,111.5,45,3),DARK)
    # Copy the cup and grips from Rev03. Keep the floor and travel relationship.
    keep=set(parts)
    old.structure()
    for name in list(parts):
        if name in {"cup","cup_grip_-1","cup_grip_1","cup_standoff_-1","cup_standoff_1"}:
            shape, color = parts[name]
            parts[name] = shape.translate((0,0,Z_DELTA)),color
        elif name not in keep:
            del parts[name]
    old.lift()
    for n in ["nut","neck","boom"]:
        moving.remove(n)
        del parts[n]
    for n in moving:
        shape,color=parts[n]
        parts[n]=shape.translate((0,0,Z_DELTA)),color
    add("crossarm",box(0,88,274.5,42,200,16,7).cut(rod((-24,181,282.5),(24,181,282.5),3.25)),GREEN,moving)
    add("carriage",box(0,202,274.5,43,28,16).cut(cyl(0,202,273,4.5,20)),GOLD,moving)
    add("lift_base",box(0,202,12,82,54,120,5),DARK)
    add("lift_motor_envelope",box(0,202,132,42,42,68,3),BODY)
    add("BXR_020_ENVELOPE",cyl(0,202,200,16,14).cut(cyl(0,202,199,4.2,16)),GOLD)
    add("lift_screw",cyl(0,202,200,4,190),STEEL)
    add("lift_end",box(0,202,390,82,54,12,3),DARK)
    for i in (-1,1):
        add(f"guide{i}",box(28*i,202,132,13,24,258),STEEL)
    add("park_support",box(-60,187,132,28,42,258).cut(rod((-80,181,352.5),(-40,181,352.5),3.5)),DARK)
    add("park_foot",box(-60,187,12,28,42,120),STEEL)
    add("pin_reserve",rod((-69,181,352.5),(-29,181,352.5),3),GOLD)


def dry():
    add("dry_pedestal",box(-175,4,12,162,244,193,6),LIGHT)
    weighcell("LC3",-175,Y,205)
    deck=box(-175,Y,304.5,140,95,2.5,4).cut(box(-118,Y,303,48,30,6))
    add("LC3_adapter",deck,DARK)
    existing=set(parts)
    old.dry()
    for n in set(parts)-existing:
        shape,color=parts[n]
        parts[n]=shape.translate((-100,0,204)),color
    for x in (-213,-170):
        add(f"feeder_pillar{x}",box(x,Y,307,19,13,48),BODY)
    add("shutter_reserve",box(-126,Y,336,24,35,15).cut(cyl(-126,Y,335,6,17)),DARK)
    # Model the elbows as one volume, not a manufacturable tube.
    a,b=(-126,Y,327),(-26,Y,220)
    path=rod((-126,Y,336),a,8).fuse(rod(a,b,8),rod(b,(-26,Y,210),8))
    add("dry_chute_envelope",path,STEEL)


def water():
    x,y=XW,Y
    add("wet_pedestal",box(x,64,12,116,266,106,6),LIGHT)
    add("LC2_footprint",box(x,y+74,118,80.5,254,10.3),DARK)
    add("LC2_AD4212C",box(x,y+69.5,128.3,59,231,70.5,3),BODY)
    add("LC2_connector",box(x,y+200,151,36,30,22),DARK)
    add("LC2_plate",box(x,y,198.8,50,50,17.2,5),STEEL)
    add("LC2_adapter",box(x,y,216,70,70,4,3),DARK)
    add("thermal_standoff",box(x,y,220,36,36,26),LIGHT)
    add("edge_support",box(x,y,246,80,118,4),DARK)
    # Hinge the floor around its centre. Positive X is uphill. Independent leads exit on the right.
    def pitch(s):
        return s.rotate((0,0,0),(0,1,0),-3).translate((x,y,270))
    side,depth = (70,38) if CUSTOM else (110,18)
    half=side/2
    pan=box(0,0,-.5,side+1,side+1,depth+.5).cut(box(0,0,0,side,side,depth+2))
    slot=box(-half-.25,0,0.5,2,12,2)
    add("vented_pan",pitch(pan.cut(slot)))
    if CUSTOM:
        add("OEM_element_space",pitch(box(0,0,-10.5,60,60,10)),FOIL)
        for i in (-1,1):
            add(f"probe_mount_space_{i}",cyl(x-18,y+i*17,316,12.5,75),GOLD)
    for i in (-1,1):
        if not CUSTOM:
            add(f"heater_3326100_{i}",pitch(box(0,26*i,-2.1,100,50,1.6)),FOIL)
        rail_y=i*(half-2 if CUSTOM else half-1)
        shoe=box(x,y+rail_y,250,side-40,2,30).cut(pitch(box(0,rail_y,-.5,100,10,40)))
        add(f"pan_rail{i}",shoe,STEEL)
    start=(x-(half+.5)*cos(radians(3))-1.5*sin(radians(3)),y,270-(half+.5)*sin(radians(3))+1.5*cos(radians(3)))
    # Müller 46.008.101. The outline is a keep-out, not a valve solid or a flow model.
    # Outlet x=65. Reserve +55 for inlet and -30 for control, with +/-25 lateral.
    keepout=box(77.5,y,216,85,50,120)
    add("Muller_46_008_101_clearance",keepout,GREEN)
    add("vent_clearance",box(77.5,y,336,85,50,168),GLASS)
    pipe=rod((start[0]-4,y,start[2]),(120,y,264),7).cut(keepout)
    transition=pitch(box(-half-5,0,-2.5,9,18,9)).cut(pipe)
    add("outlet_transition_reserve",transition,BODY)
    add("inlet_reserve",pipe,STEEL)
    # The post-seat tail introduces an uncontrolled dose. No claim of physical fit at the barb.
    tail=rod((65,y,216),(26,y,200),7).fuse(cyl(26,y,195,6,6)).cut(keepout)
    add("downstream_tail_reserve",tail,STEEL)
    add("cold_store",cyl(205,-155,12,26,91),GLASS)
    add("cold_cap",cyl(205,-155,103,27,6),GREEN)
    add("pump_reserve",box(270,-140,12,44,76,44,4),DARK)
    dz=25 if CUSTOM else 0
    add("air_gap_fill",rod((x,120,320+dz),(x,Y,320+dz),4).fuse(cyl(x,Y,308+dz,4,12)),STEEL)
    add("fill_cross",box((291+x)/2,148,329+dz,291-x,24,12),BODY)
    add("fill_mast",box(291,148,12,16,20,317+dz),STEEL)
    add("fill_support",box(x,140,215,23,40,114,4),LIGHT)


def build():
    parts.clear()
    moving.clear()
    DOOR.clear()
    cup_and_axis()
    base()
    dry()
    water()


if __name__ == "__main__":
    build()
    old.assembly().export(str(HERE / (STEM+'.step')))
    print(len(parts),"component records")
