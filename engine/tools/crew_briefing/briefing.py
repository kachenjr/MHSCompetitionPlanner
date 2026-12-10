"""Parking & traffic crew briefing (Jarrett, Nov 4): one printable packet for the gate positions, for a volunteer meeting.
   python3 tools/crew_briefing/briefing.py <out_dir>
Needs: the internal app running at http://localhost:4179 (for the "Where" maps, the same ones the job pages show), and these
already rendered into <out_dir>: lot_maps_print.pdf (NEUTRAL=1 tools/peak_parking/peak_map.py) and logistics_map.pdf
(tools/logistics_map/make_map.py). pip install segno (the QR code for the app preview).
Pages: overview, the truck & bus map, then each post: its job sheet and (Gates A, C, D, E) its lot map + schedule.
Timelines stop at prelims awards: after that, who leaves when would hint at who we expect in finals (never shown).
© 2026 Short Guy Studios."""
import base64, io, json, os, subprocess, sys
import segno
from playwright.sync_api import sync_playwright
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); OUT = sys.argv[1]; U = 'http://localhost:4179/'
VOL = json.load(open(os.path.join(ROOT, 'current-event/app/volunteers.json'))); R = {r['id']: r for r in VOL['roles']}
SUG = json.load(open(os.path.join(ROOT, 'current-event/app/sug_open.json')))
PRELIMS_AWARDS = 390   # 4:30 PM (site/src/lib/event.ts)
PREVIEW_URL = 'https://aa-internal.miamisburgboosters.org/?t=PREVIEW'
BANDS = [b['name'] for b in json.load(open(os.path.join(ROOT, 'current-event/app/site.json')))['bands']]
SCHOOL = lambda s: s.startswith(tuple(BANDS))   # a line about one school's trucks or buses (after prelims awards those would hint at finalists)
NOTE = lambda s: not SCHOOL(s) or s.startswith('If Hart County')   # the day's other notes: our band's buses, basketball, finals spectators
import importlib.util as _u; _spec = _u.spec_from_file_location('vr', os.path.join(ROOT, 'current-event/pipeline/volunteer_roles.py')); _vr = _u.module_from_spec(_spec); _spec.loader.exec_module(_vr)
BASKETBALL = _vr.BASKETBALL   # on every gate job: printed once per page instead of in each job's list
def T(t):
    m = round(t) + 600; h, mm = divmod(m, 60); return f'{(h - 1) % 12 + 1}:{mm:02d} {"AM" if h < 12 else "PM"}'
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def trim(f):   # cut the black margin where the map runs past the aerial photo
    from PIL import Image
    import numpy as np
    im = Image.open(f).convert('RGB'); a = np.asarray(im.convert('L')) > 40
    rows, cols = np.where(a.mean(1) > 0.3)[0], np.where(a.mean(0) > 0.3)[0]   # rows/columns that are mostly photo
    if len(rows) and len(cols): im.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)).save(f)
def img(path):   # embedded as JPEG to keep the PDF small enough to email
    from PIL import Image
    b = io.BytesIO(); Image.open(path).convert('RGB').save(b, 'JPEG', quality=85); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

# each post: title, what it is, the jobs on it, whose "Where" map, whose timeline, the lot map page (1-based in lot_maps_print.pdf)
POSTS = [
    ('Gate A', 'Belvo Rd, west end · trucks and buses for Lots A and B', ['gate-a', 'gate-a-truck'], 'gate-a', None, 1),
    ('Gate B', 'Belvo Rd, main entrance · spectators in and out; trucks and buses leave here', ['gate-b1', 'gate-b2'], 'gate-b2', 'gate-b1', None),
    ('Student crossing', 'where Lots A and B meet the Gate B lane · bands cross to warm-up and the field', ['crossing'], 'crossing', 'crossing', None),
    ('Gate C', 'Belvo Rd, east end · trucks and buses for Lot C', ['gate-c', 'gate-c-truck'], 'gate-c', None, 2),
    ('Gate D', 'Gebhart Church Rd · Lot C buses out, Hart County in', ['gate-d', 'gate-d2'], 'gate-d', 'gate-d', 3),
    ('Gate E · Bus lot', 'Gebhart Church Rd · every school’s buses park here', ['gate-e', 'shuttle'], 'gate-e', None, 4),
]

