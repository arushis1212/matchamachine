"""Static free surface and ideal outlet screen for the 04B water receiver."""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
L = 110  # internal floor, square
SILL = 0.5
HEIGHT = 2
WIDTH = 12


def depth(ml, angle):
    # Coordinate normal to pan floor. Straight walls and no meniscus.
    slope = math.tan(math.radians(angle))
    average = ml * 1000 / L**2
    high = average - L*slope/2
    if high >= 0:
        return average + L*slope/2, high
    return math.sqrt(2 * ml*1000 * slope / L), 0.


def seconds(angle, cd, fall):
    # Orifice strip integral for a fully vented slot, g = 9810 mm/s².
    # Extra fall is an optimistic sensitivity only if the entire tube stays flooded.
    elapsed = 0
    for n in range(600):
        low,_ = depth(80 - (n+.5)/10, angle)
        wetted = max(0, min(HEIGHT,low-SILL))
        h = (low-SILL)*math.cos(math.radians(angle))+fall
        lower = h-wetted*math.cos(math.radians(angle))
        rate = cd * WIDTH * (2/3) * math.sqrt(19620) * (max(0,h)**1.5 - max(0,lower)**1.5)
        rate /= math.cos(math.radians(angle))*1000
        if rate <= 0: return math.inf
        elapsed += 0.1 / rate
    return elapsed


def study():
    for angle in (0,2,3,4):
        for cd in (0.5,0.65,0.8,1.0):
            for fall in (0,35):
                low,high=depth(80,angle)
                row=[angle,cd,fall,low,high,18-low,depth(70,angle)[1],depth(20,angle)[0],seconds(angle,cd,fall)]
                yield [round(v,3) for v in row]


if __name__ == '__main__':
    assert depth(80,0)[0] == depth(80,0)[1]
    assert depth(20,3)[1] == 0
    assert depth(20,3)[0] > SILL+HEIGHT
    assert depth(70,4)[1] > 0
    assert seconds(3,1,0) < seconds(3,0.65,0)
    with (HERE/'drain.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow('slope_deg,assumed_Cd,extra_fall_mm,low_edge_80_mm,high_edge_80_mm,freeboard_mm,high_edge_70_mm,low_edge_20_mm,ideal_time_s'.split(','))
        writer.writerows(study())
