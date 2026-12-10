"""Printed setup checklist (Jarrett, Nov 6): the current event's setup list (events/<id>/app/setupTasks.ts) on paper, for the crew who
like a hard copy. Color (the default). From engine/:
    cd internal && npx esbuild ../tools/setup_print/tasks.ts --bundle --platform=node --alias:@site=../site/src --alias:@internal=./src --alias:@event=../current-event --alias:@school=../../school --log-level=error | node > ../tools/setup_print/tasks.json
    python3 tools/setup_print/make.py <out_dir>      -> <out_dir>/setup_checklist.pdf
© 2026 Short Guy Studios."""
import base64, json, os, sys, html
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
D = json.load(open(os.path.join(HERE, 'tasks.json'))); SIGNS = os.path.join(HERE, '..', '..', 'current-event', 'public') + '/'
def T(t):
    fri = t < -600; m = round(t) + 600 + (1440 if fri else 0); h, mm = divmod(m, 60)
    return ('Fri ' if fri else '') + f'{(h - 1) % 12 + 1}:{mm:02d} {"AM" if h < 12 else "PM"}'
e = lambda s: html.escape(s or '')
def img(p): return 'data:image/jpeg;base64,' + base64.b64encode(open(SIGNS + p, 'rb').read()).decode()
TABLES = 'Athletics Hallway, west side of the school, just south of the restroom door (15 tables). Tables already up at the concession stand go first for spots near the stands.'
TABLE_NOTE = 'If the tables aren’t set outside the door, call Jarrett to let you in. Grab a Gator or someone with a pickup to move them. Rainy or windy Friday: don’t set it up; stage it (folded) where it goes, and it goes up Saturday morning.'
out = []
for d in D['days']:
    ts = [t for t in D['tasks'] if t['day'] == d['id']]
    if not ts: continue
    out.append(f'<h2 class="day">{e(d["title"])}</h2><p class="sub">{e(d["sub"])}</p>')
    for k in D['kinds']:
        g = [t for t in ts if t['kind'] == k['id']]
        if not g: continue
        froms = {t['from'] for t in g}; shared = froms.pop() if len(froms) == 1 else None
        tbl = not shared and sum(t['from'].startswith(TABLES) for t in g) > 1   # tables: say where they live once, keep each task's extra (the canopy)
        notes = [t.get('note') for t in g]; shared_note = TABLE_NOTE if k['id'] == 'table' and sum(n == TABLE_NOTE or (n or '').startswith(TABLE_NOTE) for n in notes) > 1 else None
        out.append(f'<h3>{e(k["title"])}</h3>' + (f'<p class="from"><b>Get them from:</b> {e(shared)}</p>' if shared else '') + (f'<p class="from"><b>Get tables from:</b> {e(TABLES)}</p>' if tbl else '') + (f'<p class="from"><b>Tables:</b> {e(TABLE_NOTE)}</p>' if shared_note else ''))
        rows = []
        for t in g:
            note = t.get('note') or ''
            if shared_note and note.startswith(TABLE_NOTE): note = note[len(TABLE_NOTE):].strip()
            pic = f'<img src="{img(t["photo"])}">' if t.get('photo') else ''
            fr = t['from'][len(TABLES):].strip() if tbl and t['from'].startswith(TABLES) else t['from']
            extra = ('' if shared or not fr else f'<div class="sm"><b>From:</b> {e(fr)}</div>') + (f'<div class="sm"><b>Note:</b> {e(note)}</div>' if note else '')
            rows.append(f'<tr><td class="box">☐</td><td class="pic">{pic}</td><td><b>{e(t["title"])}</b><div class="sm">{e(t["qty"])}</div>{extra}</td>'
                        f'<td>{e(t["where"])}</td><td class="by">{T(t["by"]) if t.get("by") is not None else ""}</td><td class="who"></td></tr>')
        out.append('<table><tr><th></th><th></th><th>Task</th><th>Where it goes</th><th>By</th><th>Who</th></tr>' + ''.join(rows) + '</table>')
CSS = """@page { size: 8.5in 11in; margin: .45in .45in .5in; } * { box-sizing: border-box; } body { font-family: "Helvetica Neue", Arial, sans-serif; color: #111; font-size: 9pt; margin: 0; }
h1 { font-size: 20pt; margin: 0 0 2px; } .bar { height: 5px; background: linear-gradient(90deg, #d3212b, #f9a21b); border-radius: 3px; margin: 4px 0 6px; }
.intro { font-size: 9.5pt; margin: 0 0 4px; } h2.day { font-size: 14pt; margin: 12px 0 0; color: #b01c24; page-break-after: avoid; } .sub { margin: 1px 0 4px; font-size: 9pt; color: #333; }
h3 { font-size: 11pt; margin: 8px 0 2px; page-break-after: avoid; } .from { margin: 0 0 3px; font-size: 8.6pt; }
table { width: 100%; border-collapse: collapse; } th { text-align: left; font-size: 8pt; color: #555; border-bottom: 1.5px solid #333; padding: 2px 4px; }
td { border-bottom: 1px solid #ccc; padding: 3px 4px; vertical-align: top; } tr { page-break-inside: avoid; }
td.box { font-size: 15pt; width: .3in; line-height: 1; } td.pic { width: .5in; } td.pic img { width: .42in; border-radius: 3px; box-shadow: 0 0 0 .5px #999; }
td.by { white-space: nowrap; width: .85in; font-weight: 700; } td.who { width: .9in; border-left: 1px dotted #bbb; } td:nth-child(4) { width: 2.3in; }
.sm { font-size: 8pt; color: #333; margin-top: 1px; }"""
H = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>Setup checklist</h1>'
     f'<div class="intro">MSBA Class AA Championships · Friday 6:00 to 9:00 PM (during band practice), then Saturday morning. The same list is in the app: '
     f'scan the sign-in QR, pick <b>Setup &amp; teardown</b>, tap <b>I’m on it</b> and <b>Done</b> so everyone sees what’s taken. On paper: check it off and put your initials. '
     f'One person per task (bring a friend if it’s heavy). Not sure? Ask for Jarrett or Jason.</div><div class="bar"></div>' + ''.join(out) + '</body></html>')
hp = os.path.join(OUT, 'setup_checklist.html'); open(hp, 'w').write(H)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); pg.goto('file://' + hp); pg.wait_for_timeout(400)
    pg.pdf(path=os.path.join(OUT, 'setup_checklist.pdf'), format='Letter', print_background=True, prefer_css_page_size=True,
           display_header_footer=True, header_template='<span></span>', footer_template='<div style="font-size:7pt;width:100%;text-align:center;color:#777">Setup checklist · page <span class="pageNumber"></span> of <span class="totalPages"></span></div>')
    b.close()
print('ok')
