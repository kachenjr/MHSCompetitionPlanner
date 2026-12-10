"""Director packets (one per school) from the V1.x plan + out/school_maps/index.json.
usage: python school_packets.py --site ../site                       -> site/src/data/packets.json, site/public/packets/<slug>.pdf + map images
       python school_packets.py <docids.json> <blobs.json> <outdir>  -> update calls for the School Packets Claude doc (one tab per school)"""
import json, sys, os, re, shutil
D = json.load(open(f"out/plan_{os.environ.get('PLAN', 'north_flip_b')}_expected.json"));   # PLAN=aa: AA
SITE = json.load(open('../site/src/data/site.json'))
AA = os.environ.get('PLAN') == 'aa'   # the AA Championships (Nov 2): prelims + finals, no critique room, no finalist guesses anywhere
EV_NAME, EV_DATE = (SITE['title'], 'Saturday, November 7, 2026') if AA else ('Miamisburg Invitational', 'Saturday, October 24, 2026')
FINALS_TXT = ('**Prelims awards at 4:30 PM.** The top 10 are announced there. **Be sure to draw your finals number at director check-in:** '
              'if you make finals, it sets your order, and the **higher your number, the later you perform** (number 1 performs first). Finals start **7:00 PM**. **Full retreat:** after the last finals band performs, all ten finalists report to the **main field entrance** for the '
              'retreat before finals awards at **9:45 PM** (more details from the band directors to come).')
IDX = json.load(open('out/school_maps/index.json'))
SITE_MODE = sys.argv[1:2] == ['--site']
if SITE_MODE: site_dir = sys.argv[2]; ids = {'tabs': {}}; blobs = {}; out = None
else: ids = json.load(open(sys.argv[1])); blobs = json.load(open(sys.argv[2])); out = sys.argv[3]; os.makedirs(out, exist_ok=True)
PACKETS = {}

def fmt(t):
    t = round(t); h = 10 + t // 60; m = t % 60
    return f"{(h - 1) % 12 + 1}:{m:02d} {'AM' if h < 12 else 'PM'}"
def kinds(trucks):
    n = {}
    for t in trucks: n[t['kind']] = n.get(t['kind'], 0) + 1
    name = {'semi': ('semi', 'semis'), 'box': ('box truck', 'box trucks'), 'trailer': ('trailer', 'trailers'), 'cbus': ('converted bus', 'converted buses'), 'car': ('parent vehicle', 'parent vehicles')}
    return ', '.join(f"{v} {name[k][0] if v == 1 else name[k][1]}" for k, v in n.items())

def stepkeys(veh, steps):
    """key -> text, so the website can put each step next to its own map"""
    K = {}
    for v in veh + steps:
        t = re.sub(r'^\d+\. ', '', v)
        for key, pat in (('trucks', '**Trucks ('), ('director', '**Director check-in**'), ('checkin', 'at the volunteer check-in'), ('buses', '**Buses ('), ('buslot', 'After the drop'), ('trucksLeave', 'Trucks leave by'),
                         ('drop', 'Students walk from the bus'), ('exhibition', '**Exhibition'), ('wu', 'walk to **Warm-up'),
                         ('field', 'to the north end of the field (3)'), ('leave', '**Leaving the field**'), ('stands', 'Until awards, students'),
                         ('dmReport', '**Drum majors**'), ('awards', '**Awards at')):
            if pat in t and key not in K: K[key] = t; break
    return K
rows_over = []
ONLY = os.environ.get('ONLY')
CRITIQUE_FORM = 'https://forms.gle/tzfYv9WiFQsuo8n99'
GATE_DIR = {   # how to find each gate coming from I-75 / SR 725 -> S Gebhart Church Rd -> right on Belvo Rd (the route in the host's letter)
    'Gate A': 'On Belvo Rd, **Gate A** is the west-most entrance (trucks and buses only): coming from Gebhart Church Rd it is the **third left**, past Gate C and the main entrance (Gate B).',
    'Gate C': 'On Belvo Rd, **Gate C** is the **first left** after you turn onto Belvo from Gebhart Church Rd.',
    'Gate D': '**Gate D** is on Gebhart Church Rd, south of Belvo Rd: do not turn onto Belvo; stay on Gebhart and turn **right** into Gate D.'}