CSS = """@page { size: 11in 8.5in; margin: 0.35in; } * { box-sizing: border-box; }
body { margin: 0; font-family: "Helvetica Neue", Arial, sans-serif; color: #1a1a1a; }
.pp { width: 10.3in; height: 7.8in; page-break-after: always; display: flex; flex-direction: column; gap: 8px; overflow: hidden; }
h1 { font-size: 24pt; margin: 0; } h1 small { font-size: 11pt; font-weight: 400; color: #555; margin-left: 10px; }
.bar { height: 5px; background: linear-gradient(90deg, #d3212b, #f9a21b); border-radius: 3px; }
.cols { display: flex; gap: 18px; flex: 1; min-height: 0; } .col { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 8px; }
h2 { font-size: 13pt; margin: 4px 0 2px; color: #b01c24; } h3 { font-size: 11.5pt; margin: 6px 0 2px; }
p, li { font-size: 10pt; line-height: 1.35; margin: 0; } ul { margin: 2px 0 0 0; padding-left: 16px; } li { margin-bottom: 2px; }
.muted { color: #555; font-size: 9pt; } .lead { font-size: 12pt; }
.tiles { display: flex; gap: 10px; } .tile { flex: 1; border: 1px solid #ddd; border-top: 4px solid #d3212b; border-radius: 6px; padding: 6px 8px; }
.tile b { display: block; font-size: 22pt; } .tile span { font-size: 9pt; color: #444; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; } td, th { border-bottom: 1px solid #ddd; padding: 3px 5px; text-align: left; vertical-align: top; }
th { font-size: 8.5pt; color: #555; } tr:nth-child(even) td { background: #f6f6f6; }
.open { background: #f9a21b; color: #000; font-weight: 700; border-radius: 99px; padding: 0 7px; font-size: 9pt; white-space: nowrap; }
.job { border: 1px solid #ddd; border-left: 5px solid #f9a21b; border-radius: 6px; padding: 6px 10px; }
.job .bring { margin-top: 4px; color: #444; font-size: 9pt; }
.map img { width: 100%; border: 1px solid #999; border-radius: 4px; display: block; }
.tl { columns: 3; column-gap: 14px; font-size: 8.6pt; } .tl div { break-inside: avoid; padding: 1px 0; border-bottom: 1px solid #eee; }
.tl b { display: inline-block; width: 58px; color: #b01c24; } .tl.big { font-size: 10.5pt; } .tl.big b { width: 72px; } .tl.big div { padding: 2px 0; }
.qr { display: flex; gap: 10px; align-items: center; border: 1px dashed #999; border-radius: 6px; padding: 6px; } .qr img { width: 1.25in; }
"""

def overview():
    rows = ''.join(f'<tr><td><b>{esc(t)}</b></td><td>{esc(sub.split(" · ", 1)[1])}</td><td>{"<br>".join(esc(R[j]["title"]) for j in jobs)}</td></tr>'
                   for t, sub, jobs, *_ in POSTS)
    p = SUG['roles']['parking']
    shifts = ''.join(f'<tr><td>{esc(s[0])}</td><td>{"<span class=open>" + str(s[1]) + " open</span>" if s[1] else "full"}</td></tr>' for s in p['slots'])
    q = segno.make(PREVIEW_URL, error='m'); b = io.BytesIO(); q.save(b, kind='png', scale=8, border=2)
    qr = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
    return f"""<div class="pp"><h1>Parking &amp; traffic crew <small>MSBA Class AA Championships · Saturday, November 7 · Miamisburg High School</small></h1><div class="bar"></div>
<div class="cols"><div class="col">
<p class="lead"><b>Every truck, bus and car already has a plan.</b> Every school has its own truck bay, an arrival time, and a route in and out.
Each post gets a printed map and schedule, and the app on your phone shows what is coming to your post next.</p>
<div class="tiles"><div class="tile"><b>26</b><span>bands</span></div><div class="tile"><b>56+</b><span>trucks &amp; trailers, each with a bay</span></div>
<div class="tile"><b>~47</b><span>buses, parked at Gate E</span></div><div class="tile"><b>5</b><span>gates + the student crossing</span></div></div>
<h2>The posts</h2><table><tr><th>Post</th><th>What comes through</th><th>Jobs</th></tr>{rows}</table>
<p class="muted">Arrivals are staggered: each school's trucks come about 30 minutes before its director checks in, buses about 7 minutes after the trucks. First trucks about 6:40 AM, last school in about 1:50 PM. The parking lead runs the truck lots; Jarrett runs parking from Control.</p>
</div><div class="col" style="flex:0.8">
<h2>Shifts (sign up on SignUpGenius)</h2><table><tr><th>Parking shift</th><th></th></tr>{shifts}</table>
<p class="muted">As of {esc(SUG["asOf"])}. Pick the post you want, or the parking lead places you.</p>
<h2>When you get here</h2><ul><li><b>Park at the Greenhouse church</b>, 1999 Belvo Rd, directly across from Gate C (not in the school lots). Walk in, or ask the Gate C attendant for a ride.</li>
<li>Check in at <b>volunteer check-in</b> outside the band room: coffee, donuts, your vest and radio.</li><li>The <b>parking lead</b> sends you to your post with its map and schedule.</li></ul>
<h2>Try the app before Saturday</h2><div class="qr"><img src="{qr}"><p>Scan, tap <b>Sign in</b>, pick a parking job and look around: it's a preview, nothing you tap is saved.
On the day you get the real code at volunteer check-in.<br><span class="muted">aa-internal.miamisburgboosters.org · preview works until Friday 5:00 PM</span></p></div>
</div></div></div>"""

