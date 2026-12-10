"""Volunteer pages data: python build_volunteers.py ../site  ->  <site>/src/data/volunteers.json
Roles and shifts come from volunteer_roles.py; each role's "what happens when" timeline is computed from the V1.4 plan
(out/plan_north_flip_b_expected.json) and the site data, so it always matches the packets and the simulation.
The crew sign-in code lives in <site>/tokens/crew-code.txt (not in git); only its sha256 goes into internal/src/data/crew.json."""
import json, math, os, sys, re, hashlib, secrets
import volunteer_roles as V

SITE = sys.argv[1] if len(sys.argv) > 1 else '../site'
AA = os.environ.get('PLAN') == 'aa'   # AA Championships (Nov 3): PLAN=aa python3 build_volunteers.py ../site
D = json.load(open('out/plan_aa_expected.json' if AA else 'out/plan_north_flip_b_expected.json')); S = json.load(open(f'{SITE}/src/data/site.json'))
# AA: every job's shifts come from the SignUpGenius export (sug_status.py writes data/sug_shifts.json, times only, no names)
_sug = json.load(open('data/sug_shifts.json')) if AA and os.path.exists('data/sug_shifts.json') else {}
SUG_SHIFTS, SUG_ALLDAY = _sug.get('shifts', {}), set(_sug.get('allDay', []))
K = json.load(open('data/kml.json'))
for f in ('data/kml_v4.json', 'data/kml_n1.json', 'data/kml_n2.json', 'data/kml_n3.json', 'data/kml_n4.json', 'data/kml_n5.json'):   # n5 (Oct 22, KML v7): Volunteer Parking (Calvary Baptist Church), Overflow Parking
    if os.path.exists(f): K.update(json.load(open(f)))
# Volunteer-only shapes (not in the KML): the truck part of Lot B (the early bands' five lanes, not the spectator rows) and the
# truck attendant's spot on the Gate A truck lane where Lots A and B meet (they lead each truck to its lane).
K['Lot A/B Director Check In'] = json.load(open('data/kml_n10.json'))['Lot A/B Director Check In']   # Nov 7 (Jarrett, KML 10): moved to the east end between Lots A and B
K['Truck Lot B'] = [(88, 58), (306, 58), (306, 168), (88, 168)]
K['Gate A truck post'] = [(72, 198)]
K['Gate C truck post'] = [(1163, 292)]   # just inside Gate C, where the drive turns east to Lot C
K['Field Manager'] = [(770, -350), (770, -362)]   # Nov 6 (Jarrett): top right of the field, just outside the north end zone's east corner (the field monitor is bottom left)
BANDS = S['bands']; ENTS = D['entities']

def T(s):   # '1:15 PM' -> minutes after 10:00; 'Fri 5:00 PM' = the night before (AA setup)
    prev = s.strip().upper().startswith('FRI'); m = re.search(r'(\d+):(\d+)\s*([AP])M', s.strip().upper()); h, mi, ap = int(m[1]), int(m[2]), m[3]
    h = h % 12 + (12 if ap == 'P' else 0); return (h - 10) * 60 + mi - (1440 if prev else 0)
def fmt(t): t = round(t); h = 10 + t // 60; return f"{(h - 1) % 12 + 1}:{t % 60:02d} {'AM' if h < 12 else 'PM'}"
def cen(p): return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))
GATE = {k: cen(v) for k, v in S['layers']['gates'].items()}
MON = tuple(S['layers']['monitor'][0][:2])
CLS = {b['name']: b['cls'] for b in BANDS}
def kinds(trucks):
    n = {}
    for t in trucks: n[t['kind']] = n.get(t['kind'], 0) + 1
    nm = {'semi': ('semi', 'semis'), 'box': ('box truck', 'box trucks'), 'trailer': ('trailer', 'trailers'), 'cbus': ('converted bus', 'converted buses'), 'car': ('parent car', 'parent cars')}
    return ', '.join(f"{v} {nm[k][0] if v == 1 else nm[k][1]}" for k, v in n.items())
def lot(b): return re.sub(r' \(after [^)]*\)', '', b['lotLabel']) if b['name'] != 'Lakota West' else 'Band Alley, the lane behind the school'