def dm_time(cls):   # drum majors report to the flag pole BY 15 min before awards: A/AA 4:15, AAA+ 8:45 (Jarrett: by 8:45; how they get there is up to them)
    return 375 if cls in ('A', 'AA') else 645   # = the 'dm_report' timeline step in gen_plans.py
def dm_step(n, cls):
    return (f"{n}. **Drum majors**: report to the **flag pole area** at the north end of the stadium **by {fmt(dm_time(cls))}**, so awards can start on time (it is also announced over the PA). "
            "A booster usher leads you onto the field in show order; line up on the **east sideline, centered on the 50**, and awards are called.")
def good_to_know(host=False):
    g = []
    if not host:
        g.append('**Admission**: greeters meet your buses with complimentary admission for students, chaperones and bus drivers. '
                 + ('Wristbands for your **directors and band staff** are handed out at director check-in; **bus drivers** get theirs from the shuttle driver in the bus lot. ' if AA else 'Wristbands for your **directors, band staff and bus drivers** are handed out at director check-in; ')
                 + 'The wristband is what gets you into Hospitality.')
        g.append('**Hospitality**: directors, band staff and **bus drivers** are welcome in Hospitality in the school Commons for a break, food and drinks (wear your wristband). Use the **Hospitality entrance on the south side of the school** (H on the band map); from Lots A/B the west door (restrooms and hospitality) is closer.')
        if not AA: g.append(f'**Judges’ critiques** follow each awards ceremony in the **Viking Conference Room**: go in at the Hospitality entrance and turn left. Sign up: {CRITIQUE_FORM}')
    if not host:
        g.append('**Food**: concessions are on the home side. Bringing your own? Eat in the **picnic area by Lot C and Warm-up C** and use the **dumpsters south of the lane behind the school**. No grills or charcoal.')
        g.append('**Seating**: after you perform, students sit on the **visitor side**.')
    g.append('**Instrument repair**: Hauer Music (Colton) at the away ticket booth. **Medical**: an athletic trainer is on site; Sycamore Hospital is minutes away.')
    g.append('**Power**: electricity is available on the field; on-field control will show you where.')
    return g
