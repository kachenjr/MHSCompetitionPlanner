"""Volunteer check-in roster (Jarrett, Nov 7): every SignUpGenius job grouped by the same job kinds the check-in screen uses
(Parking & traffic, Band guides, Check-in tables, ...), each shift with who signed up (first and last name, a box to tick)
and the spots still open. Comments are left out (they can name other people or hold emails).
THE PDF HAS NAMES: keep it out of git (like the SUG export). From pkg/:
    BASE=<full SUG export> python3 ../tools/checkin_roster/make.py <SUG export> <out_dir>   -> <out_dir>/volunteer_checkin_roster.pdf
(BASE as for sug_status.py when the export is SUG's sign-ups-only list.)"""
import html, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'pkg'))
import sug_load
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SRC, OUT = sys.argv[1], os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else '.')
src = open(os.path.join(ROOT, 'pkg', 'sug_status.py')).read()
MAP = eval(src[src.index('MAP = {') + 6: src.index('\nif SHEET:', src.index('MAP = {'))])   # the SUG title -> job ids map, kept in one place
V = {r['id']: r for r in json.load(open(os.path.join(ROOT, 'current-event', 'app', 'volunteers.json')))['roles']}
BANDS = [b['name'] for b in json.load(open(os.path.join(ROOT, 'current-event', 'app', 'site.json')))['bands']]
# the check-in screen's job kinds (internal/src/pages/Hello.tsx TYPES), in its order
KINDS = [('parking', 'Parking & traffic', lambda r: r['group'] == 'parking'), ('guides', 'Band guides', lambda r: r['id'] == 'band-guide'),
         ('checkin', 'Check-in tables', lambda r: r['id'] in ('director-checkin-ab', 'director-checkin-c', 'volunteer-checkin')),
         ('field', 'On the field', lambda r: r['group'] == 'field' and r['id'] != 'band-guide'),
         ('hosp', 'Hospitality & building', lambda r: r['id'] in ('hospitality-lead', 'hospitality', 'hall-monitor')),
         ('stands', 'Stands & food', lambda r: r['group'] == 'stands'), ('press', 'Press box', lambda r: r['group'] == 'press'),
         ('money', 'Money', lambda r: r['group'] == 'money')]
def kind(title):
    for i in MAP.get(title, []):
        r = V.get(i)
        if r:
            for k, name, f in KINDS:
                if f(r): return k
    return 'other'
def T(t): m = round(t) + 600; h, mm = divmod(m, 60); return f'{(h - 1) % 12 + 1}:{mm:02d} {"AM" if h < 12 else "PM"}'
import difflib, re
def band(note):
    hit = [b for b in BANDS if b.lower() in note.lower()]
    if hit: return max(hit, key=len)
    m = re.match(r'Finalist-?\s*(\d+)', note.strip(), re.I)
    if m: return f'Finals band {m[1]}'
    w = [b for b in BANDS if difflib.SequenceMatcher(None, b.lower(), note.strip().lower()[:len(b)]).ratio() >= 0.85]
    return w[0] if len(w) == 1 else note.strip()
def who(n): return 'Boosters' if 'booster' in n.lower() else n
items = sug_load.load(SRC, os.environ.get('BASE'))
e = html.escape; asof = sug_load.asof_from(SRC)
by = {}
for it in items: by.setdefault(kind(it['title']), []).append(it)
out = []
for k, name, _ in KINDS + [('other', 'Other', None)]:
    its = by.get(k)
    if not its: continue
    jobs = []
    for it in sorted(its, key=lambda x: min((s['start'] if s['start'] is not None else -999) for s in x['slots'])):
        rows = []
        for s in sorted(it['slots'], key=lambda s: (s['start'] is not None, s['start'] or 0)):
            when = f'{T(s["start"])}–{T(s["end"])}' if s['start'] is not None else 'All day'
            extra = f' · {e(band(s["note"]))}' if it['title'] == 'Band Guides' and s['note'] else ''
            ppl = ''.join(f'<span class="p">☐ {e(who(n))}{f" ({q})" if q > 1 else ""}</span>' for n, q in s['names'])
            op = max(0, s['cap'] - s['filled']) if it['title'] != 'Band Guides' else (0 if s['names'] else 1)
            opn = f'<span class="open">{op} open</span>' if op else ''
            rows.append(f'<tr><td class="w">{when}{extra}</td><td>{ppl or "<span class=none>nobody yet</span>"} {opn}</td></tr>')
        jobs.append(f'<div class="job"><h3>{e(it["title"])}</h3><table>{"".join(rows)}</table></div>')
    out.append(f'<section><h2>{e(name)}</h2>{"".join(jobs)}</section>')
CSS = """@page{size:8.5in 11in;margin:.4in}*{box-sizing:border-box}body{margin:0;font-family:"Helvetica Neue",Arial,sans-serif;color:#111;font-size:9.5pt}
header{display:flex;align-items:baseline;gap:12px;border-bottom:3px solid #d3212b;padding-bottom:4px;margin-bottom:6px}h1{font-size:16pt;margin:0;white-space:nowrap}header span{color:#555}
h2{font-size:13pt;margin:10px 0 4px;padding:3px 8px;background:linear-gradient(90deg,#d3212b,#f9a21b);color:#fff;border-radius:4px;break-after:avoid}
.job{margin:0 0 6px}h3{font-size:10.5pt;margin:4px 0 2px;break-after:avoid}tr{break-inside:avoid}table{border-collapse:collapse;width:100%}td{border-bottom:1px solid #e3e3e3;padding:2px 4px;vertical-align:top}
td.w{white-space:nowrap;width:1.9in;font-weight:700}.p{display:inline-block;margin-right:12px}.open{color:#b3141c;font-weight:700}.none{color:#999}"""
doc = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><header><h1>Volunteer check-in: who signed up</h1>'
       f'<span>MSBA Class AA Championships · Saturday, November 7 · SignUpGenius as of {e(asof)}</span></header>{"".join(out)}</body></html>')
hp = os.path.join(OUT, 'volunteer_checkin_roster.html'); open(hp, 'w').write(doc)
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(); pg.goto('file://' + hp); pg.wait_for_timeout(400)
    pg.pdf(path=os.path.join(OUT, 'volunteer_checkin_roster.pdf'), width='8.5in', height='11in', print_background=True, prefer_css_page_size=True); br.close()
os.remove(hp); print('ok', os.path.join(OUT, 'volunteer_checkin_roster.pdf'), '| other:', [i['title'] for i in by.get('other', [])])
