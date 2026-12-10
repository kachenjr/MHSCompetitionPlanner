"""Day simulation for one event: every truck, trailer and bus from arrival to departure on the locked parking plan.
   python3 tools/day_sim/day_sim.py <event_dir> <plan.json> [out.html]
No simulation of crowds or spectators: vehicles only. Timing rules (Jarrett, Oct 29):
  - trucks arrive 30 min before check-in, a band's vehicles ~40 s apart; buses ~7 min after their trucks (as on Oct 24)
  - buses drop students (5 min) at their warm-up's drop-off, then park in the bus lot at Gate E (south row first)
  - after prelims awards, non-finalists more than ~1 h from home leave, farthest first; the top 10 and close-to-home bands stay
    through finals and leave after finals awards. Students walk to the bus lot; trucks leave first, buses ~8 min later.
  - a band at the back of a shared lane can't leave before the band in front of it (it waits).
Geometry: tools/peak_parking/lanes.py (lanes and stalls), tools/logistics_map/maplib.py (routes), buslot.json (bus bays)."""
import base64, csv, io, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'peak_parking')); sys.path.insert(0, os.path.join(HERE, '..', 'logistics_map'))
from lanes import lot_a, lot_b, lot_c, behind_school
from bands import load, items, run, need, LEN, GAP, UNKNOWN
from maplib import aerial, R_C, BUS_AB, BUS_C, BUS_E, GEB, PULL_AB, LANE, BUS

if __name__ == '__main__': EV, PLAN = sys.argv[1], sys.argv[2]; OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(EV, 'day_sim.html')
else: EV, PLAN = os.environ['AA_EVENT'], os.environ['AA_PLAN']   # imported by pkg/gen_aa.py (the site's simulation)
P = json.load(open(PLAN)); B = load(EV, P.get('rotation'))
BL = json.load(open(os.path.join(HERE, 'buslot.json')))
EVENT = json.load(open(os.path.join(EV, 'sim.json')))       # times and labels for this event's day simulation (event.json is the app's config)
T_PRELIM_AWARDS, T_FINALS, T_FINALS_AWARDS = EVENT['prelims_awards'], EVENT['finals_start'], EVENT['finals_awards']
FINALISTS = set() if os.environ.get('AA_NO_FINALISTS') else set(EVENT['finalists'])   # the site's sim never uses our finalist guesses (Jarrett, Nov 2)
STAY_IF_UNDER = EVENT.get('stay_if_drive_under_min', 60)
EST_BUSES = EVENT.get('buses_if_unknown', 2)
SPEED = 880          # ft/min on campus (~10 mph)
ROAD = 2200          # ft/min on Belvo / Gebhart (~25 mph)
WID = {'B': 8.5, 'T': 8.5, 'S': 8.5, 'C': 8.5, 'P': 6.5, '?': 8.5}
BUS_LEN, BUS_W = 40, 8.5

buses = {}
for r in csv.DictReader(open(os.path.join(EV, 'vehicles.csv'))):
    buses[r['short']] = (int(r['passenger_buses']), False) if r['passenger_buses'] != '' else (EST_BUSES, True)

# ---------------------------------------------------------------- where each band parks (poses)
def pose(f, t, l):
    (x, y), u, L, half = f
    c = (x + u[0] * (t + l / 2), y + u[1] * (t + l / 2))
    return c, math.atan2(-u[1], -u[0])        # facing the front of the lane
LAB = {L.id: L for L in lot_a() + lot_b()}
LCS, _, _, C_TRUCK, C_LOT = lot_c(); LC = {L.id: L for L in LCS}
LS = behind_school()
slots = {}           # band -> list of dict(kind, len, c, h, lane, front, u, back)
lane_of = {}
for lid, bands in P['lanes'].items():
    L = LAB[lid]; f = L.files[0]
    bands = sorted(bands, key=lambda s: B[s]['checkin'])       # first in takes the front (east end)
    P['lanes'][lid] = bands
    total = sum(need(B[s]) for s in bands) + GAP * max(0, len(bands) - 1)
    spread = max(0, (f[2] - 2 - total) / 2) if (lid in P.get('spread', []) and len(bands) == 2) else 0
    t = 2; prev = None
    for s in bands:
        if prev is not None:
            t += GAP + spread
            # parking bays (Nov 2): every lane is two bays, front and back half; the second school starts at the back bay
            # (the middle of the lane) when it fits there, so the bay names the crew uses match where the trucks are
            if t <= f[2] / 2 + 1 and f[2] / 2 + 1 + need(B[s]) <= f[2] - 1: t = f[2] / 2 + 1
        lane_of[s] = lid; out = []
        for j, (k, l) in enumerate(items(B[s])):
            if j: t += GAP
            c, h = pose(f, t, l); out.append(dict(kind=k, len=l, c=c, h=h)); t += l
        slots[s] = out; prev = s
