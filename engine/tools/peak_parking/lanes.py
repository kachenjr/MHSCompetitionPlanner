"""Truck lanes laid on the painted lot lines (site feet, x east / y north).

Lots A and B: each lane is one stall row or one drive aisle, bounded by offsets from the painted row lines in pkg/data
(stalls ~18.5 ft deep). One file per lane, front at the east end. Lot B rows 1-5 run 5 stalls (45 ft) further east (Jarrett, Oct 28).
Lot C: one strip per painted angled bus stall (58.5 deg, ~13.9 ft), front at the bus pull-through side; bands take 1 strip
(1-2 vehicles, stacked 20 ft apart) or 2 side by side (3+). A 14 ft bus lane stays clear along the north end and east side.
Lane behind the school: Lakota West's spot on Oct 24, one file from the Gate D (east) end."""
import math, os, sys
from shapely.geometry import LineString, Polygon, Point
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'logistics_map'))
from maplib import K, SITE, PULL_C

STALL_D, STALL_W = 18.5, 9.0          # perpendicular stall depth, stall width along the row
XW, XE = 90, 303                      # Lots A/B: back (west, the truck lane) and front (east) ends

def _yline(name):
    (x0, y0), (x1, y1) = K[name][0], K[name][-1]
    return lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
LA1, LA2, LA3 = (_yline(n) for n in ('Lot A Lane 1 - single 26 spots south', 'Lot A Lane 2 - Double 23 Spots North/South', 'Lot A Lane 3 - Single 24 Spots North'))
LB1, LB2, LB3 = (_yline(n) for n in ('Lot B Lane 1 - Single 24 Spots South', 'Lot B - Lane 2 Double 31 Spots North 33 Spots South', 'Lot B - Lane 3 Double 32 Spots North 33 Spots South'))

class Lane:
    def __init__(s, id, poly, files, kind):
        s.id, s.poly, s.files, s.kind = id, poly, files, kind      # files: [(front point, unit dir toward the back, length, half-width)]
    @property
    def length(s): return min(f[2] for f in s.files)

def _row(id, lo, hi, xe):
    """lo/hi: functions x -> y for the lane's south/north edges"""
    poly = [(XW, lo(XW)), (xe, lo(xe)), (xe, hi(xe)), (XW, hi(XW))]
    yf = (lo(xe) + hi(xe)) / 2; yb = (lo(XW) + hi(XW)) / 2; L = math.hypot(xe - XW, yf - yb)
    u = ((XW - xe) / L, (yb - yf) / L)
    return Lane(id, poly, [((xe, yf), u, L, 4.6)], 'row')

def lot_a():
    off = lambda f, d: (lambda x: f(x) + d)
    spec = [('A1', off(LA3, 0), off(LA3, STALL_D)), ('A2', off(LA3, STALL_D), off(LA2, -STALL_D)), ('A3', off(LA2, -STALL_D), LA2),
            ('A4', LA2, off(LA2, STALL_D)), ('A5', off(LA2, STALL_D), off(LA1, -STALL_D)), ('A6', off(LA1, -STALL_D), LA1)]
    return [_row(i, lo, hi, XE) for i, lo, hi in spec]

def lot_b(extra_stalls=(5, 5, 5, 5, 5, 0)):
    off = lambda f, d: (lambda x: f(x) + d)
    spec = [('B1', off(LB3, -STALL_D), LB3), ('B2', LB3, off(LB3, STALL_D)), ('B3', off(LB3, STALL_D), off(LB2, -STALL_D)),
            ('B4', off(LB2, -STALL_D), LB2), ('B5', LB2, off(LB2, STALL_D)), ('B6', off(LB2, STALL_D), off(LB1, -STALL_D))]
    return [_row(i, lo, hi, XE + STALL_W * k) for (i, lo, hi), k in zip(spec, extra_stalls)]

# Lot C from KML v9 (Jarrett, Oct 28): "Bus Lane 1..12" drawn over the painted angled bus stalls (1 = north) and the
# "Lot C - Usable Space" outline. They were drawn on Google imagery, which sits a few feet north-west of the paint in our
# aerial; LOTC_SHIFT moves them onto the white lines (fit by matching the drawn stall edges to bright paint pixels).
LOTC_SHIFT = (3.5, -3.0)
STALL_ANG, STALL_P, STALL_PH = 58.5, 13.9, 1.26   # painted stall direction (deg), spacing (ft), line phase: measured from the aerial
PERIM = 14                                         # bus-width lane kept clear along the north end and east side (Jarrett, Oct 28)