INSIDE = lambda q: q[1] < 345 and -60 < q[0] < 1480   # on campus (off Belvo Rd and Gebhart Church Rd)
def passes(e, pt, r=45, inside=None):
    """[(time, leg index, inbound)] each time entity e's path comes within r ft of pt (closest approach per leg).
    inbound: True = coming onto campus there, False = leaving, None = passing within campus"""
    out = []
    for i, g in enumerate(e['legs']):
        p = g['pts']; segs = [math.dist(p[j], p[j + 1]) for j in range(len(p) - 1)]; tot = sum(segs) or 1e-9
        samp = []; acc = 0
        for j, sg in enumerate(segs):
            for k in range(21):
                f = k / 20; samp.append(((p[j][0] + (p[j + 1][0] - p[j][0]) * f, p[j][1] + (p[j + 1][1] - p[j][1]) * f), acc + sg * f))
            acc += sg
        if not samp: continue
        n = min(range(len(samp)), key=lambda k: math.dist(samp[k][0], pt))
        if math.dist(samp[n][0], pt) >= r: continue
        before = samp[max(0, n - 40)][0]; after = samp[min(len(samp) - 1, n + 40)][0]
        I = inside or INSIDE
        inbound = (not I(before) and I(after)) if I(before) != I(after) else None
        out.append((g['t0'] + (g['t1'] - g['t0']) * samp[n][1] / tot, i, inbound))
    return out

veh = {}
for e in ENTS:
    if e['kind'] in ('truck', 'bus') and e.get('band'): veh.setdefault(e['band'], []).append(e)
GATE_INSIDE = {'Gate E': lambda q: q[0] < 1395}   # the bus lot side of Gebhart Church Rd
def gate_events(gate, r=50):
    """per band and direction: the first vehicle through this gate (trucks and buses grouped)"""
    ev = []
    for nm, vs in veh.items():
        groups = {}
        for e in vs:
            for t, i, inbound in passes(e, GATE[gate], r, GATE_INSIDE.get(gate)):
                if inbound is None: continue   # driving past on the public road, or across campus: not through this gate
                groups.setdefault((inbound, e['kind']), []).append(t)
        for (inbound, kind), ts in groups.items():
            n = len({round(x) for x in ts}) if kind == 'truck' else len(ts)
            b = next(x for x in BANDS if x['name'] == nm)
            what = kinds(b['trucks']) if kind == 'truck' else f"{len(b['buses'])} bus{'es' if len(b['buses']) != 1 else ''}"
            ev.append((min(ts), f"{nm}: {what} {'in' if inbound else 'out'}" + (f" (to {lot(b)})" if inbound and kind == 'truck' else '')))
    return sorted(ev)

def band_legs(nm):
    be = next(e for e in ENTS if e['kind'] == 'band' and e['name'] == nm)
    tl = sorted(be['timeline'], key=lambda x: x['t']); out = []
    for g in be['legs']:
        key = None
        for x in tl:
            if x['t'] <= g['t0'] + 0.6: key = x['key']
        out.append((key, g))
    return be, out
WHY = {'trucks_arrive': 'from the bus drop to the trucks', 'buses_drop': 'from the bus drop to the trucks', 'checkin': 'from the bus drop to the trucks',
       'leave_for_wu': 'to warm-up', 'wu_start': 'to warm-up', 'leave_for_field': 'warm-up to the field', 'water': 'warm-up to the field', 'at_gate': 'warm-up to the field',
       'back_to_trucks': 'back to the trucks', 'to_stands': 'trucks to the stands', 'dm_report': 'trucks to the stands', 'awards': 'stands to the trucks', 'to_buses': 'to the buses'}

def crossing():
    ev = []
    for b in BANDS:
        be, legs = band_legs(b['name'])
        seen = set()
        for key, g in legs:
            for t, _, _ in passes({'legs': [g]}, MON, 40):
                k = round(t / 3)
                if k in seen: continue
                seen.add(k); ev.append((t, f"{b['name']} band crossing ({WHY.get(key, 'walking')})"))
    for e in ENTS:
        if e['kind'] == 'props' and e.get('band'):
            for t, i, _ in passes(e, MON, 40):
                ev.append((t, f"{e['band']} props crossing ({'to Prop Staging 1' if i == 0 else 'back to the trucks'})"))
    ev.sort(); out = []
    for t, s in ev:   # merge crossings within a minute of each other
        if out and t - out[-1][0] < 1.2 and s.split(' ')[0] == out[-1][1].split(' ')[0]: continue
        out.append((t, s))
    return out

