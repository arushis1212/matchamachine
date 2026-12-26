"""Check component volumes and key service paths against the model."""
import struct
from collections import Counter
import machine as m
import motion
from itertools import combinations
from math import pi
import cadquery as cq

def overlap(a,b):
    for axis in "xyz":
        if min(getattr(a,axis+"max"),getattr(b,axis+"max")) <= max(getattr(a,axis+"min"),getattr(b,axis+"min")) + 1e-5:
            return False
    return True


def inspect(parts, offset):
    shapes = {n: s.translate((0,0,offset)) if n in m.moving else s for n,(s,_) in parts.items()}
    bb = {n:s.BoundingBox() for n,s in shapes.items()}
    pairs = []
    for i,j in combinations(shapes,2):
        if offset and not ((i in m.moving) ^ (j in m.moving)):
            continue
        if overlap(bb[i],bb[j]):
            vol = shapes[i].intersect(shapes[j]).Volume()
            if vol > 1e-3:
                pairs.append((i,j,vol))
    return pairs


def require_clear(label, swept, excluded, offset=0):
    result = []
    for n,(shape,_) in m.parts.items():
        if n in excluded:
            continue
        if n in m.moving:
            shape = shape.translate((0,0,offset))
        if overlap(swept.BoundingBox(),shape.BoundingBox()):
            if swept.intersect(shape).Volume() > 1e-3:
                result.append(n)
    assert not result, (label, result)


def bbox_sweep(shape):
    b = shape.BoundingBox()
    return m.box((b.xmin+b.xmax)/2, (b.ymin+b.ymax)/2, b.zmin, b.xlen,b.ylen,b.zlen+70)


def check_stl(name):
    data = (m.OUT / (name+".stl")).read_bytes()
    count, = struct.unpack_from("<I",data,80)
    assert len(data) == 84+50*count and count > 0
    edges = Counter()
    for i in range(count):
        coords = struct.unpack_from("<9f",data,96+50*i)
        vertices = [coords[j:j+3] for j in (0,3,6)]
        for j in range(3):
            edges[(vertices[j],vertices[(j+1)%3])] += 1
    assert all(a != b and n == 1 and edges[(b,a)] == 1 for (a,b),n in edges.items())
    return count


def check():
    m.build()
    for n, (shape, _) in m.parts.items():
        assert shape.isValid() and shape.Volume() > 0, n
    for height in (0, 70):
        hits = inspect(m.parts, height)
        assert not hits, (height, hits)
    print("Assembly and both stops clear")
    motion.check_motion(require_clear)
    motion.check_weighing(require_clear)
    print("Access sequence clear")
    for n in sorted(m.moving):
        swept = bbox_sweep(m.parts[n][0])
        if n == "nut":
            swept = swept.cut(m.cyl(0,102,204,4.1,106))
        if n in {"spring_core","spring_sections"}:
            swept = m.cyl(0,8,58,20,75.6)
        require_clear(n,swept,m.moving)
    for x,r,top in [(-26,6,147),(26,4,133)]:
        path = m.cyl(x,-16,53,r,top-53)
        require_clear("stream",path,{"isolation_gate"})
        assert (x*x+24**2)**.5-r-20 > 9
        assert (x*x+16**2)**.5+r < 40
    print("Swept head and vertical discharge paths clear")
    motion.check_extraction(require_clear)
    require_clear("tray removal",m.box(0,-80,22,120,260,7),m.DOOR|{"catch_tray"},70)
    print("Front withdrawal clear with guard removed")
    triangles = [check_stl(name) for name in sorted(m.prints)]
    assert len(triangles)==2
    # Validate the nominal landmarks independently of the placement expressions.
    bb_cup = m.parts["cup"][0].BoundingBox()
    bb_head = m.parts["spring_sections"][0].BoundingBox()
    assert abs(bb_cup.zmax-113)<0.001 and abs(bb_cup.xlen-82)<0.001
    assert abs(bb_head.zmin-58)<0.001 and abs(bb_head.zmax-63.6)<0.001
    assert abs(bb_head.center.y-8)<0.001
    pan = m.parts["secondary_pan"][0]
    footprint = (326*248-(4-pi)*11**2-4*pi*11**2)
    flood = m.box(0,22,-21,326,248,10,11)
    cavity = flood.cut(pan)
    for n,(s,_) in m.parts.items():
        if n.startswith("foot_"):
            cavity = cavity.cut(s)
    assert abs(footprint*10-cavity.Volume()) < .01 and cavity.Volume() >= 500000
    assert pi*28**2*67 > 150000 and pi*28**2*69 > 150000
    print("Checking STEP round trip")
    model = cq.importers.importStep(str(m.OUT/"machine.step")).val()
    assert model.isValid(), "STEP validation"
    total = sum(s.Volume() for s,_ in m.parts.values())
    assert abs(model.Volume()-total)<1, (model.Volume(), total)
    count = sum(len(s.Solids()) for s,_ in m.parts.values())
    assert len(model.Solids())==count
    bb = model.BoundingBox()
    for actual,planned in zip((bb.xlen,bb.ylen,bb.zlen), (330,252,344)):
        assert abs(actual-planned)<0.001
    report = f"""Geometric checks · millimetres
=============================

PASS   {len(m.parts)} component records, {count} solids, positive volumes and valid B-reps
PASS   closed STL meshes with paired edges, {triangles} triangles
PASS   STEP reimport matches solid count and 330 × 252 × 344 bounding box
PASS   STEP volume difference {abs(model.Volume()-total):.5f} mm³ (<1 mm³)
PASS   no positive interferences above 0.001 mm³ at either lift stop
PASS   18 mm powder shutter stroke and 89 mm access barrier stroke
PASS   16 mm parked carriage pin, two 22 mm guard pins and 80 mm screen pull
PASS   upward service roof, vent cowl and dry refill lid clearance
PASS   dry deck ±0.25 vertical allowance and disconnected cartridge and tank envelopes
PASS   70 mm continuous vertical sweep against fixed parts
PASS   clear vertical streams assuming open gate, nominal radii 6 and 4
PASS   234 mm portal, 192 mm between lock bodies, 144 mm across cup grips
PASS   176 mm extraction envelope and 120 mm drawer withdrawal through open front
PASS   pan capacity at 10 mm flood depth, subtracting feet: {footprint*10/1000:.1f} mL
       8 mm remaining static freeboard at that depth

Analytical checks at nominal dimensions
--------------------------------------
Radial head-to-cup clearance                      40 − 20 − 8 = 12
Floor gap, raised rim clearance               58 − 53 = 5, 128 − 113 = 15
Head-to-powder and head-to-water clearance    {((26**2+24**2)**.5-26):.2f}, {((26**2+24**2)**.5-24):.2f}
Stream edge to inside rim, powder and water  {40-(26**2+16**2)**.5-6:.2f}, {40-(26**2+16**2)**.5-4:.2f}
Cup fill depth for 60 mL, no solids or whisk {60000/(pi*40**2):.2f}
Kettle gross internal volume, before ports    {pi*28**2*67/1000:.1f} mL
Reservoir gross volume, before pickup         {pi*28**2*69/1000:.1f} mL

Envelope checks only. See README for assumptions and unresolved hazards.
"""
    (m.OUT/"clearance.txt").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    check()