STACK = 20
for a in P.get('lotC', []):
    s = a['band']; b = B[s]; kinds = a['files'] if b['veh'] is not None else [['?']]; out = []
    for sid, ks in zip(a['stalls'], kinds):
        f = LC[sid].files[0]; t = 2
        for k in ks:
            l = LEN.get(k, UNKNOWN); c, h = pose(f, t, l); out.append(dict(kind=k, len=l, c=c, h=h, stall=sid)); t += l + STACK
    slots[s] = out; lane_of[s] = 'C ' + '–'.join(x[1:] for x in (a['stalls'][0], a['stalls'][-1])) if len(a['stalls']) > 1 else 'C ' + a['stalls'][0][1:]
cl = LS.files[0][1]; cum = [0]
for p, q in zip(cl, cl[1:]): cum.append(cum[-1] + math.dist(p, q))
def along(d):
    for k in range(len(cl) - 1):
        if d <= cum[k + 1] or k == len(cl) - 2:
            p, q = cl[k], cl[k + 1]; g = (d - cum[k]) / (cum[k + 1] - cum[k])
            return (p[0] + (q[0] - p[0]) * g, p[1] + (q[1] - p[1]) * g), math.atan2(q[1] - p[1], q[0] - p[0])
for s in P.get('behind', []):
    d = 4; out = []
    for k, l in items(B[s]):
        c, h = along(d + l / 2); out.append(dict(kind=k, len=l, c=c, h=h, d=d)); d += l + GAP
    slots[s] = out; lane_of[s] = 'Behind school'
assert sorted(slots) == sorted(B), set(B) ^ set(slots)

# ---------------------------------------------------------------- routes
BELVO_E = (1529, 401); BELVO_W = (-90, 394); GEB_S = [q for q in GEB if q[1] < 404]        # Gebhart, south -> north
def geb_north(y_to): return [q for q in GEB_S if q[1] > y_to]
def geb_south(y_from): return [q for q in GEB_S[::-1] if q[1] > y_from]
from lanes import _kml9, LOTC_SHIFT
_usable = _kml9()[0]
def off(p, q, d):     # point p moved d ft to the left of direction p->q
    dx, dy = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dy); return (p[0] - dy / n * d, p[1] + dx / n * d)
W0, W1 = _usable[1], _usable[2]                    # Lot C bus line (north -> south)
DROP_C = [off(W0, W1, -6), off(W1, W0, 6)]          # 6 ft west of it, north -> south
NE = _usable[4]; SE = _usable[3]
ne_in = (NE[0] - 10, NE[1] - 12)

AROUND_W = [(790, -196), (700, -206), (640, -207), (607, -192), (592, -160), (585, -110), (565, -65), (505, 40), (455, 105), (425, 140), (410, 170)]   # band room -> west side -> Gate B lane
def path_len(pts): return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
def truck_in(s, v):
    a = B[s]['area']; lid = lane_of[s]
    if lid == 'Behind school':
        return [BELVO_E] + geb_north(-236) + [(1490, -236), cl[0]] + [along(x)[0] for x in range(0, int(v['d'] + v['len'] / 2), 20)] + [v['c']]
    if lid.startswith('C'):
        L = LC[v['stall']]; (fx, fy), u, ln, half = L.files[0]
        be = (fx + u[0] * ln, fy + u[1] * ln); lane_pt = (be[0] + u[0] * 7, be[1] + u[1] * 7)
        return [BELVO_E, (1171, 400)] + R_C + [ne_in, lane_pt, be, v['c']]
    L = LAB[lid]; (fx, fy), u, ln, half = L.files[0]; back = (fx + u[0] * ln, fy + u[1] * ln)
    return [BELVO_E, (69, 400), (69, 366), (70, 330), (70, back[1]), (back[0] - 4, back[1]), v['c']]