for b in SITE['bands']:
    nm = b['name']; I = IDX[nm]
    if ONLY and nm not in ONLY.split(','): continue
    sl = I['slug']
    be = next(e for e in D['entities'] if e['kind'] == 'band' and e['name'] == nm)
    T = {x['key']: x['t'] for x in be['timeline']}
    host = bool(b.get('host')); wu = b['wu']
    # ---------------------------------------------------------------- host band (Miamisburg): no trucks or buses, starts at the band room
    if host:
        where = {'checkin': 'Volunteer check-in, just outside the band room', 'leave_for_wu': 'West around the school to Warm-up A', 'wu_start': 'Warm-up A',
                 'leave_for_field': 'West side of the school, down the band entrance ramp', 'water': 'Water station, top of the band entrance ramp', 'at_gate': 'Band entrance gate',
                 'perform': 'Performance field', 'back_to_trucks': 'Band entrance, back to the band room', 'to_stands': 'Re-enter at the spectator gate to watch or eat', 'awards': 'Then judges’ critique: Viking Conference Room (Hospitality entrance, turn left)'}
        label = {'checkin': 'Check in by', 'leave_for_wu': 'Leave for warm-up', 'wu_start': 'Warm-up starts', 'leave_for_field': 'Warm-up ends, leave for the field',
                 'water': 'Water', 'at_gate': 'At the gate', 'perform': '**Exhibition performance**', 'back_to_trucks': 'Off the field, back to the band room', 'to_stands': 'Free time until awards', 'awards': 'Awards (3A–5A), then your critique'}
        veh = []
        steps = [f"1. **Check in by {fmt(T['checkin'])}** at the volunteer check-in just outside the **band room** (1). Get dressed and get instruments out of the band room.",
                 f"2. At **{fmt(T['leave_for_wu'])}**, walk to **Warm-up A** (2), going **west around the school**. Warm-up runs {fmt(T['wu_start'])} to {fmt(T['leave_for_field'])}.",
                 f"3. At **{fmt(T['leave_for_field'])}**, walk from Warm-up A down the sidewalk on the west side of the school to the stadium, east along the stadium sidewalk and down the band entrance ramp to the north end of the field (3). Water at **{fmt(T['water'])}**; be **at the gate by {fmt(T['at_gate'])}**. Props come straight out of the barn at the south-west corner of the field. Your exhibition show is at **{fmt(T['perform'])}** (4).",
                 f"4. **Leaving the field**: out the way you came in (east side) and back up to the band room (red route).",
                 f"5. Until awards, students are on their own time after your show. Miamisburg is the **evening exhibition** (not competing): after the {fmt(T['awards'])} awards, directors go to the **judges’ critique** in the **Viking Conference Room** (Hospitality entrance, turn left)."]
        lead_site = (f"**Class {b['cls']} (Exhibition) · host band**: not competing for awards or placement; judges’ critique only. Check in by **{fmt(T['checkin'])}** at the band room. Warm-up A at {fmt(T['wu_start'])}. "
                     f"**Your exhibition show is at {fmt(T['perform'])}.** Critique after the {fmt(T['awards'])} awards.")
        rows_over.append((T['checkin'], nm, b['cls'], 'band room', wu, b['perform']))
    else:
        lot = re.sub(r' \(after [^)]*\)', '', b['lotLabel'])
        lot_txt = 'the lane inside Gate D, behind your buses' if nm == 'Lakota West' else 'the lane behind the school' if lot.startswith('Lane behind') else lot
        area = 'C' if lot.startswith('Lot C') else ('L' if nm == 'Lakota West' or lot.startswith('Lane behind') else 'AB')
        gi, go = I['gate_in'], I['gate_out']; nb = len(b['buses']); in_lot = I['in_lot']
        drop_where = {'AB': 'the Lot B pull-through lane', 'C': 'the Lot C drop-off lane', 'L': 'the Lot C drop-off lane' if AA else 'the lane, just west of your trucks'}[area]
        dci = 'Lot A/B director check-in' if b.get('directorCheckin') == 'AB' else 'Lot C director check-in'
        last3 = nm in ('Lebanon', 'Olentangy', 'Lakota West')
        rows_over.append((T['trucks_arrive'], nm, b['cls'], lot, wu, b['perform']))
        early = nm == 'Olentangy'
        where = {'trucks_arrive': f"Enter {gi}, park in {lot_txt}" + (' (not before 5:25)' if early else ''), 'checkin': f"{dci} (D on map 1)",
                 'buses_drop': f"Drop-off at {drop_where} (map 1, stop 3)",
                 'exhibition': 'Performance field', 'leave_for_wu': f"Band to Warm-up {wu}", 'wu_start': f"Warm-up {wu}",
                 'leave_for_field': ('West along the front of the school, down the band entrance ramp' if wu == 'C' else 'West side of the school, down the band entrance ramp'), 'perform': 'Performance field',
                 'water': 'Water station, top of the band entrance ramp', 'at_gate': 'Band entrance gate', 'back_to_trucks': 'Field back to your trucks', 'to_stands': 'Re-enter at the spectator gate (main entrance) to watch or eat', 'awards': 'Visitor stands; drum majors on the field', 'dm_report': 'Flag pole area, north end of the stadium',
                 'to_buses': ('Trucks to load, then the buses' if last3 else 'Band entrance gate, then the path to the bus lot') if in_lot else 'Back to trucks, board buses in the lane',
                 'trucks_leave': f"Trucks leave by {go}"}
        label = {'trucks_arrive': 'Trucks and band arrive (suggested)' if nm != 'Lakota West' else 'Both bands arrive (trucks and buses)', 'checkin': 'Check in by' if nm != 'Lakota West' else 'Competition band: check in by',
                 'buses_drop': 'Buses drop off students', 'exhibition': 'Exhibition: Lakota West Football Band',
                 'leave_for_wu': 'Leave for warm-up', 'wu_start': 'Warm-up starts', 'leave_for_field': 'Warm-up ends, leave for the field',
                 'water': 'Water', 'at_gate': 'At the gate', 'perform': '**Perform**', 'back_to_trucks': 'Off the field, back to trucks', 'to_stands': 'Unloaded: free time until awards',
                 'dm_report': 'Drum majors at the flag pole (by)', 'awards': 'Awards', 'to_buses': 'Leave for the buses', 'trucks_leave': 'Trucks leave (about)'}
        # ---- vehicles text
        est = next((x.get('estimated') for x in D['bands'] if x['name'] == nm), False)
        veh = [f"1. **Trucks ({'not reported yet: please send us your vehicle list' if est else kinds(b['trucks'])})**: {GATE_DIR.get(gi, f'enter at **{gi}**').rstrip('.')} (stop 1). Staff will walk you into **{lot_txt}** (stop 2)."
               + ((" Come down the **right (east) side** of Lot C to your bay (bays C1–C12 are the painted stalls, C1 at the north end), turn in and **pull forward up to the dashed bus line** (no backing up); your crew works out the back. To leave, pull forward into the bus lane and follow it toward Gate D." if AA else
                   " Come down the east side of Lot C and pull into your bay in one curve, so the cab ends up facing the bus lane; your crew works out the back, toward the grass. To leave, pull straight out into the bus lane and follow it to the Lot C exit.") if area == 'C' else '')
               + ((" Your bay is the **back (west) half** of the lane: pull forward to the **middle of the lane** (the front half is another school's)."
                   if len(b.get('bays') or []) == 1 and int(b['bays'][0][1:]) % 2 == 0 else " Pull all the way to the **east (front) end** of the lane.") if AA and area == 'AB' else '')
               + (" Enter at Gate D and pull along the lane behind the school; parking staff will show you where. To leave, keep going around the school (the lane is one-way): past the band room, up the west side and out Gate B." if AA and area == 'L' else '')
               + (" **Please don’t arrive before 5:25 PM**: your spot in Lot B lane 1 is in use until the two Class A bands there (National Trail and Alter) have left, about 5:20." if early else '')
               + (" Pull all the way to the **east (front) end** of lane 4. **Lebanon's semi parks right behind yours at about 5:10 PM**, so keep the lane straight behind your truck clear until then; your space is extra wide and runs north from your truck, so set up on that side (mind the two light poles there). After awards you leave first." if nm == 'Fairborn' else '')
               + (" **Fairborn's semi is already at the east end of lane 4: pull in right behind it.** Your space is extra wide and runs north from your truck (mind the two light poles there). After awards, Fairborn pulls out first, then you." if nm == 'Lebanon' else '')]
        veh.append(f"2. **Director check-in**: on arrival, the director (or a designee) checks in at the **{dci}** (D on map 1)" + (f"; the competition band's check-in deadline is **{fmt(T['checkin'])}**" if nm == 'Lakota West' else f" by **{fmt(T['checkin'])}**")
                   + (". Pick up wristbands there for your directors and staff, one each (they get you into Hospitality); bus drivers get theirs from the shuttle driver." if AA else ". Pick up wristbands there for your directors, staff and bus drivers (they get you into Hospitality)."))
        if area == 'L' and not AA:
            veh.append(f"{len(veh) + 1}. **Buses ({nb})**: follow the trucks in at {I['bus_gate']} and drop students in the lane just west of your trucks (stop 3). Buses then park in that same lane, in front of the trucks (stop 4), and stay there until after awards. Drivers are welcome in Hospitality with the wristband from your director (see Good to know).")
        else:
            veh.append(f"{len(veh) + 1}. **Buses ({nb})**: {'go in at ' + str(I['bus_gate']) if AA and area == 'L' else 'follow the trucks in at ' + str(I['bus_gate'])} and drop students at {'the Lot C drop-off lane (they walk to your trucks in the lane behind the school)' if AA and area == 'L' else drop_where} (stop 3). Keep moving; the next band's buses are right behind you.")
            via = 'east on Belvo Rd, then south on Gebhart Church Rd' if I['bus_leave_after_drop'] == 'Gate B' else 'south on Gebhart Church Rd'
            veh.append(f"{len(veh) + 1}. After the drop, buses leave by **{I['bus_leave_after_drop']}**, go {via}, and enter the **bus lot at Gate E** (stop 4). The spot on the map is approximate; bus lot staff will direct drivers. **Drivers** (wristband {'from the shuttle driver' if AA else 'from your director'}) are welcome in **Hospitality** in the school Commons for a break and something to eat or drink: walk up the path from the bus lot to the Hospitality entrance on the south side of the school.")
        veh.append(f"{len(veh) + 1}. Trucks leave by **{go}** when parking staff release you: " + ("after prelims awards if you are not in finals, after finals awards if you are." if AA else f"at about {fmt(T['trucks_leave'])}."))
        # ---- band text
        steps = [f"1. Students walk from the bus drop-off to the trucks (1) to unload."]
        if 'exhibition' in T:
            steps.append(f"2. **Exhibition: Lakota West Football Band** at {fmt(T['exhibition'])}, using the same field entrance and exit as below; then back to the trucks. Both bands are on free time until the competition band's cycle below.")
        cross = ' Cross the main drive at the student crossing; a traffic monitor stops cars for you.' if area == 'AB' else ''
        steps.append(f"{len(steps) + 1}. At **{fmt(T['leave_for_wu'])}**, {'the competition band ' if nm == 'Lakota West' else ''}walk to **Warm-up {wu}** (2). Warm-up runs {fmt(T['wu_start'])} to {fmt(T['leave_for_field'])}.{cross}")
        route = ("leave Warm-up C heading **west along the front of the school**, past Warm-ups A and B, then down the sidewalk on the west side of the school to the stadium. "
                 "This is the normal competition route; do not cut back through Lot C, where the next band is coming up to Warm-up C. At the stadium, go east along the sidewalk and down the band entrance ramp"
                 if wu == 'C' else f"walk from Warm-up {wu} down the sidewalk on the west side of the school to the stadium, east along the stadium sidewalk and down the band entrance ramp")
        steps.append(f"{len(steps) + 1}. At **{fmt(T['leave_for_field'])}**, {route} to the north end of the field (3). Water at **{fmt(T['water'])}** at the water station by the band entrance; be **at the gate by {fmt(T['at_gate'])}**. While you warm up, props go from the trucks to **Prop Staging 1**, just north of the field{'' if AA else ' (green dashed)'}. When the band arrives, band and props move into the north end zone together, which frees Staging 1 for the next band, and you go on together. **Perform at {fmt(T['perform'])}** (4). Front line and smaller props can use the less-steep path (gray dashed) instead of the ramp.")
        if area == 'AB':
            steps.append(f"{len(steps) + 1}. **Leaving the field**: the band exits through the south gate (narrow, about 65 in. wide) and walks around the west side of the stadium back to the trucks (red route), or leaves the way it came in. Props go to the east sideline and out the band entrance gate{'' if AA else ' (green dashed)'}, or out the less-steep path, then back to the trucks.")
        else:
            steps.append(f"{len(steps) + 1}. **Leaving the field**: the band leaves the way it came in (east side) and returns to the trucks (red route). Props go to the east sideline and out the band entrance gate{'' if AA else ' (green dashed)'}, or out the less-steep path, then back to the trucks.")
        steps.append(f"{len(steps) + 1}. Unload at the trucks. Until awards, students are on their own time: re-enter the stadium at the **spectator gate** (main entrance, north-west corner, where stamps are checked, next to concessions) whenever they want to come back and watch or get something to eat, and sit on the **visitor side**. Be in the **visitor stands** for awards at **{fmt(T['awards'])}** (5).")
        steps.append(dm_step(len(steps) + 1, b['cls'])); fc = ''
        if AA:
            steps.append(f"{len(steps) + 1}. {FINALS_TXT} After your last awards (prelims, or finals if you are in them), leave by the band entrance gate (or the main gate) and follow the path south to your buses in the bus lot (6).")
        elif in_lot and not last3:
            steps.append(f"{len(steps) + 1}. **Awards at {fmt(T['awards'])}.**{fc} After awards, leave by the band entrance gate (or the main gate) and follow the path south to your buses in the bus lot (6).")
        elif in_lot:
            steps.append(f"{len(steps) + 1}. **Awards at {fmt(T['awards'])}.**{fc} After awards, go out the main gate back to the trucks to load the last equipment, then walk to your buses in the bus lot (6) by the band entrance gate and the path south.")
        else:
            steps.append(f"{len(steps) + 1}. **Awards at {fmt(T['awards'])}.**{fc} After awards, leave by the band entrance gate, load at the trucks, then board your buses in the lane (6).")
        if nm == 'Lakota West':
            lead_site = (f"**Class {b['cls']}.** Both bands (football band and competition band) arrive about {fmt(T['trucks_arrive'])} at {gi} and park in {lot_txt}. "
                         f"Football band exhibition at {fmt(T['exhibition'])}. Competition band: check in by **{fmt(T['checkin'])}**, Warm-up {wu} at {fmt(T['wu_start'])}. **You perform at {fmt(T['perform'])}.** Awards at {fmt(T['awards'])}.")
        else:
            lead_site = (f"**Class {b['cls']}.** **Check in by {fmt(T['checkin'])}** at the {dci}; "
                         + (f"please arrive **no earlier than {fmt(T['trucks_arrive'])}**" if early else f"arriving about {fmt(T['trucks_arrive'])} works best") + f". Enter {gi} and park in {lot_txt}. "
                         f"Warm-up {wu} at {fmt(T['wu_start'])}. **You perform at {fmt(T['perform'])}.** Awards at {fmt(T['awards'])}.")
            if AA: lead_site = lead_site.replace(f"**You perform at {fmt(T['perform'])}.** Awards at {fmt(T['awards'])}.",
                                                 f"**You perform at {fmt(T['perform'])}** (prelims). Prelims awards at {fmt(T['awards'])}; finals (top 10) from 7:00 PM.")
        if AA:   # the schedule never guesses who stays for finals: no leave times; the finals rows are the same for everyone
            label.update({'perform': '**Perform** (prelims)', 'awards': 'Prelims awards (top 10 announced)', 'finals': 'Finals (top 10)', 'finals_awards': 'Finals awards'})
            where.update({'finals': 'Performance field; order from the finals number you drew at director check-in', 'finals_awards': 'Visitor stands; drum majors on the field'})
    TL = [x for x in be['timeline'] if not (AA and x['key'] in ('to_buses', 'trucks_leave'))]
    sched = '| Time | What | Where |\n| --- | --- | --- |\n' + '\n'.join(
        f"| {fmt(x['t'])} | {label.get(x['key'], x['label'])} | {where.get(x['key'], '')} |" for x in sorted(TL, key=lambda x: x['t']))
    strip = lambda x: re.sub(r'^\d+\. ', '', x)
    PACKETS[sl] = {'name': nm, 'host': host, 'lead': lead_site,
                   'schedule': [[fmt(x['t']), label.get(x['key'], x['label']).replace('**', ''), where.get(x['key'], '')] for x in sorted(TL, key=lambda x: x['t'])],
                   'vehicles': [strip(v) for v in veh], 'band': [strip(v) for v in steps], 'steps': stepkeys(veh, steps), 'info': good_to_know(host),
                   'pdf': f'packets/{sl}.pdf', 'mapVehicles': None if host else f'packets/{sl}_vehicles.jpg', 'mapBand': f'packets/{sl}_band.jpg'}
    if SITE_MODE: continue
    bv, bb = blobs[f'b_{sl}_vehicles'], blobs[f'b_{sl}_band']
    lead = (f"**Class {b['cls']}.** Trucks and band arrive about {fmt(T['trucks_arrive'])} at {gi} and park in {lot_txt}. "
            f"Warm-up {wu} at {fmt(T['wu_start'])}. **You perform at {fmt(T['perform'])}.** Awards at {fmt(T['awards'])}.")
    md = (f"{lead}\n\n## Schedule\n\n{sched}\n\nTimes are planned from the event schedule; follow parking staff and your band guide on the day.\n\n"
          f"## Trucks and buses\n\n![{nm}: truck and bus routes](blob/{bv})\n\n" + '\n'.join(veh) +
          f"\n\n## Band movement\n\n![{nm}: band movement](blob/{bb})\n\n" + '\n'.join(steps) + '\n')
    tab = ids['tabs'][nm]; blk = ids.get('blocks', {}).get(nm)
    op = ({'op': 'replace', 'target': {'kind': 'blocks', 'ids': blk['ids']}, 'ifRev': blk['rev'], 'with': {'from': {'kind': 'inline', 'content': md}, 'as': 'markdown'}} if blk
          else {'op': 'replace', 'target': {'kind': 'blocks', 'ids': [tab[2]]}, 'with': {'from': {'kind': 'inline', 'content': md}, 'as': 'markdown'}})
    call = {'ref': {'object': 'node', 'id': tab[1]}, 'engine': 'prose', 'container': {'kind': 'project', 'id': ids['doc']}, 'payload': {'ops': [op]}}
    json.dump(call, open(f'{out}/{sl}.json', 'w'), ensure_ascii=False)