def perf_list():
    ev = [(b['perform'], f"{b['name']}" + (' (Exhibition)' if b.get('host') else f" (Class {b['cls']})")) for b in BANDS]
    if not AA: ev += [(T('4:00 PM'), 'Miamisburg Elementary and Middle School Color Guards (Exhibition)'), (T('4:15 PM'), 'Lakota West Football Band (Exhibition)')]
    return sorted(ev)
# AA (Nov 3): the CompetitionSuite schedule, plus the full retreat after finals (Jarrett: every finalist reports to the main field
# entrance once the last finals band is done; more details from the band directors to come). No finalist names anywhere.
RETREAT = 'Full retreat: all ten finalists report to the main field entrance after the last finals band performs'
SHOW_AA = [(T('11:30 AM'), 'Lunch break'), (T('2:00 PM'), 'Break'), (T('4:15 PM'), 'Drum majors at the flag pole (by)'), (T('4:30 PM'), 'Prelims awards (the top ten are announced)'),
           (T('4:45 PM'), 'Finals directors meetings'), (T('7:00 PM'), 'Finals: first performance (top ten)'), (T('9:30 PM'), RETREAT), (T('9:45 PM'), 'Finals awards')]
SHOW = [(T('2:00 PM'), 'Break'), (T('4:15 PM'), 'A/AA drum majors at the flag pole (by)'), (T('4:30 PM'), 'A/AA awards, then critiques'),
        (T('6:45 PM'), 'Break'), (T('8:45 PM'), 'Tabulation break; AAA-AAAAA drum majors at the flag pole (by)'), (T('9:00 PM'), 'AAA-AAAAA awards, then critiques')]
if AA: SHOW = SHOW_AA
LATE = S['spectators'].get('lateOpens')   # the Invitational's evening lanes; AA has none
late = lambda txt: [(LATE, txt)] if LATE is not None else []

# Nov 5 (Jarrett): our own band leaves for its show in Mason. 4 MHS buses come in Gate D about 4:30 to the band room and leave at 5:00,
# carrying on around the school; band parents drop students off at the front of the school (about 100 cars). For the parking gate
# crews only (not the public site, packets or the simulation).
MHS = {
    'gate_b': [(T('3:00 PM'), 'Move the DO NOT ENTER sign out of the front drop-off lane’s exit (the Belvo exit between Gates B and C). From now, basketball drop-offs come in Gate B and go through the front drop-off lane'),
               (T('4:30 PM'), 'Miamisburg band parents start dropping off students for our buses to Mason (about 100 cars): in at Gate B, along the front drop-off lane, out the exit between Gates B and C (not back out Gate B)'),
               (T('5:00 PM'), "Miamisburg's 4 buses (to Mason) come up the west side from the band room: hold traffic and let them onto the front drive and out the right-turn exit")],
    'spectators': [(T('3:00 PM'), 'Basketball drop-offs now go through the front drop-off lane, not the main lot'),
                   (T('4:30 PM'), 'Miamisburg band parents dropping off students (from about 4:30) stay in the front drop-off lane: they don’t park')],
    'crossing': [(T('3:00 PM'), 'Basketball drop-offs now come in Gate B and turn onto the front drop-off lane: slow them down for band students'),
                 (T('4:30 PM'), 'Miamisburg band parents (about 100 cars, from about 4:30) come in Gate B and turn onto the front drop-off lane: hold them for anyone crossing'),
                 (T('5:00 PM'), "Miamisburg's 4 buses (to Mason) come up the west side from the band room to the front drive: stop traffic and let them through")],
    'gate_d': [(T('3:00 PM'), 'Basketball drop-offs now go in at Gate B, through the front drop-off lane (before 3:00 they parked in the main lot)'),
               (T('4:30 PM'), "Miamisburg's 4 buses (our band, to Mason) in at Gate D: send them along the lane behind the school to the band room. They load there and leave at 5:00 by carrying on around the school"),
               (T('4:40 PM'), "If Hart County is heading home now, they go around the school past the band room: if our buses are still loading, make sure Hart County can get by, or have them wait until 5:00")],
} if AA else {}
if MHS:
    BB = (T('3:00 PM'), 'Basketball drop-offs now go in at Gate B, through the front drop-off lane (before 3:00 they parked in the main lot)')   # Nov 6
    for k in ('gate_a', 'gate_c', 'gate_e'): MHS[k] = [BB]
    MHS['gate_b_all'] = MHS['gate_b']   # gate-b1's timeline is gate_b + spectators