def truck_out(s, v):
    lid = lane_of[s]
    if lid == 'Behind school':   # Nov 5 (Jarrett): the lane is one-way westbound, so they carry on around the school: past the band
        # room, up the west side to the Gate B lane, and out Gate B like the Lot A/B trucks
        return ([v['c']] + [along(x)[0] for x in range(int(v['d'] + v['len'] / 2), int(cum[-1]), 20)] + [cl[-1]] + AROUND_W
                + [(414, 250), (420, 340), (428, 385), (440, 392), BELVO_E, (1700, 401)])
    if lid.startswith('C'):
        L = LC[v['stall']]; (fx, fy), u, ln, half = L.files[0]
        fr = (fx - u[0] * 8, fy - u[1] * 8)
        return [v['c'], (fx, fy), fr, DROP_C[1], (1342, -168)] + BUS_C[1:] + geb_south(-240) + [BELVO_E, (1700, 401)]
    L = LAB[lid]; (fx, fy), u, ln, half = L.files[0]; e = (fx + 8, fy)
    if lid.startswith('A'): mid = [(330, fy), (330, 186), (362, 170), (392, 156)]
    else: mid = [(385, fy), (395, 152)]
    return [v['c'], e] + mid + [(410, 170), (414, 250), (420, 340), (428, 385), (440, 392), BELVO_E, (1700, 401)]
def lot_lane(x_to):
    return [(x, y) for x, y in zip(BL['laneX'], BL['laneY']) if x >= x_to]
DROP_GAP = 46        # buses drop one behind the other, 46 ft apart (as in the Oct 24 sim), the first one furthest along
def bus_drop(s, j):
    if B[s]['area'] in 'AB': return (268 - DROP_GAP * j, 175)
    (ax, ay), (bx, by) = DROP_C; L = math.dist(DROP_C[0], DROP_C[1]); d = max(10, L - 14 - DROP_GAP * j) / L
    return (ax + (bx - ax) * d, ay + (by - ay) * d)
def bus_in(s, bay, j=0):
    drop = bus_drop(s, j)
    if B[s]['area'] in 'AB':
        pre = [BELVO_E, (69, 400), (69, 366), (70, 330), (70, 175), (84, 175), drop]
        post = [(292, 175)] + BUS_AB + BUS_E
    else:
        pre = [BELVO_E, (1171, 400)] + R_C + [DROP_C[0], drop]
        post = [DROP_C[1], (1342, -168)] + BUS_C[1:] + BUS_E
    post = post + lot_lane(bay['aisle'][0]) + [tuple(bay['aisle']), tuple(bay['c'])]
    return pre, post
def bus_out(bay):
    back = lot_lane(bay['aisle'][0])[::-1]
    return [tuple(bay['c']), tuple(bay['aisle'])] + back + [(1290, -1252), (1350, -1262), (1422, -1268), (1442, -1268)] + geb_south(-1268) + [BELVO_E, (1700, 401)]

# ---------------------------------------------------------------- schedule
def leave_plan():
    out = {}
    go = [s for s in B if s not in FINALISTS and B[s]['drive'] >= STAY_IF_UNDER]
    stay = [s for s in B if s not in go]
    for k, s in enumerate(sorted(go, key=lambda s: -B[s]['drive'])): out[s] = T_PRELIM_AWARDS + 15 + 4 * k
    for k, s in enumerate(sorted(stay, key=lambda s: -B[s]['drive'])): out[s] = T_FINALS_AWARDS + 15 + 3 * k
    # back of a shared lane waits for the front band
    waits = []
    for lid, bands in P['lanes'].items():
        for front, backb in zip(bands, bands[1:]):
            if out[backb] < out[front] + 2: waits.append((backb, front, out[front] + 2 - out[backb])); out[backb] = out[front] + 2
    return out, waits, set(go)
LEAVE, WAITS, GOERS = leave_plan()

