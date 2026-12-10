"""AA Championships (Nov 7, 2026) day simulation in the same JSON as gen_plans.py, so the repo's sim player (template.html),
build_site_data.py and the site all work unchanged. © 2026 Short Guy Studios.
   python3 gen_aa.py [event_dir] [plan.json]  ->  out/plan_aa_expected.json
Vehicles come from tools/day_sim/day_sim.py (the locked parking plan: lanes, stalls, the lane behind the school, bus lot bays,
who leaves after prelims, waits in shared lanes); buses drop one behind the other, 46 ft apart. Students walk the routes from
the Oct 24 simulation (the band movement map), joined to each band's own trucks. Times here are minutes after 10:00 AM
(negative before 10), like gen_plans. Not simulated: spectator cars, props.
Assumptions (Oct 29-Nov 2, see the event DECISIONS): trucks 30 min before check-in, buses ~7 min after; leave for warm-up
5 min before it starts; leave warm-up 20 min before performing. Nothing here uses who we think will make finals (Jarrett, Nov 2):
bands more than ~1 h from home leave after prelims awards, closer bands stay through finals; finals performances are not drawn."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
EV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs/events/2026-11-07-msba-class-aa-championships')
PLAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(EV, 'plan_best_published.json')
os.environ['AA_EVENT'], os.environ['AA_PLAN'], os.environ['AA_NO_FINALISTS'] = EV, PLAN, '1'
sys.path.insert(0, os.path.join(ROOT, 'tools', 'day_sim'))
import day_sim as DS                                       # runs the vehicle schedule (no page)
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import csv, re
sys.path.insert(0, os.path.join(ROOT, 'tools', 'peak_parking'))
from bays import bays as all_bays, band_bays, bay_label
PB = all_bays()

T10 = 600                                                  # day_sim uses minutes after midnight; here minutes after 10:00
EVT = DS.EVENT; B = DS.B; SCH = {r['short']: r for r in csv.DictReader(open(os.path.join(EV, 'schedule.csv')))}
def mins(s):
    h, m = s.strip().split(':'); m, ap = m[:2], m[-2:].upper(); return (int(h) % 12 + (12 if ap == 'PM' else 0)) * 60 + int(m)
INV = json.load(open(os.path.join(HERE, 'out', 'plan_north_flip_b_expected.json')))   # the Oct 24 sim: static layers and walking routes
LEG = {e['name']: e['legs'] for e in INV['entities'] if e['kind'] == 'band'}
WALK = 220                                                 # ft/min, students (as gen_plans)
VK = {'B': 'box', 'T': 'trailer', 'S': 'semi', 'C': 'cbus', 'P': 'car', '?': 'trailer'}

def plen(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
def R(p): return [round(p[0], 1), round(p[1], 1)]
def leg(t0, pts, speed, rev=False):
    pts = [R(p) for p in pts]; d = {'t0': round(t0 - T10, 3), 't1': round(t0 - T10 + max(0.2, plen(pts) / speed), 3), 'pts': pts}
    if rev: d['rev'] = 1
    return d
def attach_start(pt, tpl):
    """walk from pt onto a template route at its nearest point, then follow it"""
    L = LineString(tpl); d = L.project(Point(pt)); j = L.interpolate(d).coords[0]
    return [pt, j] + [q for q in tpl if L.project(Point(q)) > d + 0.5]
def attach_end(tpl, pt): return attach_start(pt, tpl[::-1])[::-1]
# Lots A and B: students walk their own lane to its front (east) end, then pick up the route where it leaves the lot; coming back
# they follow the route to the lot's edge, then along the edge and down their lane (no cutting across other lanes).
LOT_AB = {k: unary_union([Polygon(L.poly) for lid, L in DS.LAB.items() if lid[0] == k]).buffer(3) for k in 'AB'}
def lane_ends(s):
    (fx, fy), u, ln, half = DS.LAB[DS.lane_of[s]].files[0]; return (fx, fy), (fx + u[0] * ln, fy + u[1] * ln)
def _outside_after_exit(tpl, lot):
    """the part of a route after it first leaves the lot (None if it never does)"""
    line = LineString(tpl); out = line.difference(LOT_AB[lot])
    parts = sorted(getattr(out, 'geoms', [out]), key=lambda g: line.project(Point(g.coords[0])))
    keep = [g for g in parts if g.length > 25]
    if not keep: return None
    d = line.project(Point(keep[0].coords[0])); return [line.interpolate(d).coords[0]] + [q for q in tpl if line.project(Point(q)) > d + 0.5]
def from_lane(s, lotpt, tpl, lot):
    """down the lane to its front (east) end, then onto the route at the point nearest there"""
    front, _ = lane_ends(s); rest = _outside_after_exit(tpl, lot)
    if not rest: return attach_start(lotpt, tpl)
    return [lotpt, (front[0], lotpt[1])] + attach_start((front[0], lotpt[1]), rest)[1:]
def to_lane(s, lotpt, tpl, lot):
    """the route up to the point nearest the lane's back (west) end, then up the lane"""
    _, back = lane_ends(s); rest = _outside_after_exit(tpl[::-1], lot)
    if not rest: return attach_end(tpl, lotpt)
    return attach_start((back[0], lotpt[1]), rest)[1:][::-1] + [(back[0], lotpt[1]), lotpt]

