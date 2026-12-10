"""Band guide sheets (Jarrett, Nov 7): one Letter landscape page per band, in performance order, so one print gives every
band's day: the facts (bay, check-in, warm-up, perform time), its schedule and its band-movement map (the school packet's
map, site/public/packets/<school>_band.jpg). Color (the default). Like the other crew printouts, the schedule stops at
prelims awards: nothing after that hints at who we expect in finals. The guide's first name comes from the SignUpGenius
export (internal/src/data/shift_names.json), as on the app's job pages. From the repo root:
    python3 tools/guide_sheets/make.py <out_dir>      -> <out_dir>/band_guide_sheets.pdf
"""
import html, json, os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
S = json.load(open(os.path.join(ROOT, 'current-event', 'app', 'site.json')))
P = json.load(open(os.path.join(ROOT, 'current-event', 'app', 'packets.json')))
NAMES = json.load(open(os.path.join(ROOT, 'current-event', 'app', 'shift_names.json')))['roles'].get('band-guide', [])
def T(t): m = round(t) + 600; h, mm = divmod(m, 60); return f'{(h - 1) % 12 + 1}:{mm:02d} {"AM" if h < 12 else "PM"}'
AWARDS = next(x['t'] for x in S['bands'][0]['timeline'] if x['key'] == 'awards')
BANDS = sorted([b for b in S['bands'] if not b.get('host')], key=lambda b: b['perform'])
DCI = {'AB': 'Lot A/B director check-in (east end of the drive between Lots A and B)', 'C': 'Lot C director check-in'}
e = html.escape

def guides(name):
    fs = [f for s in NAMES if s[2] == name for f in s[3]]
    return ', '.join(fs) if fs else 'not signed up yet'

def page(i, b):
    pk = next(v for v in P.values() if v['name'] == b['name'])
    rows = [x for x in b['timeline'] if x['t'] <= AWARDS] + [{'key': 'guide', 't': b['wustart'] - 20, 'label': 'Band guide meets the band at its trucks'}]
    rows.sort(key=lambda x: x['t'])
    tr = ''.join(f'<tr class="{"hi" if x["key"] in ("perform", "guide") else ""}"><td>{T(x["t"])}</td><td>{e(x["label"])}</td></tr>' for x in rows)
    facts = [('Trucks', f'{b["lotLabel"]} (in at {b.get("gateIn") or "-"})'), ('Director check-in', DCI.get(b.get('directorCheckin'), '-')),
             ('Warm-up', f'Warm-up {b["wu"]}, {T(b["wustart"])}'), ('Band guide', guides(b['name']))]
    ft = ''.join(f'<div><b>{e(k)}</b><span>{e(v)}</span></div>' for k, v in facts)
    img = os.path.join(ROOT, 'current-event', 'public', pk['mapBand'])
    return (f'<section class="pg"><div class="left"><div class="bar"></div><p class="ord">Performs #{i} of {len(BANDS)}</p><h1>{e(b["name"])}</h1>'
            f'<p class="perf">Performs <b>{T(b["perform"])}</b></p><div class="facts">{ft}</div>'
            f'<table>{tr}</table><p class="foot">After prelims awards: the top 10 are announced; the app shows the rest of the day.</p></div>'
            f'<img class="map" src="file://{img}"></section>')

CSS = """@page{size:11in 8.5in;margin:.35in}*{box-sizing:border-box}body{margin:0;font-family:"Helvetica Neue",Arial,sans-serif;color:#111}
.pg{height:7.78in;display:flex;gap:.22in;page-break-after:always;overflow:hidden}.pg:last-child{page-break-after:auto}
.left{width:3.55in;display:flex;flex-direction:column}.bar{height:7px;background:linear-gradient(90deg,#d3212b,#f9a21b);border-radius:4px}
.ord{margin:6px 0 0;font-size:10pt;color:#666;text-transform:uppercase;letter-spacing:.06em}h1{font-size:25pt;line-height:1.05;margin:2px 0 4px}
.perf{font-size:15pt;margin:0 0 8px;color:#b3141c}.facts div{display:flex;flex-direction:column;font-size:9.5pt;margin-bottom:5px}
.facts b{font-size:8pt;text-transform:uppercase;letter-spacing:.05em;color:#555}table{border-collapse:collapse;width:100%;font-size:9.5pt;margin-top:6px}
td{padding:3px 4px;border-bottom:1px solid #ddd;vertical-align:top}td:first-child{white-space:nowrap;font-weight:700;width:.8in}
tr.hi td{background:#fff3d6}.foot{font-size:8.5pt;color:#555;margin-top:auto}.map{height:7.78in;width:auto;max-width:6.5in;object-fit:contain;object-position:top}"""
doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(page(i + 1, b) for i, b in enumerate(BANDS))}</body></html>'
hp = os.path.join(OUT, 'band_guide_sheets.html'); open(hp, 'w').write(doc)
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(); pg.goto('file://' + hp); pg.wait_for_timeout(800)
    pg.pdf(path=os.path.join(OUT, 'band_guide_sheets.pdf'), width='11in', height='8.5in', print_background=True, prefer_css_page_size=True); br.close()
os.remove(hp); print('ok', len(BANDS), 'pages ->', os.path.join(OUT, 'band_guide_sheets.pdf'))