def post_page(t, sub, jobs, where, tl):
    cards = ''.join(f'<div class="job"><h3>{esc(R[j]["title"])}</h3><p>{esc(R[j]["pitch"])}</p><ul>{"".join("<li>" + esc(d) + "</li>" for d in R[j]["duties"] if d != BASKETBALL)}</ul>'
                    f'<p class="bring"><b>Bring / you’ll get:</b> {esc(R[j]["gear"])}</p></div>' for j in jobs)
    tlh = ''
    if tl:
        ev = [(x, s) for x, s in R[tl]['events'] if x < PRELIMS_AWARDS or NOTE(s)]   # after awards: only the day's notes (our band's buses, basketball), no school leaving
        tlh = (f'<div class="pp"><h1>{esc(t)}: what happens when <small>{esc(sub)}</small></h1><div class="bar"></div><div class="tl big">{"".join(f"<div><b>{T(x)}</b>{esc(s)}</div>" for x, s in ev)}</div>'
               f'<p class="muted">After prelims awards (4:30 PM) schools start heading home; the finalists leave after finals awards (9:45 PM). The app shows it as it happens.</p></div>')
    return (f'<div class="pp"><h1>{esc(t)} <small>{esc(sub)}</small></h1><div class="bar"></div><div class="cols"><div class="col">{cards}</div>'
            f'<div class="col"><div class="map"><img src="{img(os.path.join(OUT, f"where_{where}.png"))}"></div><p class="muted">The pink dot / outline is the post (the same map is on the job page in the app).</p>{also(jobs, tl)}</div></div></div>', tlh)   # Nov 6: the timeline gets its own page

def also(jobs, tl):   # Nov 6: basketball (every gate) and, for posts without a timeline, the day's notes
    bb = any(BASKETBALL in R[j]['duties'] for j in jobs)
    notes = [] if tl else sorted({(x, s) for j in jobs for x, s in R[j]['events'] if NOTE(s)})
    if not bb and not notes: return ''
    return ('<div class="job" style="border-left-color:#d3212b"><h3>Also at the school Saturday</h3><ul>' + (f'<li>{esc(BASKETBALL)}</li>' if bb else '')
            + ''.join(f'<li><b>{T(x)}</b> {esc(s)}</li>' for x, s in notes) + '</ul></div>')

with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={'width': 600, 'height': 1000}, device_scale_factor=2.5); pg = c.new_page()   # narrow: a squarer map for the right column
    for _, _, _, w, _, _ in POSTS:
        pg.goto(U + f'?clock=fri 3:00pm#/crew/{w}'); pg.wait_for_timeout(1300); pg.add_style_tag(content='.mapctl{display:none!important}')
        f = os.path.join(OUT, f'where_{w}.png'); pg.locator('.card').filter(has=pg.locator('h2', has_text='Where')).locator('.map').first.screenshot(path=f)
        trim(f)
    pages = [overview()]; NP = []   # NP: each post's page numbers in crew_pages.pdf
    for t, s_, j, w, tl, _ in POSTS:
        pp = [x for x in post_page(t, s_, j, w, tl) if x]; NP.append([str(len(pages) + k + 1) for k in range(len(pp))]); pages += pp
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>' + ''.join(pages) + '</body></html>'
    hp = os.path.join(OUT, 'crew_pages.html'); open(hp, 'w').write(html)
    pg.goto('file://' + os.path.abspath(hp)); pg.wait_for_timeout(500)
    pg.pdf(path=os.path.join(OUT, 'crew_pages.pdf'), width='11in', height='8.5in', print_background=True, prefer_css_page_size=True)
    b.close()
# assemble: overview, truck & bus map, then each post's job sheet + its lot page
J, L, M = os.path.join(OUT, 'crew_pages.pdf'), os.path.join(OUT, 'lot_maps_print.pdf'), os.path.join(OUT, 'logistics_map.pdf')
args = [J, '1', M, '1']
for i, (*_, lot) in enumerate(POSTS):
    args += [J, ','.join(NP[i])] + ([L, str(lot)] if lot else [])
subprocess.run(['qpdf', '--empty', '--pages', *args, '--', os.path.join(OUT, 'parking_crew_briefing.pdf')], check=True)
print('wrote', os.path.join(OUT, 'parking_crew_briefing.pdf'))
# Nov 6: one printout per post for the day (its job sheet + its lot map and schedule), and all of them in one file
SLUG = {'Gate A': 'gate_a', 'Gate B': 'gate_b', 'Student crossing': 'student_crossing', 'Gate C': 'gate_c', 'Gate D': 'gate_d', 'Gate E · Bus lot': 'gate_e_bus_lot'}
allp = []
for i, (t, *_, lot) in enumerate(POSTS):
    a = [J, ','.join(NP[i])] + ([L, str(lot)] if lot else []); allp += a
    subprocess.run(['qpdf', '--empty', '--pages', *a, '--', os.path.join(OUT, f'post_{SLUG[t]}.pdf')], check=True)
subprocess.run(['qpdf', '--empty', '--pages', *allp, '--', os.path.join(OUT, 'gate_printouts.pdf')], check=True)
print('wrote', os.path.join(OUT, 'gate_printouts.pdf'), 'and post_*.pdf')