# ---- route templates (Oct 24 sim), by lot: A, B, C, S (= lane behind the school)
TO_WU = {('A', 'A'): LEG['John Hardin'][1], ('A', 'B'): LEG['Waynesville'][1], ('B', 'A'): LEG['National Trail'][1], ('B', 'B'): LEG['Grant County'][1],
         ('C', 'C'): LEG['Madison'][1], ('S', 'C'): LEG['Lakota West'][4]}
TO_FIELD = {'A': LEG['National Trail'][2], 'B': LEG['Grant County'][2], 'C': LEG['Madison'][2]}
ON_FIELD = LEG['National Trail'][3]['pts']
BACK = {'A': LEG['John Hardin'][4], 'B': LEG['National Trail'][4], 'C': LEG['Madison'][4], 'S': LEG['Lakota West'][3]}
TO_STANDS = {'A': LEG['John Hardin'][5], 'B': LEG['National Trail'][5], 'C': LEG['Madison'][5], 'S': LEG['Lakota West'][8]}
TO_BUSES = LEG['National Trail'][6]
TPL = lambda d, k: d[k]['pts']

def lot_key(s):
    w = DS.lane_of[s]; return 'S' if w == 'Behind school' else 'C' if w.startswith('C') else w[0]
def lot_label(s):          # 'Lot A, Bays A1–A2' / 'Lot C, Bay C8' / 'Lane behind the school (Gate D), Bay L1' (Nov 2: bays replace lanes)
    ids = band_bays(DS.slots[s]); lot = ids[0][0]
    where = 'Lane behind the school (Gate D)' if lot == 'L' else f'Lot {lot}'
    return f"{where}, {bay_label(ids).replace(' (lane behind the school)', '')}"
GATE_IN = {'A': 'Gate A', 'B': 'Gate A', 'C': 'Gate C', 'S': 'Gate D'}

PA, FA = EVT['prelims_awards'], EVT['finals_awards']

