"""Open SignUpGenius spots per job, from SUG's "Print SignUp View" PDF export, or (AA, Nov 3) its spreadsheet export.
   EVENT=<id> python3 sug_status.py <export.pdf | export.csv | export.numbers> ['Oct 20, 10:34 PM']      (paths: ev.py)
Writes <site>/src/data/sug_open.json: counts only (no names or emails), mapped onto our job ids. The volunteer pages show
"N spots open" and the open shifts from it. The PDF itself has volunteers' names and emails: keep it out of git (notes/)."""
import json, os, re, subprocess, sys
import ev
PDF = sys.argv[1]
if len(sys.argv) > 2 and sys.argv[2].startswith('../'): del sys.argv[2]   # the old [../site] argument
SHEET = PDF.lower().endswith(('.numbers', '.csv'))   # AA (Nov 3): the spreadsheet export instead of the PDF (sug_load.py)
if SHEET:
    import sug_load; asof = sys.argv[3] if len(sys.argv) > 3 else sug_load.asof_from(PDF); raw = []
else:
    txt = subprocess.run(['pdftotext', '-layout', PDF, '-'], capture_output=True, text=True, check=True).stdout
    asof = sys.argv[3] if len(sys.argv) > 3 else (re.search(r'^(\d+/\d+/\d+, [\d:]+ [AP]M)', txt, re.M) or [None, ''])[1]
    raw = [l for l in txt.split('\n') if l.strip() and not l.startswith('https://') and 'Print SignUp View' not in l and 'Dates are in' not in l]
SLOT = re.compile(r'^\s{2,6}((\d{1,2}:\d{2}[AP]M - \d{1,2}:\d{2}[AP]M)\s*)?\((\d+)\)\s+Name:\s*(.*?)\s+Email:')
NAME = re.compile(r'^\s{20,}Name:\s*(.*?)\s+Email:')
NOHYPHEN = ('Concessions Grill', 'Parking Leads', 'Judges Hospitality', 'Score Tabulator', 'Field Manager', 'Hall/Gym Monitor', 'Water Table',
            'Volunteer Check-In', 'Popcorn- Setup', 'Spectator Monitors', 'Popcorn Assistants', 'Split The Pot Raffle Ticket Salesperson')
items = []; cur = slot = None
for i, l in enumerate(raw):
    m = SLOT.match(l); n = NAME.match(l)
    if m: slot = {'time': m.group(2) or '', 'cap': int(m.group(3)), 'filled': 0, 'note': ''}; cur['slots'].append(slot); nm = m.group(4)
    elif n: nm = n.group(1)
    else:
        s = l.strip(); nxt = raw[i + 1] if i + 1 < len(raw) else ''
        if SLOT.match(nxt) and (' - ' in s or s in NOHYPHEN) and 'Created By' not in s:
            cur = {'title': s.split(' - ')[0].strip(), 'slots': []}; items.append(cur); slot = None
        elif slot is not None: slot['note'] = (slot['note'] + ' ' + s).strip()
        continue
    if nm: k = re.search(r'\((\d+)\)\s*$', nm); slot['filled'] += int(k.group(1)) if k else 1

MAP = {'Accountant 1': ['accountant-1'], 'Accountant 2': ['accountant-2'], 'Admissions Booth': ['admissions'], 'Admission Gate Attendant': ['admission-gate'],
       'Announcer': ['announcer'], 'Concessions Managers': ['concession-managers'], 'Concession Setup': ['concession-setup'], 'Concessions': ['concessions'],
       'Concessions (rush shift)': ['concessions-rush'], 'Concessions Grill': ['grill'], 'Bake Sale Workers': ['bake-sale'], 'Bake Sale Items': ['bakers'],
       'Hospitality Lead': ['hospitality-lead'], 'Hospitality Assistants': ['hospitality'], 'Field Manager': ['field-manager'], 'Field Monitors': ['field-monitor'],
       'Hall/Gym Monitor': ['hall-monitor'], 'Director Check-In Lead': ['director-checkin-ab', 'director-checkin-c'], 'Judges Hospitality': ['judges-hospitality'],
       'Parking Leads': ['parking-lead'], 'Parking': ['parking'], 'Popcorn- Setup': ['popcorn-setup'], 'Popcorn Assistants': ['popcorn'], 'Score Tabulator': ['score-tabulator'],
       'Spectator Monitors': ['spectator-monitor'], 'Split The Pot Raffle Ticket Salesperson': ['split-the-pot'], 'Volunteer Check-In': ['volunteer-checkin'],
       'Water Table': ['water-table'], 'Band Guides': ['band-guide'],
       # AA Championships SUG (Nov 3): the same jobs under their AA names
       'Parking: Prelims': ['parking'], 'Parking: Finals': ['parking'], 'Concessions Set up': ['concession-setup'], 'Concessions Rush': ['concessions-rush'],
       'Concessions Griller': ['grill'], 'Admissions Booth: Prelims': ['admissions'], 'Admissions Booth: Finals': ['admissions'], 'Admissions Gate Attendants': ['admission-gate'],
       'Split The Pot Raffle Ticket Seller': ['split-the-pot'], 'Popcorn Assistant': ['popcorn'], 'Accountants': ['accountant-1', 'accountant-2']}
if SHEET:
    items = []
    for it in sug_load.load(PDF, os.environ.get('BASE')):   # jobs split in two on the SUG (Parking: Prelims / Finals) become one item
        same = next((x for x in items if MAP.get(x['title']) == MAP.get(it['title']) and MAP.get(it['title'])), None)
        if same: same['slots'] += it['slots']; same.setdefault('titles', [same['title']]).append(it['title'])
        else: items.append(it)
    BANDS = [b['name'] for b in json.load(open(f'{ev.APP}/site.json'))['bands']]