def timeline(kind):
    ev = timeline_(kind)
    return sorted(ev + MHS.get(kind, [])) if ev is not None else ev
def timeline_(kind):
    if kind is None: return []
    if kind == 'trucks':
        ev = []
        for b in BANDS:
            if not b['trucks']: continue
            ev.append((min(t['tIn'] for t in b['trucks']), f"{b['name']}: {kinds(b['trucks'])} arriving, to {lot(b)}"))
            ev.append((min(t['tOut'] for t in b['trucks']), f"{b['name']}: trucks leave by {b['gateOut']}"))
        return sorted(ev)
    if kind == 'parking_all':
        ev = [x for x in timeline_('trucks')]
        ev += late('Spectator lot evening lanes and the evening entrance open') + ([(T('6:30 PM'), 'Finals spectators arriving for the 7:00 PM finals')] if AA else [(T('7:00 PM'), 'Evening spectators: most arrive 6:30 to 7:30; the lot is fullest about 8:00')])
        return sorted(ev)
    if kind == 'crossing':   # bands and props crossing, plus trucks and buses leaving Lots A/B up the Gate B lane
        return sorted(crossing() + [(t - 1, txt.replace(' out', ' leaving: let them out to Gate B')) for t, txt in gate_events('Gate B') if ' out' in txt])
    if kind == 'gate_a':
        ev = gate_events('Gate A')
        last = max(t for t, s in ev if ' in' in s)
        ev.append((last + 2, 'Last school in: Gate A closes to trucks and buses'))
        return sorted(ev)
    if kind == 'gate_b':
        ev = [x for x in gate_events('Gate B') if ' out' in x[1]]
        ev += late('Evening entrance and spectator lot evening lanes open (parking lead)') + ([(T('6:30 PM'), 'Finals spectators arriving for the 7:00 PM finals')] if AA else [(T('7:00 PM'), 'Evening spectators: most arrive 6:30 to 7:30; the lot is fullest about 8:00')])
        return sorted(ev)
    if kind == 'spectators':   # spectator cars arriving (model, expected crowd), per half hour
        import collections
        h = collections.Counter(int(e['legs'][0]['t0'] // 30) for e in ENTS if e['kind'] == 'car')
        ev = [(k * 30, f"About {n} spectator cars arriving by {fmt(k * 30 + 30)}" + (' (busiest stretch)' if n >= 90 else '')) for k, n in sorted(h.items()) if n >= 5]
        return sorted(ev + late('Spectator lot evening lanes and the evening entrance open (parking lead)'))
    if kind == 'shuttle':   # bus drivers: bus lot -> Hospitality after parking, back before their buses leave
        ev = []
        for t, txt in gate_events('Gate E', 70):
            nm = txt.split(':')[0]; b = next(x for x in BANDS if x['name'] == nm); n = len(b['buses']); d = f"{n} driver{'s' if n != 1 else ''}"
            ev.append((t + 3, f"{nm}: buses parked; ride for up to {d} to Hospitality") if ' in' in txt else (t - 15, f"{nm}: take up to {d} back to the bus lot (buses leave {fmt(t)})"))
        return sorted(ev)
    if kind == 'gate_b_all': return sorted(timeline_('gate_b') + [x for x in timeline_('spectators') if 'evening lanes' not in x[1]])
    if kind == 'gate_c': return gate_events('Gate C')
    if kind == 'gate_d': return gate_events('Gate D')
    if kind == 'gate_e': return gate_events('Gate E', 70)
    if kind in ('checkin_ab', 'checkin_c'):
        want = 'AB' if kind == 'checkin_ab' else 'C'; ev = []
        for b in BANDS:
            if b.get('directorCheckin') != want: continue
            tl = {x['key']: x['t'] for x in b['timeline']}
            ev.append((tl.get('trucks_arrive', tl['checkin'] - 30), f"{b['name']} (Class {b['cls']}): arriving; check in by {fmt(tl['checkin'])}. Warm-up {b['wu']} at {fmt(b['wustart'])}; guide meets them at {fmt(b['wustart'] - 20)}"))
        return sorted(ev)
    if kind == 'volunteers':
        starts = {}
        for r in V.ROLES:
            if r.get('recruit_only') and not (AA and r['id'] in SUG_SHIFTS): continue
            for s, e, note in shifts_of(r): starts.setdefault(s, []).append('Parking crew' if r['group'] == 'parking' and r['id'] != 'parking-manager' else r['title'])
        if not AA:
            for s, e, note in V.PARK_SHIFTS: starts.setdefault(T(s), []).append('Parking crew')
        return sorted((t, 'Arriving: ' + ', '.join(sorted(set(v)))) for t, v in starts.items())
    if kind == 'hospitality':
        ev = []
        for b in BANDS:
            if b['buses']:
                ev.append((min(x['tLot'] or x['tDrop'] for x in b['buses']) + 5, f"{b['name']}: buses parked; drivers may come up"))
        if AA: return sorted(ev + [(T('4:30 PM'), 'Prelims awards: bands not in finals start leaving'), (T('9:45 PM'), 'Finals awards: the last bus drivers leave after')])
        return sorted(ev + [(T('4:30 PM'), 'A/AA awards: early bands start leaving'), (T('9:00 PM'), 'Last awards: the last bus drivers leave about 10 PM')])
    if kind in ('show', 'press', 'food'):
        ev = [(t, f"Performs: {s}") for t, s in perf_list()] + SHOW
        if kind == 'food': ev = [(t, s) for t, s in SHOW] + ([(T('9:15 AM'), 'First band performs'), (T('6:30 PM'), 'Finals crowd arriving')] if AA else [(T('11:00 AM'), 'Gates open for spectators; first band performs at 1:00 PM'), (T('7:00 PM'), 'Evening crowd arriving')])
        return sorted(ev)
    if kind == 'field':
        ev = []
        for t, s in perf_list(): ev += [(t - 10, f"At the gate: {s}"), (t, f"On: {s}")]
        if AA: return sorted(ev + [(T('4:15 PM'), 'Drum majors at the flag pole'), (T('4:30 PM'), 'Prelims awards'), (T('7:00 PM'), 'Finals: first band (finals order is given out at prelims awards)'),
                                   (T('9:30 PM'), RETREAT), (T('9:45 PM'), 'Finals awards')])
        return sorted(ev + [(T('4:15 PM'), 'A/AA drum majors at the flag pole'), (T('8:45 PM'), 'AAA-AAAAA drum majors at the flag pole')])
    if kind == 'water':
        return sorted([(t - 15, f"Water: {s}") for t, s in perf_list() if 'Color Guards' not in s and 'Football Band' not in s])
    if kind == 'performances':
        if AA: return sorted([(t, f"Chains up: {s}") for t, s in perf_list()] + [(T('4:30 PM'), 'Prelims awards'), (T('7:00 PM'), 'Finals: first band'), (T('9:30 PM'), RETREAT), (T('9:45 PM'), 'Finals awards')])
        return sorted([(t, f"Chains up: {s}") for t, s in perf_list()] + [(T('4:30 PM'), 'Awards'), (T('9:00 PM'), 'Awards')])
    if kind == 'guides':
        ev = [(b['wustart'] - 20, f"{b['name']}: guides meet the band at its trucks" if not b.get('host') else f"{b['name']}: guides meet the band at the band room") for b in BANDS]
        if AA: ev += [(T('4:30 PM'), 'Prelims awards: finals order and warm-up times go to the ten finalists'), (T('5:15 PM'), 'Finals guides: first finals band (order from prelims awards)'), (T('9:30 PM'), RETREAT)]
        return sorted(ev)
    raise ValueError(kind)

LABEL = {'Main Lot ( Truck B and Spectator': 'Spectator lot', 'Truck Lot B': 'Lot B (trucks)', 'Gate A truck post': 'Gate A truck attendant', 'Gate C truck post': 'Gate C truck attendant', 'Truck Egress for Semi - North Lot Plan': 'Truck exit from Lot B',
         'Path From Bus Lot ( shuttle available )': 'Shuttle path from the bus lot', 'Hospitality Entrance': 'Hospitality entrance (bus drivers)', 'Truck Lot A': 'Lot A', 'Lot C': 'Lot C', 'No Traffic Lane': 'Band Alley',
         'Gate B - Student Traffic Monitor Position with Golf Cart': 'Student crossing (golf cart)', 'Path to Hosptality/Restrooms (Commons)': 'To Hospitality (Commons)',
         'Band Enters To Peform': 'Field entrance', 'Popcorn Helpers': 'Popcorn (50/50 table beside it, field side)', 'Lot A/B Director Check In': 'Director check-in (Lots A/B)',
         'Lot C Director Check In': 'Director check-in (Lot C)', 'Water Station': 'Water table', 'Concession Stand': 'Concession stand (bake sale at the side window)',
         'Path to Press Box Entrance': 'To the press box', 'Bus Lot': 'Bus lot', 'Rental Light Bus Lot': 'Rental light', 'Warm Up A': 'Warm-up A', 'Warm Up B': 'Warm-up B', 'Warm Up C': 'Warm-up C'}
def where(names):
    out = []
    for n in names:
        p = K.get(n)
        if p: out.append({'name': LABEL.get(n, n.strip()), 'pts': [[round(x, 1), round(y, 1)] for x, y in p]})
    return out

code_f = f'{SITE}/tokens/crew-code.txt'
if not os.path.exists(code_f):
    os.makedirs(os.path.dirname(code_f), exist_ok=True)
    open(code_f, 'w').write(''.join(secrets.choice('ABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(10)) + '\n')
CODE = open(code_f).read().strip()

def shifts_of(r):
    """a job's shifts: AA from the SignUpGenius export (when the job is on it), else volunteer_roles.py"""
    if AA and r['id'] in SUG_SHIFTS: return [list(x) for x in SUG_SHIFTS[r['id']]]
    if AA and r['id'] in SUG_ALLDAY: return []   # all day on the SUG (no shift times)
    if AA and r['group'] == 'parking' and r['id'] not in ('parking-manager',) and SUG_SHIFTS.get('parking'):   # gates, crossing, shuttle: the SUG's parking shifts
        return [list(x) for x in SUG_SHIFTS['parking']]
    return [[T(s), T(e), note] for s, e, note in r['shifts']]
roles = []
for r in V.ROLES:
    shifts = shifts_of(r)
    if r['id'] == 'band-guide' and AA and SUG_SHIFTS.get('band-guide'): pass
    elif r['id'] == 'band-guide':
        shifts = [[b['wustart'] - 20, b['perform'] + 15, b['name']] for b in sorted(BANDS, key=lambda x: x['wustart'])]
        shifts.insert(next(i for i, s in enumerate(shifts) if s[0] > T('3:00 PM')), [T('3:00 PM'), T('4:30 PM'), 'Lakota West Football Band (exhibition)'])
    roles.append({'id': r['id'], 'group': r['group'], 'title': r['title'], 'count': r['count'], 'recruit': r.get('recruit', False), 'dayof': not r.get('recruit_only', False),
                  'pitch': r['pitch'], 'duties': r['duties'], 'gear': r['gear'], 'app': r.get('app'), 'full': r.get('full', False), 'watch': r.get('watch', False), 'shifts': shifts, 'where': where(r['where']),
                  'events': [[round(t, 1), s] for t, s in timeline(r.get('timeline'))]})
OUT = {'sug': V.SUG, 'contacts': V.CONTACTS, 'mostNeeded': V.MOST_NEEDED, 'groups': [{'id': g, 'title': t, 'blurb': d} for g, t, d in V.GROUPS],
       'roles': roles}
json.dump(OUT, open(f'{SITE}/src/data/volunteers.json', 'w'), separators=(',', ':'))
# The crew code's hash only goes to the internal site, never into the public bundle.
json.dump({'crewHash': hashlib.sha256(CODE.upper().encode()).hexdigest()}, open(f'{SITE}/../internal/src/data/crew.json', 'w'))
print('volunteers.json', len(roles), 'roles,', sum(len(r['events']) for r in roles), 'timeline events; crew code in', code_f)