V = []       # vehicles: dict(band, kind, len, wid, segs=[(t0, pts, speed)], park=(t_park, t_out))
bay_free = [-1e9] * len(BL['bays']); overflow_used = 0
events = []
for s in sorted(B, key=lambda s: B[s]['checkin']):
    b = B[s]; t_arr = b['checkin'] - 30
    for j, v in enumerate(slots[s]):
        tin = t_arr + 0.7 * j; pin = truck_in(s, v); t_park = tin + path_len(pin) / SPEED
        tout = LEAVE[s] + 0.7 * j; pout = truck_out(s, v)
        V.append(dict(band=s, kind=v['kind'], len=v['len'], wid=WID[v['kind']], segs=[[round(tin, 2), pin, SPEED], [round(tout, 2), pout, SPEED]],
                      park=[round(t_park, 2), round(tout, 2)], where=lane_of[s]))
    nb, est = buses[s]
    for j in range(nb):
        tb = t_arr + 7 + 0.6 * j
        k = next((i for i, fr in enumerate(bay_free) if fr <= tb), None)
        tbo = LEAVE[s] + 8 + 0.6 * j
        if k is None: overflow_used += 1; k = 0
        bay = BL['bays'][k]; bay_free[k] = tbo + 5
        pre, post = bus_in(s, bay, j)
        t_drop = tb + path_len(pre) / SPEED; t_go = t_drop + 5; t_lot = t_go + path_len(post) / SPEED
        V.append(dict(band=s, kind='BUS', len=BUS_LEN, wid=BUS_W, est=est, bay=k, drop=bus_drop(s, j), t_drop=round(t_drop, 2),
                      segs=[[round(tb, 2), pre, SPEED], [round(t_go, 2), post, SPEED], [round(tbo, 2), bus_out(bay), SPEED]],
                      park=[round(t_lot, 2), round(tbo, 2)], where='Bus lot'))

# ---------------------------------------------------------------- counts per minute and the page (run as a script)
def _main():
    T0, T1 = 6 * 60 + 30, 23 * 60
    def parked_at(v, t): return v['park'][0] <= t < v['park'][1]
    series = {'bus': [], 'trucks': [], 'bands': []}
    for t in range(T0, T1 + 1):
        series['bus'].append(sum(1 for v in V if v['kind'] == 'BUS' and parked_at(v, t)))
        series['trucks'].append(sum(1 for v in V if v['kind'] != 'BUS' and parked_at(v, t)))
        series['bands'].append(sum(1 for s in B if B[s]['checkin'] - 30 <= t < LEAVE[s] + 10))
    mb = max(series['bus']); t_mb = [T0 + i for i, x in enumerate(series['bus']) if x == mb]
    mt = max(series['trucks'])
    def hm(t): t = int(round(t)); h = t // 60; return f"{(h - 1) % 12 + 1}:{t % 60:02d} {'AM' if h < 12 else 'PM'}"
    print(f'vehicles {len(V)} | max buses in lot {mb} from {hm(t_mb[0])} to {hm(t_mb[-1])} | max equipment parked {mt} | overflow used {overflow_used}')
    print('waits:', [(a, b, round(d)) for a, b, d in WAITS])
    print('leaving after prelims:', ', '.join(sorted(GOERS, key=lambda s: LEAVE[s])))

    # ---------------------------------------------------------------- page
    XL, XR, YT, YB = -60, 1620, 420, -1345
    img = aerial(XL, XR, YT, YB, 1.5)
    lanes_draw = [L.poly for L in lot_a() + lot_b()] + [L.poly for L in LCS] + [LS.poly]
    bays_draw = [[b['c'], b['aisle']] for b in BL['bays']]
    COLS = {'finalist': '#1d5fd0', 'bubble': '#d98a00', 'other': '#6b6b6b'}
    band_info = {s: dict(tier=B[s]['tier'], rank=B[s]['rank'], area=B[s]['area'], ci=B[s]['checkin'], leave=LEAVE[s], where=lane_of[s],
                         goer=s in GOERS, buses=buses[s][0], est=buses[s][1], unk=B[s]['veh'] is None) for s in B}
    DATA = dict(view=[XL, XR, YT, YB], T0=T0, T1=T1, V=V, lanes=lanes_draw, bays=bays_draw, bands=band_info, cols=COLS, series=series,
                marks=[[b['checkin'], ''] for b in B.values()], events=EVENT['marks'], title=EVENT['title'], maxbus=[mb, t_mb[0], t_mb[-1]],
                views=EVENT['views'], waits=[[a, b, round(d)] for a, b, d in WAITS])
    def rnd(o):
        if isinstance(o, float): return round(o, 1)
        if isinstance(o, (list, tuple)): return [rnd(x) for x in o]
        if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
        return o
    html = open(os.path.join(HERE, 'template.html')).read()
    html = html.replace('/*DATA*/null', json.dumps(rnd(DATA), separators=(',', ':'))).replace('IMGDATA', img).replace('{{TITLE}}', EVENT['title'])
    open(OUT, 'w').write(html); print('wrote', OUT, round(len(html) / 1e6, 2), 'MB')

if __name__ == '__main__': _main()