# the bay grid: every bay outlined and named, all day (the truck areas below fill each school's bays while its trucks are in)
entities, bays, bands_out, trucks_out, lotlabel = [], [{'name': b['id'], 'style': 'grid', 'pts': [R(p) for p in b['pts']]} for b in PB], [], {}, {}
BYID = {b['id']: b for b in PB}
veh = {s: [v for v in DS.V if v['band'] == s] for s in B}
for s in sorted(B, key=lambda s: B[s]['checkin']):
    b = B[s]; r = SCH[s]; lot = lot_key(s); wu = r['warm_up_area']; ci = b['checkin']; wus = mins(r['warm_up']); perf = mins(r['perform'])
    leave = DS.LEAVE[s]; vs = veh[s]; trucks = [v for v in vs if v['kind'] != 'BUS']; buses = [v for v in vs if v['kind'] == 'BUS']
    # vehicles
    for j, v in enumerate(trucks):
        (t_in, p_in, sp), (t_out, p_out, sp2) = v['segs']
        entities.append({'kind': 'truck', 'name': f'{s} {VK[v["kind"]]} {j + 1}', 'legs': [leg(t_in, p_in, sp), leg(t_out, p_out, sp2)], 'vkind': VK[v['kind']], 'band': s})
    for j, v in enumerate(buses):
        entities.append({'kind': 'bus', 'name': f'{s} bus {j + 1}', 'legs': [leg(t, p, sp) for t, p, sp in v['segs']], 'band': s})
    # where the band gathers: the middle of its own vehicles; its parking area for the map
    cs = [DS.slots[s][k]['c'] for k in range(len(DS.slots[s]))]; lotpt = (sum(c[0] for c in cs) / len(cs), sum(c[1] for c in cs) / len(cs))
    my_bays = band_bays(DS.slots[s])
    t_out_last = max(v['segs'][1][0] for v in trucks) if trucks else leave
    for k, bid in enumerate(my_bays):   # the school's bays fill while its trucks are there (named once, on the first)
        bays.append({'name': s if k == 0 else '', 'style': 'truck', 'pts': [R(p) for p in BYID[bid]['pts']], 't0': round(ci - 45 - T10, 1), 't1': round(t_out_last + 1 - T10, 1)})
    lotlabel[s] = lot_label(s)
    # students
    t_drop = min((v['t_drop'] for v in buses), default=ci - 23); drop = buses[0]['drop'] if buses else lotpt
    if lot in 'AB': walk_in = [drop, (lotpt[0], 175), lotpt]
    elif lot == 'C': walk_in = [drop, lotpt]
    else: walk_in = [drop, (1340, -205), lotpt]
    tw = TPL(TO_WU, (lot, wu)) if (lot, wu) in TO_WU else TPL(TO_WU, (lot, 'C'))
    if lot in 'AB':
        to_wu = from_lane(s, lotpt, tw, lot); back = to_lane(s, lotpt, TPL(BACK, lot), lot); to_stands = from_lane(s, lotpt, TPL(TO_STANDS, lot), lot)
    else:
        to_wu = attach_start(lotpt, tw); back = attach_end(TPL(BACK, lot), lotpt); to_stands = attach_start(lotpt, TPL(TO_STANDS, lot))
    to_field = TPL(TO_FIELD, wu)
    t_wu = wus - max(5, plen(to_wu) / WALK); t_fld = min(perf - 20, perf - 10 - plen(to_field) / WALK)
    legs = [leg(t_drop + 0.5, walk_in, WALK), leg(t_wu, to_wu, WALK), leg(t_fld, to_field, WALK), leg(perf - 1, ON_FIELD, WALK), leg(perf + 10, back, WALK)]
    t_back = perf + 10 + plen(back) / WALK; t_st = t_back + 15
    legs.append(leg(t_st, to_stands, WALK))
    bay_pt = tuple(DS.BL['bays'][buses[0]['bay']]['c']) if buses else lotpt
    legs.append(leg(leave - 10 - plen(TO_BUSES['pts']) / WALK, TO_BUSES['pts'][:-1] + [bay_pt] if buses else to_stands[::-1], WALK))
    tl = [('trucks_arrive', ci - 30, f'Trucks arrive ({GATE_IN[lot]})'), ('buses_drop', t_drop, 'Buses drop off'), ('checkin', ci, 'Check in by'),
          ('leave_for_wu', t_wu, f'Leave trucks for Warm-up {wu}'), ('wu_start', wus, f'Warm-up {wu} starts'), ('leave_for_field', t_fld, 'Warm-up ends: leave for the field'),
          ('water', perf - 15, 'Water'), ('at_gate', perf - 10, 'At the gate'), ('perform', perf, 'Perform (prelims)'), ('back_to_trucks', perf + 10, 'Off the field: back to trucks'),
          ('to_stands', t_st, 'Walk to the stands'), ('dm_report', PA - 15, 'Drum majors report to the flag pole'), ('awards', PA, 'Prelims awards'),
          ('finals', EVT['finals_start'], 'Finals (top 10)'), ('finals_awards', FA, 'Finals awards'),
          ('to_buses', leave - 10, 'Leave for the buses'), ('trucks_leave', leave, 'Trucks leave')]
    # finals and finals awards are event times: on every band's timeline (no guesses about who makes it)
    tl = sorted(({'key': k, 't': round(t - T10, 2), 'label': lab} for k, t, lab in tl), key=lambda x: x['t'])
    entities.append({'kind': 'band', 'name': s, 'legs': legs, 'size': 8, 'students': 60, 'cls': 'AA', 'timeline': tl})
    nb = len(buses); kinds = [v['kind'] for v in trucks]
    bands_out.append({'name': s, 'cls': 'AA', 'area': (wu if lot in 'AB' else 'L' if lot == 'S' else 'C'), 'checkin': ci - T10, 'wu': wu, 'wustart': wus - T10, 'perform': perf - T10,
                      'semis': kinds.count('S'), 'boxes': kinds.count('B'), 'trailers': kinds.count('T') + kinds.count('C'), 'buses': nb,
                      'leaves': leave - T10, 'estimated': b['veh'] is None, 'bays': my_bays})
    trucks_out[s] = {'in': ci - 30 - T10, 'out': leave - T10, 'area': lot}

