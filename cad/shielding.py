"""Revision 03. Additions are packaging envelopes for review, not rated guards."""
from geometry import (
    BLACK, DARK, GLASS, GOLD, GREEN, MINT, STEEL, DOOR,
    add, box, cyl, rod, moving,
)

PORTAL_WIDTH = 234
PIN_X = 108
DOOR_RELEASE = (0,0,-22)
PARK_ENGAGE = (16,0,0)
GATE_OPEN = (-18,0,0)
ACCESS_CLOSED = (89,0,0)
ACCESS = {"access_shield", "access_carrier"}
BOLTS = {"lock_pin_-1","lock_pin_1"}
GATE = {"isolation_gate","gate_stem"}


def enclosure():
    # Full-height transparent shields with a wide lower portal for the removable cup.
    for i in (-1,1):
        add(f"side_guard_{i}",box(140*i,35.5,22,3,189,296),GLASS)
        add(f"stile_{i}",box(139*i,-64,22,10,10,296,2),GREEN)
    add("rear_guard",box(0,131.5,22,283,3,296),GLASS)
    front = box(0,-71,22,280,4,296).cut(box(0,-71,21,PORTAL_WIDTH,8,99))
    add("fixed_front",front,GLASS)
    roof = box(0,30,318,284,206,3).cut(cyl(74,-16,317,7,6))
    add("service_roof",roof,GLASS)
    add("vent_cowl",cyl(74,-16,246,9,72).cut(cyl(74,-16,245,7,74)),STEEL)
    # Wet bay, separated from the dry cassette, with noncontact line penetrations.
    separator = box(41,-24.5,128,2,89,190)
    separator = separator.cut(rod((58,-16,175),(26,-16,151),6))
    add("wet_divider",separator,GLASS)
    back = box(89.25,21,128,98.5,2,190)
    back = back.cut(box(91,21,146,88,4,5)).cut(rod((86,18,253),(86,24,253),5))
    add("wet_back",back,GLASS)
    add("wet_shelf",box(89.25,-23.5,127,98.5,91,1).cut(box(139,-64,126,10,10,4,2)),GLASS)
    # Receiver compartment, closed off above during access.
    deck = box(0,3,120,276,144,2)
    for i in [-1,1]:
        deck=deck.cut(box(139*i,-64,119,10,10,4,2))
    deck = deck.cut(box(0,2,119,78,60,4,5))
    add("splash_deck",deck,GLASS)
    add("compartment_back",box(0,74,22,276,2,98),GLASS)
    # A separate horizontal barrier covers the parked head and discharge openings.
    # Carrier and rail show the travel. No reliance on this shield as a hot-fluid seal.
    add("access_shield",box(-89,2,123,90,78,2,2),STEEL)
    add("access_carrier",box(-89,-41,122,18,8,5,1),DARK)
    add("access_drive",box(-50,-49,122,122,8,5,2),DARK)
    add("access_rail",box(-44.5,43,122,181,4,5,1),DARK)
    add("access_closed_switch",box(14,-41,122,10,8,5),MINT)
    add("access_open_switch",box(-103,-41,122,10,8,5),MINT)
    add("lift_out_guard",box(0,-71,23,PORTAL_WIDTH-2,4,96),GLASS,DOOR)
    add("guard_pull",box(0,-77,97,62,8,14,3),GREEN,DOOR)
    # Two vertically translating pins capture tongues behind the removable screen.
    for i in (-1,1):
        x = PIN_X*i
        tongue = box(x,-56,64,14,26,8).cut(cyl(x,-55,62,3.5,12))
        add(f"tongue_{i}",tongue,GOLD,DOOR)
        jaw = box((PIN_X+2)*i,-55.5,32,28,27,54)
        jaw = jaw.cut(box(x,-56,62,16,30,12)).cut(cyl(x,-55,31,3.25,56))
        add(f"guard_lock_{i}",jaw,DARK)
        add(f"lock_pin_{i}",cyl(x,-55,55,3,27),GOLD)
    add("coded_target",box(PIN_X,-65,92,14,8,16,1),MINT,DOOR)
    add("guard_switch",box(PIN_X,-50,86,18,12,22,1),BLACK)


def retention():
    # Independent brake envelope on drive shaft. Positive park pin at slide.
    brake=cyl(0,102,158,19,24).cut(cyl(0,102,157,4.2,26))
    add("spring_brake",brake,DARK)
    slide=box(0,66,210,66,8,20,1).cut(rod((-36,66,220),(-18,66,220),3.25))
    add("slide",slide,DARK,moving)
    carrier=box(-55,86,279,28,19,22)
    carrier=carrier.fuse(box(-53,67,279,32,19,22))
    carrier=carrier.cut(rod((-70,66,290),(-36,66,290),3))
    add("park_lock",carrier,GREEN)
    add("park_pin",rod((-67,66,290),(-38,66,290),2.75),GOLD)
    for z,label in [(205,"lower"),(301,"upper")]:
        add(label+"_stop",box(0,69,z,35,14,4),DARK)


def loss_scale():
    # Left deck floats on its own cell. No cassette component touches the lower plate.
    add("left_subframe",box(-91,31,128,88,166,5,7),DARK)
    add("dry_fixed",box(-108,13,133,8,12,3),BLACK)
    add("dry_TAL221",box(-89,13,136,47,12,6))
    add("dry_free",box(-70,13,142,8,12,4),DARK)


def powder_gate():
    # Separate seat and containment shoe. Blade withdraws left 18 into this enclosure.
    y = -16
    seat=cyl(-26,y,144,10,3).cut(cyl(-26,y,143,6,6))
    add("gate_seat",seat,STEEL)
    add("isolation_gate",box(-26,y,142,20,20,2),GOLD)
    add("gate_stem",rod((-77,y,143),(-36,y,143),.9),STEEL)
    actuator=box(-86,y,135,52,19,11,2)
    actuator=actuator.cut(rod((-99,y,143),(-59,y,143),1.1))
    add("gate_actuator",actuator,DARK)
    shoe=box(-36,y,139,46,26,5)
    shoe=shoe.cut(box(-36,y,141.8,48,20.4,4)).cut(cyl(-26,y,138,7,5))
    add("gate_shoe",shoe,STEEL)
    for i in (-1,1):
        add(f"shoe_tab_{i}",box(-53,y+11.5*i,144,11,3,2),STEEL)
