"""Parking bays: fixed, named places in the truck lots that stay the same whatever the plan (Jarrett, Nov 2).
Lots A and B: every lane is two bays. Numbered from the top right of each lot (up = north on our maps): A1 is the top lane's
right (front, east) half, A2 its left (back) half, A3/A4 the next lane down, ... so odd bays are always the front, the first
ones out. Lot C: one bay per painted stall, C1 (top) to C12 (bottom), Jarrett's Bus Lane numbers. L1: the lane behind the
school (Gate D). A school is in the bays its planned trucks cover (day_sim puts the second school in a lane at the start of the back bay
when it fits); a school that needs more than half a lane takes both (A1 + A2), and then a bay can hold two schools.
    python3 tools/peak_parking/bays.py <plan.json> <event_dir>   prints the plan in bays
© 2026 Short Guy Studios."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lanes import lot_a, lot_b, lot_c, behind_school

def _mid(p, q): return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)

def bays():
    """[{id, lot, lane, part, pts, len, front, u, label}] in lot order"""
    out = []
    for lot, lanes in (('A', lot_a()), ('B', lot_b())):
        n = 1
        for row, L in enumerate(sorted(lanes, key=lambda L: -L.files[0][0][1])):      # top lane first
            (fx, fy), u, ln, half = L.files[0]
            bl, fl, fh, bh = L.poly                                                    # back-low, front-low, front-high, back-high
            ml, mh = _mid(bl, fl), _mid(bh, fh); mid = (fx + u[0] * ln / 2, fy + u[1] * ln / 2)
            out.append(dict(id=f'{lot}{n}', lot=lot, lane=L.id, part='front', pts=[ml, fl, fh, mh], len=ln / 2, front=(fx, fy), u=u,
                            label=f'Lot {lot}, lane {row + 1} from the top, right (front) half'))
            out.append(dict(id=f'{lot}{n + 1}', lot=lot, lane=L.id, part='back', pts=[bl, ml, mh, bh], len=ln / 2, front=mid, u=u,
                            label=f'Lot {lot}, lane {row + 1} from the top, left (back) half'))
            n += 2
    for L in sorted(lot_c()[0], key=lambda L: L.num):
        (fx, fy), u, ln, half = L.files[0]
        out.append(dict(id=f'C{L.num}', lot='C', lane=L.id, part='stall', pts=list(L.poly)[:-1], len=ln, front=(fx, fy), u=u,
                        label=f'Lot C, stall {L.num} from the top'))
    S = behind_school(); cl = S.files[0][1]
    out.append(dict(id='L1', lot='L', lane='L1', part='lane', pts=S.poly, len=sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 for a, b in zip(cl, cl[1:])),
                    front=cl[0], u=None, label='The lane behind the school (in at Gate D)'))
    return out

def band_bays(slots, _cache={}):
    """the bays a school's trucks are in, from its parked vehicles ([{c, h, len, ...}], as day_sim's slots): each truck's
    front, middle and back are looked up, so a school that needs more than half a lane takes both bays (A1 + A2)"""
    import math
    from shapely.geometry import Point, Polygon
    if not _cache: _cache.update({b['id']: Polygon(b['pts']).buffer(1) for b in bays()})
    hit = set()
    for v in slots:
        (cx, cy), h = v['c'], v['h']; ux, uy = math.cos(h), math.sin(h)
        for f in (-.45, 0, .45):
            p = Point(cx + ux * v['len'] * f, cy + uy * v['len'] * f)
            hit |= {k for k, g in _cache.items() if g.contains(p)}
    return sorted(hit, key=lambda x: (x[0], int(x[1:])))

def bay_label(ids):
    """['A1','A2'] -> 'Bays A1–A2'; ['C8'] -> 'Bay C8'; ['L1'] -> 'Bay L1 (lane behind the school)'"""
    if ids == ['L1']: return 'Bay L1 (lane behind the school)'
    return f'Bay {ids[0]}' if len(ids) == 1 else f'Bays {ids[0]}–{ids[-1]}'

if __name__ == '__main__':
    os.environ['AA_EVENT'], os.environ['AA_PLAN'], os.environ['AA_NO_FINALISTS'] = sys.argv[2], sys.argv[1], '1'
    sys.path.insert(0, os.path.join(HERE, '..', 'day_sim')); import day_sim as DS
    for b in bays(): print(b['id'], b['lane'], b['part'], round(b['len']), 'ft')
    got = {s: band_bays(DS.slots[s]) for s in DS.slots}
    for s, ids in sorted(got.items(), key=lambda kv: (kv[1][0][0], int(kv[1][0][1:]))): print(f'{bay_label(ids):34s} {s}')