if SITE_MODE:
    import html as H
    from PIL import Image
    pub = f'{site_dir}/public/packets'; os.makedirs(pub, exist_ok=True)
    for sl, p in PACKETS.items():   # web-size copies of the two maps
        for k in (('band',) if p.get('host') else ('vehicles', 'band')):
            im = Image.open(f'out/school_maps/{sl}_{k}.jpg'); im = im.resize((1300, round(im.height * 1300 / im.width)), Image.LANCZOS)
            im.save(f'{pub}/{sl}_{k}.jpg', 'JPEG', quality=80, optimize=True)
    json.dump(PACKETS, open(f'{site_dir}/src/data/packets.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('packets.json', len(PACKETS), 'schools')
    import base64
    uri = lambda f: 'data:image/jpeg;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
    md = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', H.escape(t))
    CSS = """@page{size:letter;margin:0.5in}body{font:11pt/1.4 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#14213d;margin:0}
h1{font-size:20pt;margin:0 0 4pt}h2{font-size:13pt;margin:14pt 0 6pt;border-bottom:2px solid #fca311;padding-bottom:2pt}.sub{color:#5c677d;font-size:9.5pt;margin:0 0 8pt}
table{border-collapse:collapse;width:100%;font-size:9.5pt}th,td{border-bottom:1px solid #dde3ec;padding:2pt 5pt;text-align:left;vertical-align:top}th{background:#f4f6fa}
td.t{white-space:nowrap;font-variant-numeric:tabular-nums}ol{margin:6pt 0 0 16pt;padding:0}li{margin:0 0 2pt;font-size:9.5pt}.map{display:block;max-width:100%;max-height:4.55in;margin:6pt auto 0}
.pb{break-before:page}ul.gtk{margin:4pt 0 0 14pt;padding:0}ul.gtk li{font-size:8.5pt;margin:0 0 1pt}.note{color:#5c677d;font-size:9pt}
.sponsor{float:right;margin:0 0 6pt 12pt;text-align:center;text-decoration:none;color:#4a4b4e;font-size:7.5pt;font-weight:600}.sponsor img{display:block;width:1.45in;height:auto;margin:0 auto 2pt}"""
    _kh = 'data:image/svg+xml;base64,' + base64.b64encode(open(f'{site_dir}/public/brand/kettering-health-logo.svg', 'rb').read()).decode()
    SPONSOR = f'<a class="sponsor" href="https://ketteringhealth.org/"><img src="{_kh}" alt="Kettering Health">Supported by Kettering Health Network</a>'   # sponsor, top right of page 1
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sync_playwright = None; print('playwright not installed: skipped PDFs (pip install playwright && playwright install chromium)')
    if sync_playwright:
        with sync_playwright() as pw:
            br = pw.chromium.launch(); pg = br.new_page()
            for sl, p in PACKETS.items():
                rows = ''.join(f'<tr><td class="t">{a}</td><td>{H.escape(b_)}</td><td>{H.escape(c)}</td></tr>' for a, b_, c in p['schedule'])
                if p.get('host'):   # Jarrett: the host band only needs the map
                    body = SPONSOR + (f'<h1>{H.escape(p["name"])} (Exhibition) \u2014 {EV_NAME}</h1><p class="sub">{EV_DATE} \u00b7 band movement map</p>'
                            f'<img class="map" style="max-height:9in" src="{uri(f"{pub}/{sl}_band.jpg")}">')
                else:
                  body = SPONSOR + (f'<h1>{H.escape(p["name"])} \u2014 {EV_NAME}</h1><p class="sub">{EV_DATE} \u00b7 Miamisburg High School \u00b7 director packet</p>'
                        f'<p>{md(p["lead"])}</p><h2>Schedule</h2><table><tr><th>Time</th><th>What</th><th>Where</th></tr>{rows}</table>'
                        f'<p class="note">Times are planned from the event schedule; follow {"your directors" if p.get("host") else "parking staff"} and your band guide on the day.</p>'
                        '<h2>Good to know</h2><ul class="gtk">' + ''.join(f'<li>{md(v)}</li>' for v in p['info']) + '</ul>'
                        + ('' if p.get('host') else f'<h2 class="pb">Trucks and buses</h2><img class="map" src="{uri(f"{pub}/{sl}_vehicles.jpg")}">'
                        '<ol>' + ''.join(f'<li>{md(v)}</li>' for v in p['vehicles']) + '</ol>') +
                        f'<h2 class="pb">Band movement</h2><img class="map" src="{uri(f"{pub}/{sl}_band.jpg")}">'
                        '<ol>' + ''.join(f'<li>{md(v)}</li>' for v in p['band']) + '</ol>')
                pg.set_content(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>', wait_until='load')
                pg.pdf(path=f'{pub}/{sl}.pdf', format='Letter', print_background=True, margin={'top': '0.5in', 'bottom': '0.5in', 'left': '0.5in', 'right': '0.5in'})
            br.close()
        print('PDFs written to', pub)
    sys.exit(0)
# ---- overview table
rows_over.sort()
blocks = {}; lines = ['| School | Class | Trucks arrive | Truck bay | Warm-up | Perform |', '| --- | --- | --- | --- | --- | --- |']
for i, (ta, nm, cls, lot, wu, perf) in enumerate(rows_over):
    k = f't{i}'; blocks[k] = {'type': 'mention', 'ref': f"file/{ids['tabs'][nm][0]}"}
    lines.append(f"| <?claude block {k}?> | {cls} | {fmt(ta)} | {lot} | {wu} | {fmt(perf)} |")
md = '## All schools\n\n' + '\n'.join(lines) + '\n\nSorted by arrival. Each name opens that school\'s tab.'
call = {'ref': {'object': 'node', 'id': ids['overview']['n']}, 'engine': 'prose', 'container': {'kind': 'project', 'id': ids['doc']},
        'payload': {'ops': [{'op': 'replace', 'target': {'kind': 'blocks', 'ids': [ids['overview']['s1']]}, 'with': {'from': {'kind': 'inline', 'content': md}, 'as': 'markdown', 'blocks': blocks}}]}}
json.dump(call, open(f'{out}/_overview.json', 'w'), ensure_ascii=False)