def _kml9():
    import json
    d = json.load(open(os.path.join(HERE, '..', '..', '..', 'school', 'kml', 'kml_n10.json')))
    sh = lambda pts: [(x + LOTC_SHIFT[0], y + LOTC_SHIFT[1]) for x, y in pts]
    return sh(d['Lot C - Usable Space']), [sh(d[f'Bus Lane {i}']) for i in range(1, 13)], sh(K['Lot C'])

def lot_c():
    """One Lane per painted stall strip (one file, 1 stall wide), as in the Oct 24 sim (Jarrett, Oct 28):
    buses come in at the north end and follow the sidewalk down the west side to the drop lane, then out toward Gate D.
    Trucks come in at the north end, run down the east side to the farthest free stall, turn in and pull forward to the bus
    line (front = west end); to leave they pull forward into the bus lane and turn toward Gate D. No backing up.
    Strips run from the bus line (west edge of the usable space) to the 14 ft truck lane kept clear along the north end and
    east side. Ids use Jarrett's Bus Lane numbers."""
    usable, bus_lanes, lot = _kml9()
    U = Polygon(usable); c = list(U.exterior.coords)  # usable space: NW(0-1), W/bus line(1-2), S(2-3), E(3-4), N(4-5)
    keep_clear = [LineString([c[3], c[4]]), LineString([c[4], c[5]])]   # east side and north end: the truck lane
    R = U
    for e in keep_clear: R = R.difference(e.buffer(PERIM, cap_style=2))
    R = max(getattr(R, 'geoms', [R]), key=lambda g: g.area)
    a = math.radians(STALL_ANG); u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
    sv = [x * n[0] + y * n[1] for x, y in R.exterior.coords]
    k0, k1 = math.ceil((min(sv) - STALL_PH) / STALL_P), math.floor((max(sv) - STALL_PH) / STALL_P)
    # name each strip after the drawn bus lane it overlaps most
    BL = [Polygon(p) for p in bus_lanes]
    out = []
    for k in range(k0, k1 + 1):
        s0, s1 = STALL_PH + STALL_P * k, STALL_PH + STALL_P * (k + 1); sc = (s0 + s1) / 2
        ref = (n[0] * sc, n[1] * sc); line = LineString([(ref[0] - u[0] * 3000, ref[1] - u[1] * 3000), (ref[0] + u[0] * 3000, ref[1] + u[1] * 3000)]).intersection(R)
        segs = [g for g in getattr(line, 'geoms', [line]) if g.length > 0]
        if not segs: continue
        g = max(segs, key=lambda g: g.length)
        if g.length < 40: continue
        p0, p1 = g.coords[0], g.coords[-1]
        if (p1[0] - p0[0]) * u[0] + (p1[1] - p0[1]) * u[1] < 0: p0, p1 = p1, p0      # p0 = west end (back, at the curb)
        strip = Polygon([(n[0] * s0 - u[0] * 3000, n[1] * s0 - u[1] * 3000), (n[0] * s0 + u[0] * 3000, n[1] * s0 + u[1] * 3000),
                         (n[0] * s1 + u[0] * 3000, n[1] * s1 + u[1] * 3000), (n[0] * s1 - u[0] * 3000, n[1] * s1 - u[1] * 3000)]).intersection(R)
        strip = max(getattr(strip, 'geoms', [strip]), key=lambda q: q.area)
        num = 1 + max(range(12), key=lambda i: BL[i].intersection(strip).area)
        L = Lane(f'C{num}', list(strip.exterior.coords), [(p0, u, g.length - 2, 4.3)], 'stall'); L.num = num; L.k = k
        out.append(L)
    # strips past either end of the drawn lanes get the next numbers (0 north of Bus Lane 1, 13 south of Bus Lane 12)
    import statistics
    c0 = statistics.median(L.num + L.k for L in out)
    for L in out: L.num = int(round(c0 - L.k)); L.id = f'C{L.num}'
    out.sort(key=lambda L: -L.num)                 # south first
    return out, STALL_ANG, STALL_P, list(R.exterior.coords), list(U.exterior.coords)

def behind_school():
    pts = next(b['pts'] for b in SITE['bays'] if b['name'].startswith('Lakota'))
    h = len(pts) // 2; top, bot = pts[:h], pts[h:][::-1]
    cl = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(top, bot)][::-1]       # centerline, east (Gate D) -> west
    return Lane('L1', pts, [('poly', cl)], 'behind')

if __name__ == '__main__':
    for L in lot_a() + lot_b(): print(L.id, round(L.length), 'ft')
    lc, ang, sw, _, _ = lot_c(); print('Lot C stall angle %.1f deg, stall %.1f ft' % (ang, sw))
    for L in lc: print(L.id, [round(f[2]) for f in L.files])