def band(note):   # SUG slot note -> short band name ("Kings High School" -> "Kings"; AA: "Monrovia Bulldog Brigade" -> "Monrovia")
    if SHEET:
        hit = [b for b in BANDS if b.lower() in note.lower()]
        if hit: return max(hit, key=len)
        m = re.match(r'Finalist-?\s*(\d+)', note.strip(), re.I)
        if m: return f'Finals band {m[1]}'
        import difflib   # a typo on the SUG ("Frankin", Nov 7): the closest band name, if it's clearly that band
        w = [b for b in BANDS if difflib.SequenceMatcher(None, b.lower(), note.strip().lower()[:len(b)]).ratio() >= 0.85]
        if len(w) == 1: return w[0]
    n = re.sub(r'\s*(©|Inc\.|www\.|All Rights).*$', '', note).strip()
    n = re.sub(r'\b(High School|HS|Marching Band|Marching Royals|Marching|Band|School|Blazer|Traditional)\b', '', n)
    n = re.sub(r'\s+', ' ', n).replace('Exhibition: Lakota West Football', 'Lakota West Football Band (exhibition)').strip()
    return 'Miamisburg (our band)' if n == 'Miamisburg' else n
def tfmt(t): return re.sub(r'(\d)([AP]M)', r'\1 \2', t).replace(' - ', '–')
# Jarrett: hospitality is covered; band guides and split the pot need ONE per slot (the second spot is a bring-a-friend spot).
COVERED = set() if SHEET else {'hospitality', 'hospitality-lead', 'bakers'}   # Invitational: we have enough baked goods (Jarrett); AA: nothing said yet
ONE_PER_SLOT = {'band-guide', 'split-the-pot'}
out = {}; unmapped = []
for it in items:
    ids = MAP.get(it['title'])
    if not ids: unmapped.append(it['title']); continue
    slots = [[tfmt(s['time']) or 'All day', max(0, s['cap'] - s['filled']), s['cap'], band(s['note']) if it['title'] == 'Band Guides' else ''] for s in it['slots']]
    for i in ids:
        sl = [list(x) for x in slots]
        if i in COVERED: sl = [[t, 0, c, b] for t, o, c, b in sl]
        if i in ONE_PER_SLOT: sl = [[t, 1 if o >= c else 0, 1, b] for t, o, c, b in sl]   # nobody yet -> 1 needed
        out[i] = {'sug': it['title'], 'sugAll': it.get('titles', [it['title']]), 'open': sum(x[1] for x in sl), 'cap': sum(x[2] for x in sl), 'slots': sl, 'friend': i in ONE_PER_SLOT}
need = sorted((r for r in out.items() if r[1]['open'] > 0 and r[0] != 'director-checkin-c'), key=lambda r: -r[1]['open'])
most = [k for k, v in need if k != 'bakers'][:7]
json.dump({'asOf': asof, 'roles': out, 'mostNeeded': most}, open(f'{ev.APP}/sug_open.json', 'w'), indent=1)
if SHEET:   # shift times per job from the SUG (no names), for build_volunteers.py: the job pages show the SUG's own shifts
    sh = {}; allday = set()
    for it in items:
        for i in MAP.get(it['title'], []):
            for x in it['slots']:
                if x['start'] is None: allday.add(i); continue
                w = [x['start'], x['end'], band(x['note']) if it['title'] == 'Band Guides' else '']
                if w not in sh.setdefault(i, []): sh[i].append(w)
    for v in sh.values(): v.sort()
    json.dump({'asOf': asof, 'shifts': sh, 'allDay': sorted(allday - set(sh))}, open(f'{ev.PIPE}/sug_shifts.json', 'w'), indent=0); print('pipeline/sug_shifts.json', len(sh), 'jobs')
    # First names per shift for the crew app's job pages (Jarrett, Nov 4: "add first names as the shifts are listed"). FIRST NAMES
    # ONLY, in plain text: anyone with the link can read them (he chose that). Two different people with the same first name in one
    # shift get a last initial; someone who took 2 spots shows "Sue (2)". open = spots still open (band guides: 1 per band slot).
    def firsts(fs):   # [first, last, qty] from the SUG's own First/Last columns ("Leigh Anne"); the boosters' own account -> "Boosters"
        fl = [('Boosters', '', q) if 'booster' in (f + ' ' + l).lower() else (f or l, l[:1], q) for f, l, q in fs]
        clash = {f for f, _, _ in fl if len({(a, l) for a, l, _ in fl if a == f}) > 1}
        return [(f + (f' {l}.' if f in clash and l else '')) + (f' ({q})' if q > 1 else '') for f, l, q in fl]
    nm = {}
    for it in items:
        for i in MAP.get(it['title'], []):
            for x in it['slots']:
                op = (1 if not x['names'] else 0) if i in ONE_PER_SLOT else max(0, x['cap'] - x['filled'])
                nm.setdefault(i, []).append([x['start'], x['end'], band(x['note']) if it['title'] == 'Band Guides' else '', firsts(x['firsts']), op])
    p = f'{ev.APP}/shift_names.json'
    json.dump({'asOf': asof, 'roles': nm}, open(p, 'w'), indent=0); print(p, sum(len(s[3]) for v in nm.values() for s in v), 'names')
print('as of', asof, '|', len(items), 'SUG items |', sum(v['open'] for k, v in out.items() if k != 'director-checkin-c'), 'open spots | most needed', most)
if unmapped: print('NOT MAPPED:', unmapped)
for k, v in need: print(f"  {k:<20} {v['open']:>3} open  " + '; '.join(f"{s[0]} {s[1]}" + (f" ({s[3]})" if s[3] else '') for s in v['slots'] if s[1]))