# ---- static layers: the Oct 24 map pieces that still apply (spectator rows clear of the AA truck lanes, handicap, bus pull-through)
S0 = INV['static']; AAL = unary_union([Polygon(L.poly) for L in list(DS.LAB.values())])
KEEP_OTHER = ('bus pull-through', 'bus drop (Lot C)', 'Gate A: trucks', 'All-day spectator entrance', 'Water station', 'EXIT ONLY')
for b0 in S0['bays']:
    if b0['style'] == 'truck': continue
    if b0['style'] == 'spec' and b0['name'][:1] == 'B' and Polygon(b0['pts']).intersects(AAL.buffer(-1)): continue      # now an AA truck lane
    if b0['style'] in ('spec',) and b0.get('t0') is None or b0['name'] == '' or any(b0['name'].startswith(k) for k in KEEP_OTHER):
        b = {k: v for k, v in b0.items() if k not in ('t0', 't1')}
        # spectator rows: 'B9 (26): spectators' -> 'Lane 9 (26): spectators' (Nov 2: B9 is now a truck bay, and the crew call these Lane 4, 5...)
        b['name'] = re.sub(r'^B(\d+[a-z]?)[NS]?\s', r'Lane \1 ', b['name']) if b['style'] == 'spec' else b['name']
        b['name'] = b['name'].replace(' (until 5:31)', '')   # the Invitational's evening switch; at AA trucks leave this way all day
        bays.append(b)
kml = dict(S0['kml']); kml.update(json.load(open(os.path.join(HERE, 'data', 'kml_n10.json'))))
static = {'kml': kml, 'bays': bays, 'parkBays': [{'id': b['id'], 'lot': b['lot'], 'pts': [R(p) for p in b['pts']], 'len': round(b['len']), 'label': b['label']} for b in PB], 'awards': [PA - T10, FA - T10], 'posts': S0['posts'], 'paths': S0['paths'],
          'scenario': 'AA Championships · locked plan (no rotation)', 'plan': 'aa', 'demand': 'expected', 'buslot_cap': S0['buslot_cap'],
          'buslot_south_row': S0['buslot_south_row'], 'overflow_buses': 0, 'spec_caps': S0['spec_caps'], 'spec_cap_total': S0['spec_cap_total'],
          'row1_opens': None, 'notes': [f'{a} waits {round(d)} min for {f} to pull out' for a, f, d in DS.WAITS], 'cars': {}, 'holds': [], 'early_dep': {},
          'event': {'title': 'MSBA Class AA Championships', 'date': '2026-11-07', 'finals_start': EVT['finals_start'] - T10, 'prelims_awards': PA - T10,
                    'finals_awards': FA - T10, 't_min': 6 * 60 + 30 - T10, 't_max': 23 * 60 - T10}}
OUT = {'entities': entities, 'static': static, 'bands': bands_out, 'trucks': trucks_out, 'lotlabel': lotlabel, 'carlog': [], 'grasslog': [], 'streetlog': []}
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); fn = os.path.join(HERE, 'out', 'plan_aa_expected.json')
json.dump(OUT, open(fn, 'w'), separators=(',', ':'))
print('wrote', fn, f'{len(bands_out)} bands, {sum(e["kind"] == "truck" for e in entities)} trucks, {sum(e["kind"] == "bus" for e in entities)} buses,',
      f'{len(bays)} bays')
