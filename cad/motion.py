"""Kinematic packaging checks for the locked loading bay."""
from geometry import parts, moving, DOOR, box, cyl, rod
from shielding import PIN_X, BOLTS, GATE, ACCESS, PARK_ENGAGE, ACCESS_CLOSED, DOOR_RELEASE, GATE_OPEN


def prism(shape, shift):
    """Conservative axis-aligned translational sweep for one rigid part."""
    b = shape.BoundingBox()
    dx, dy, dz = shift
    return box(b.center.x + dx/2, b.center.y + dy/2, b.zmin + min(0,dz),
               b.xlen + abs(dx), b.ylen + abs(dy), b.zlen + abs(dz))


def require_blocked(first, second, delta):
    volume = parts[first][0].translate(delta).intersect(parts[second][0]).Volume()
    assert volume > 1, (first, second, volume)


def check_motion(clear):
    """Keep proposed sequencing separate from the controller and static STEP pose."""
    for n in sorted(ACCESS):
        clear(n,prism(parts[n][0],ACCESS_CLOSED),ACCESS,70)
    # Closing into an occupied whisk path is forbidden. Verify material crosses both
    # the axis and the discharge paths in the parked, access-closed position.
    plate = parts["access_shield"][0].translate(ACCESS_CLOSED)
    for x,y,r in [(0,8,20),(-26,-16,6),(26,-16,4)]:
        assert cyl(x,y,123,r,2).cut(plate).Volume() < 1e-3

    for n in sorted(GATE):
        swept = prism(parts[n][0],GATE_OPEN)
        if n == "gate_stem":
            swept = rod((-95,-16,143),(-36,-16,143),.9)
        clear(n,swept,GATE,70)
    seat = cyl(-26,-16,142,6,2)
    gate = parts["isolation_gate"][0]
    assert seat.cut(gate).Volume() < 1e-3
    assert seat.intersect(gate.translate(GATE_OPEN)).Volume() < 1e-3

    # Engagement across the bore of the raised slide. Check that the pin actually
    # obstructs a descending carriage once engaged.
    clear("park engagement",rod((-67,66,290),(-22,66,290),2.75),{"park_pin"},70)
    engaged = parts["park_pin"][0].translate(PARK_ENGAGE)
    assert engaged.intersect(parts["slide"][0].translate((0,0,68))).Volume() > 1
    for i in (-1,1):
        pin = f"lock_pin_{i}"
        clear(pin,cyl(PIN_X*i,-55,33,3,49),{pin})
        require_blocked(f"tongue_{i}",pin,(0,-2,0))

    # With bolts down, a straight pull brings both tongues through the clevis slots.
    for n in sorted(DOOR):
        swept = prism(parts[n][0],(0,-80,0))
        clear(n,swept,DOOR|BOLTS,70)
        for bolt in BOLTS:
            assert swept.intersect(parts[bolt][0].translate(DOOR_RELEASE)).Volume() < 1e-3

    # Upper service is separate from beverage access. Remove roof and cowl
    # vertically as one assembly before lifting either supply lid.
    for n in ("vent_cowl","service_roof"):
        clear(n,prism(parts[n][0],(0,0,100)),{"vent_cowl","service_roof"},70)
    clear("dry refill",cyl(-70,-16,225,21,114),{"service_roof","dry_lid","lid_grip"},70)


def check_weighing(clear):
    """Reserve a small vertical gap around the fully loaded floating cassette."""
    weighed = {
        "cantilever_-1", "dry_free", "auger_drive", "drive_foot", "saddle",
        "hopper_tube", "dry_lid", "lid_grip", "feed_screw", "stirrer",
        "wiper_collar", "sweep_bar", "mesh_0p6", "gate_seat", "gate_actuator",
        "gate_shoe", "shoe_tab_-1", "shoe_tab_1",
    } | GATE
    for n in sorted(weighed):
        # The free pad is intentionally in contact with the sensing beam.
        exempt = weighed | ({"dry_TAL221"} if n == "dry_free" else set())
        sweep = prism(parts[n][0],(0,0,.5)).translate((0,0,-.25))
        clear(n,sweep,exempt,70)
    # Withdraw the cassette after disconnecting the external drive, retaining
    # the actuator, shutter and seat on the weighed deck.
    cassette = {
        "hopper_tube","dry_lid","lid_grip","feed_screw","stirrer",
        "wiper_collar","sweep_bar","mesh_0p6"
    }
    removed = {"service_roof","vent_cowl","auger_drive"}
    # Straight up would clip the raised boom. Lift 24 out of the saddle, shift
    # 30 left into the vacated drive space and then lift through the roof.
    clear("saddle release",box(-57.5,-16,166,79,16,40),cassette|removed|{"saddle"},70)
    clear("delivery spout release",cyl(-26,-16,147,10,59),cassette|removed,70)
    clear("hopper release",cyl(-70,-16,182,21,78),cassette|removed,70)
    clear("shift tube",box(-72.5,-16,190,109,16,16),cassette|removed,70)
    clear("shift spout",box(-41,-16,171,50,20,35),cassette|removed,70)
    clear("shift hopper",box(-85,-16,206,72,42,54),cassette|removed,70)
    clear("remove tube",box(-87.5,-16,190,79,16,210),cassette|removed,70)
    clear("remove spout",cyl(-56,-16,171,10,229),cassette|removed,70)
    clear("remove hopper",cyl(-100,-16,206,21,239),cassette|removed,70)
    # With the cold lines detached, check the tank removal envelope separately.
    clear("cold tank",cyl(98,53,151,31,255),
          removed|{"water_tank","tank_lid","suction","delivery"},70)


def check_extraction(clear):
    """Lift the gripped cup 2 mm, then pull it forward with the bay screen removed."""
    cup = {"cup","cup_grip_-1","cup_grip_1","cup_standoff_-1","cup_standoff_1"}
    inner_right = parts["guard_lock_1"][0].BoundingBox().xmin
    inner_left = parts["guard_lock_-1"][0].BoundingBox().xmax
    span = parts["cup_grip_1"][0].BoundingBox().xmax - parts["cup_grip_-1"][0].BoundingBox().xmin
    assert abs(span-144) < .001
    assert abs(inner_right-inner_left-192) < .001
    assert min(inner_right,-inner_left)-span/2 >= 23.999
    # No finger fixture is present during brewing. The full hand-space envelope
    # below is a cold fit-gauge, not a claim of human-factors qualification.
    extraction = box(0,-80,52,176,242,63)
    for name in cup:
        assert parts[name][0].cut(extraction).Volume() < .001
    clear("gripped withdrawal",extraction,DOOR|cup,70)
    for name in ACCESS:
        closed = parts[name][0].translate(ACCESS_CLOSED)
        assert extraction.intersect(closed).Volume() < .001
    for name in BOLTS:
        released = parts[name][0].translate(DOOR_RELEASE)
        assert extraction.intersect(released).Volume() < .001
    for name in DOOR:
        closed = parts[name][0]
        for item in cup:
            assert closed.distance(parts[item][0]) > 20
