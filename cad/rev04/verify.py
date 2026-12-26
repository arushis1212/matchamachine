"""Reopen STEP, check nominal travel and link fitted dimensions to the study."""
from itertools import combinations
from functools import lru_cache
import cadquery as cq
import layout as a


@lru_cache(maxsize=None)
def bounds(shape):
    return shape.BoundingBox()


def overlap(a,b):
    x,y=bounds(a),bounds(b)
    return all(min(getattr(x,k+'max'),getattr(y,k+'max'))-
               max(getattr(x,k+'min'),getattr(y,k+'min'))>1e-5 for k in 'xyz')


collisions=[]


def clearance(s,t,label):
    if overlap(s,t):
        v=s.intersect(t).Volume()
        if v>0.001:
            collisions.append((label,v))
            print(label,v,flush=True)


def trial():
    a.build()
    assembly = a.old.assembly().toCompound()
    assert all(s.isValid() and s.Volume()>0 for s,_ in a.parts.values())
    out = [f'{len(a.parts)} records and {len(assembly.Solids())} solids']
    for lift in (0,70):
        bodies={k:(s.translate((0,0,lift)) if k in a.moving else s) for k,(s,_) in a.parts.items()}
        for i,j in combinations(bodies,2):
            clearance(bodies[i],bodies[j],(i,j,lift))
        out.append(f'No solid overlaps >0.001 cubic mm at lift {lift} mm')
    # Sweep conservative volumes over travel. Exclude the spindle through the sliding nut.
    sweeps={'rotor':a.cyl(0,8,120.5,20,100),'motor':a.cyl(0,8,222.5,15,122),
            'shaft':a.cyl(0,8,125.5,7,177),
            'arm':a.box(0,88,274.5,42,200,86),
            'slide':a.box(0,202,274.5,43,28,86).cut(a.cyl(0,202,274,4.5,88)),
            'shield':a.box(0,-67.5,183,140,265,3)}
    for name,s in sweeps.items():
        for k,t in bodies.items():
            if k in a.moving and name!='shield': continue
            if name=='shield' and k=='access_shield': continue
            clearance(s,t,(name,k))
    out.append('Head and crossarm vertical travel 70 mm, independent shield travel 135 mm with head raised')
    # The hatch and all its hardware must move out of the path before withdrawal.
    gauge=a.box(0,-185,116.5,176,468,61)
    for k,t in bodies.items():
        if k in a.DOOR or k=='cup' or k.startswith(('cup_grip','cup_standoff')): continue
        clearance(gauge,t,('withdraw',k))
    out.append('Cup gauge 176 mm wide after 2 mm lift clears opening with hatch fully removed')
    assert not collisions,collisions
    # The three adapters are separate from the loads. Unported stock at 2.7 g/cm³.
    for k in ('weigh_plate','LC3_adapter','LC2_adapter'):
        grams=bodies[k].Volume()*0.0027
        out.append(f'{k}: {grams:.2f} g estimated aluminium before holes/fixtures')
        if k=='LC2_adapter':
            assert 20 < grams < 3010
        else: assert grams < 100
    if a.CUSTOM:
        reserve=bodies['OEM_element_space']
        assert abs(reserve.Volume()-36000)<.01
        gap=min(reserve.distance(bodies[f'pan_rail{i}']) for i in (-1,1))
        assert gap >= 1.99
        out.append(f'Heater envelope to rail gap: {gap:.2f} mm')
    else:
        for i in (-1,1):
            film=bodies[f'heater_3326100_{i}']
            assert abs(film.Volume()-8000)<.01
        gap=bodies['heater_3326100_1'].distance(bodies['heater_3326100_-1'])
        assert abs(gap-2)<1e-5
        out.append(f'Film-to-film minimum distance {gap:.2f} mm at nominal size')
    out.append(f'Vented shell mass excluding spout: {bodies["vented_pan"].Volume()*.0079:.2f} g at 7.9 g/cm³')
    path=a.HERE/(a.STEM+'.step')
    imported=cq.importers.importStep(str(path)).val()
    assert len(imported.Solids())==len(assembly.Solids())
    error=abs(imported.Volume()-assembly.Volume())
    assert error<1,error
    b=imported.BoundingBox()
    out.append(f'STEP volume delta {error:.4f} cubic mm')
    out.append(f'Overall W x D x H: {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm')
    return out


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Checks require assertions')
    result='\n'.join(trial())+'\n'
    print(result)
    (a.HERE/('custom-checks.txt' if a.CUSTOM else 'checks.txt')).write_text(result,encoding='utf-8')
