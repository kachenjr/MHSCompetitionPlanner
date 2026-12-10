"""Band movement map: how a band moves through the day, truck lot -> warm-up -> band entrance -> field -> back to the trucks.
   python3 tools/band_map/band_map.py [out_dir]  -> band_map.html / .pdf (Letter landscape) / .png
No school names and no times on purpose (Jarrett, Oct 29): one of two uncluttered maps for the crews (this one and the
parking map), reusable for any event at this campus. The routes are the walking routes from the site simulation (the
V1.4 plan, out/plan_north_flip_b_expected.json), cut off at the edge of each truck lot so they don't depend on lanes.
© 2026 Short Guy Studios."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); os.environ.setdefault('REPO', ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'logistics_map')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'peak_parking'))
from maplib import Map, SITE, LANE, G, mid
K9 = json.load(open(os.path.join(ROOT, '..', 'school', 'kml', 'kml_n10.json')))
from lanes import lot_a, lot_b, lot_c, behind_school
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
SIM = json.load(open(os.path.join(ROOT, '..', 'events', '2026-10-24-invitational', 'out', 'plan_north_flip_b_expected.json')))
LEG = {e['name']: e['legs'] for e in SIM['entities'] if e['kind'] == 'band'}

# ---- steps (one colour each)
STEP = [('1', 'Trucks to warm-up', '#1f63d6'), ('2', 'Warm-up to the band entrance', '#e06a00'),
        ('3', 'On the field', '#1d8a3c'), ('4', 'Back to the trucks', '#8e2aa8')]
COL = {s[0]: s[2] for s in STEP}

# ---- truck lots (outlines only, so the map works for any lane plan)
def outline(lanes): return unary_union([Polygon(L.poly).buffer(2) for L in lanes]).convex_hull
LOTS = {'A': outline(lot_a()), 'B': outline(lot_b()), 'C': Polygon(lot_c()[4]), 'S': Polygon(behind_school().poly)}
LOTNAME = {'A': 'LOT A', 'B': 'LOT B', 'C': 'LOT C', 'S': 'LANE BEHIND THE SCHOOL'}

def leave(pts, poly):
    """the part of a walk after it leaves the lot (starts on the lot's edge)"""
    line = LineString(pts); out = line.difference(poly.buffer(1))
    parts = sorted(getattr(out, 'geoms', [out]), key=lambda g: line.project(Point(g.coords[0])))
    keep = [p for p in parts if p.length > 25]
    if not keep: return pts
    start = line.project(Point(keep[0].coords[0])); return [line.interpolate(start).coords[0]] + [p for p in pts if line.project(Point(p)) > start + 0.5]
def arrive(pts, poly): return leave(pts[::-1], poly)[::-1]

def from_center(pts, poly):
    """start at the middle of the lot and join the walk where it passes closest"""
    c = poly.centroid; line = LineString(pts); d = line.project(c); j = line.interpolate(d).coords[0]
    return [(c.x, c.y), j] + [q for q in pts if line.project(Point(q)) > d + 0.5]
# routes: (step, points). One school stands in for each lot / warm-up pairing; names never reach the page.
R = []
WUP = {k: Polygon(w) for k, w in SITE['layers']['warmups'].items()}
def wu_of(pts): return min(WUP, key=lambda k: WUP[k].distance(Point(pts[-1])))
for band, lot in (('John Hardin', 'A'), ('Waynesville', 'A'), ('National Trail', 'B'), ('Grant County', 'B'), ('Madison', 'C')):   # the lane behind the school follows Lot C's walk (Jarrett, Oct 30)
    pts = LEG[band][1]['pts']         # lot -> its warm-up, from the lot's edge to the warm-up's edge
    if lot == 'C': pts = from_center(pts, LOTS['C'])                  # Lot C: from the middle of the lot (Jarrett, Oct 30)
    else: pts = leave(pts, LOTS[lot])
    R.append(('1', arrive(pts, WUP[wu_of(pts)])))
for band in ('National Trail', 'Grant County', 'Madison'):              # warm-up A / B / C -> band entrance, from the warm-up's edge
    pts = LEG[band][2]['pts']; R.append(('2', leave(pts, WUP[min(WUP, key=lambda k: WUP[k].distance(Point(pts[0])))])))
FIELD = Polygon(SITE['layers']['field'][:4])
ONF = LEG['National Trail'][3]['pts']                                # in at the north end zone to the performance spot
def off_field(pts): out = leave(pts, FIELD); return out, pts[:pts.index(min(pts, key=lambda q: math.dist(q, out[0])))] + [out[0]]
EXITS = {}
def fork(main, pts, tol=6):
    """the part of pts after it leaves the main line (one line with a branch instead of two that overlap)"""
    L = LineString(main); i = next(k for k, q in enumerate(pts) if L.distance(Point(q)) > tol)
    return [L.interpolate(L.project(Point(pts[i - 1]))).coords[0]] + pts[i:]
for band, lot in (('John Hardin', 'A'), ('National Trail', 'B'), ('Madison', 'C')):   # the lane behind the school: no line of its own (Oct 30)
    back = LEG[band][4]['pts']; out, inside = off_field(back)
    EXITS.setdefault('C' if lot == 'C' else 'AB', (inside, out[0]))
    pts = arrive(out, LOTS[lot])
    if lot == 'C':   # Lot C: arrow into the middle of the lot, stopping short of the step 1 start dot (Jarrett, Oct 30)
        c = LOTS['C'].centroid; e = pts[-1]; d = math.dist(e, (c.x, c.y)); f = max(0, (d - 30) / d); pts = pts + [(e[0] + (c.x - e[0]) * f, e[1] + (c.y - e[1]) * f)]
    R.append(('4', pts))
for k, (inside, _) in EXITS.items(): R.append(('3', ONF + inside[1:]))   # perform, then off the field by that side's exit
# The less steep way between the band entrance and the sidewalk (KML "Less Steep Entrance for Frontline or Smaller Props"),
# a fork off step 2 (going in) and off step 4 for Lot C and the lane (coming out). Jarrett, Oct 30.
LS = K9['Less Steep Entrance for Frontline or Smaller Props']          # entrance end first, sidewalk end last
def snap(route, q): L = LineString(route); return L.interpolate(L.project(Point(q))).coords[0]
main2 = LEG['National Trail'][2]['pts']; backC = R[[i for i, (st, _) in enumerate(R) if st == '4'][2]][1]
FORK2 = [snap(main2, LS[-2])] + LS[-2:1:-1] + [snap(main2, LS[1])]      # off the sidewalk, down the gentle ramp, back onto the way in
FORK4 = [snap(backC, LS[2])] + LS[2:-1] + [snap(backC, LS[-2])]         # off the way out, up the gentle ramp, back onto the sidewalk
FORKS = [('2', LineString(FORK2).offset_curve(-5)), ('4', LineString(FORK4).offset_curve(-5))]

ALL = [p for _, pts in R for p in pts]
XL, XR = -40, 1560; YT, YB = 380, max(-790, min(p[1] for p in ALL) - 40)
M = Map(XL, XR, YT, YB, 1.7)
MK = ''.join(f'<marker id="a{k}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="2.6" markerHeight="2.6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for k, c in COL.items())

for k, poly in LOTS.items():
    M.add(f'<polygon points="{M.pts(list(poly.exterior.coords))}" fill="#ffffff" fill-opacity="0.55" stroke="{LANE}" stroke-width="3"/>')
for k, w in SITE['layers']['warmups'].items():
    M.add(f'<polygon points="{M.pts(w)}" fill="#fff6c8" fill-opacity="0.55" stroke="#b08a00" stroke-width="3" stroke-dasharray="10 6"/>')
fld = SITE['layers']['field'][:4]
M.add(f'<polygon points="{M.pts(fld)}" fill="#e9f7ec" fill-opacity="0.35" stroke="{COL["3"]}" stroke-width="3"/>')

def route(step, pts, w=7, end=True):
    c = COL[step]; d = ' stroke-dasharray="16 9"' if step == '4' else ''
    M.add(f'<polyline points="{M.pts(pts)}" fill="none" stroke="white" stroke-width="{w + 5}" stroke-linejoin="round" stroke-linecap="round" opacity="0.85"/>')
    M.add(f'<polyline points="{M.pts(pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{d}{f' marker-end="url(#a{step})"' if end else ''}/>')
    line = LineString(pts)                         # arrowheads along the way, every ~180 ft
    for s in range(130, int(line.length) - 60, 180):
        a, b = line.interpolate(s).coords[0], line.interpolate(s + 6).coords[0]
        (x0, y0), (x1, y1) = M.p(*a), M.p(*b); ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        M.add(f'<path d="M-9,-8 L5,0 L-9,8" transform="translate({x0:.1f},{y0:.1f}) rotate({ang:.1f})" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
def network(routes, tol=20, step_ft=4):
    """Shared walking draws once (Jarrett, Oct 30): the shortest route is drawn whole (the common line to the nearest
    destination); each other route adds only the part of it that isn't already drawn, starting where it leaves the drawn
    line and ending at its own destination (or where it joins the drawn line again, e.g. a second lot joining the trunk).
    Returns [(points, ends_at_destination)]."""
    out, drawn = [], None
    for pts in sorted(routes, key=lambda p: LineString(p).length):
        L = LineString(pts); n = max(2, int(L.length / step_ft)); d = [L.interpolate(L.length * i / n).coords[0] for i in range(n + 1)]
        if drawn is None: out.append((pts, True)); drawn = L; continue
        far = [drawn.distance(Point(q)) > tol for q in d]; i = 0
        while i <= n:
            if not far[i]: i += 1; continue
            j = i
            while j + 1 <= n and far[j + 1]: j += 1
            seg = d[i:j + 1]
            if i > 0: seg = [drawn.interpolate(drawn.project(Point(d[i - 1]))).coords[0]] + seg   # start on the drawn line
            if j < n: seg = seg + [drawn.interpolate(drawn.project(Point(d[j + 1]))).coords[0]]     # rejoin it
            piece = LineString(seg).simplify(1.0)
            if piece.length > 20: out.append((list(piece.coords), j == n))
            i = j + 1
        drawn = unary_union([drawn, L])
    return out
for step in ('4', '1', '2', '3'):                 # back-to-trucks underneath, so the way out reads on top
    for pts, end in network([p for st, p in R if st == step]): route(step, pts, end=end)
for s, ln in FORKS: route(s, list(ln.coords), w=5)
x, y = M.p(*R[4][1][0]); M.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{COL["1"]}" stroke="white" stroke-width="3"/>')   # Lot C walk starts mid-lot

def badge(at, step, r=17):
    x, y = M.p(*at); M.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{COL[step]}" stroke="white" stroke-width="4"/><text x="{x:.0f}" y="{y + r * 0.42:.0f}" class="bn" style="font-size:{r * 1.2:.0f}px">{step}</text>')
def along(pts, f): L = LineString(pts); return L.interpolate(L.length * f).coords[0]
I = {}
for i, (st, pts) in enumerate(R): I.setdefault(st, []).append(i)
badge(along(R[2][1], 0.5), '1'); badge(along(R[4][1], 0.45), '1')
badge(along(R[I['2'][0]][1], 0.62), '2'); badge(along(R[I['2'][2]][1], 0.18), '2')
badge(along(R[I['3'][0]][1], 0.3), '3')
badge(along(R[I['4'][0]][1], 0.55), '4'); badge(along(R[I['4'][2]][1], 0.45), '4')

def lbl(x, y, t, cls, anchor='middle', fill=None): M.text(x, y, t, cls, fill=fill, anchor=anchor)
for k, poly in LOTS.items():
    c = poly.centroid
    if k == 'S': lbl(c.x + 10, c.y - 30, LOTNAME[k], 'lot2')
    elif k == 'C': lbl(c.x + 6, c.y + 140, LOTNAME[k], 'lot')
    else: lbl(c.x, c.y - 9, LOTNAME[k], 'lot')
for k, w in SITE['layers']['warmups'].items():
    c = Polygon(w).centroid; lbl(c.x, c.y + (24 if k != 'C' else -36), f'Warm-up {k}', 'wu')
ent = ONF[0]
x, y = M.p(*ent); M.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{COL["2"]}" stroke="white" stroke-width="3"/>')
M.label(x - 18, y + 7, ['Band entrance'], COL['2'], anchor='end', fs=21)
for k, (inside, ex) in EXITS.items():
    x, y = M.p(*ex); M.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{COL["4"]}" stroke="white" stroke-width="3"/>')
    t = ['Exit to', 'Lots A &amp; B'] if k == 'AB' else ['Exit to Lot C', '&amp; the lane.', 'Large props use', 'this exit.']
    M.label(x + (-70 if k == 'AB' else 18), y + (-10 if k == 'AB' else 6), t, COL['4'], anchor='end' if k == 'AB' else 'start', fs=20)
c = FIELD.centroid; M.text(c.x - 40, c.y, 'FIELD', 'fl', anchor='middle', rot=-90)
x, y = M.p(905, -300); M.label(x + 16, y - 20, ['Less steep way:', 'frontline &amp;', 'smaller props'], '#5a3b8c', fs=19)
M.add(f'<g transform="translate({M.W - 330},{M.H - 44})"><rect x="0" y="0" width="200" height="10" fill="#222"/><rect x="100" y="0" width="100" height="10" fill="white" stroke="#222" stroke-width="2"/><text x="100" y="32" class="na">200 ft</text></g>'
      f'<g transform="translate({M.W - 60},{M.H - 58})"><path d="M0,-34 L13,8 L0,0 L-13,8 z" fill="#222"/><text x="0" y="30" class="na">N</text></g>')

SVG = M.svg().replace('<defs>', '<defs>' + MK, 1)
KEY = ''.join(f'<span class="k"><b style="background:{c}">{n}</b>{t}</span>' for n, t, c in STEP)
HTML = f'''<!doctype html><html><head><meta charset="utf-8"><title>Band Movement Map</title><style>
@page {{ size: 11in 8.5in; margin: 0.28in; }} * {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "Helvetica Neue", Arial, sans-serif; color: #1a1a1a; background: white; }}
.page {{ width: 10.44in; height: 7.94in; display: flex; flex-direction: column; gap: 0.08in; }}
.head {{ display: flex; align-items: baseline; justify-content: space-between; }} h1 {{ font-size: 18pt; margin: 0; }} .sub {{ color: #555; font-size: 10pt; }}
.map {{ flex: 1; min-height: 0; display: flex; justify-content: center; }} .map svg {{ height: 100%; width: auto; max-width: 100%; display: block; border: 1px solid #aaa; }}
.key {{ display: flex; flex-wrap: wrap; gap: 4px 22px; font-size: 10.5pt; align-items: center; }} .k {{ display: inline-flex; align-items: center; gap: 7px; }}
.k b {{ width: 22px; height: 22px; border-radius: 50%; color: white; display: inline-flex; align-items: center; justify-content: center; font-size: 11pt; }}
.note {{ color: #555; font-size: 8.5pt; margin-left: auto; }}
svg text {{ font-family: "Helvetica Neue", Arial, sans-serif; }}
.bn {{ font-weight: 800; fill: white; text-anchor: middle; }}
.lot {{ font-size: 30px; font-weight: 800; fill: {LANE}; paint-order: stroke; stroke: white; stroke-width: 7px; letter-spacing: 2px; }}
.lot2 {{ font-size: 21px; font-weight: 800; fill: {LANE}; paint-order: stroke; stroke: white; stroke-width: 6px; letter-spacing: 1px; }}
.wu {{ font-size: 24px; font-weight: 800; fill: #7a5c00; paint-order: stroke; stroke: white; stroke-width: 6px; }}
.fl {{ font-size: 30px; font-weight: 800; fill: {COL["3"]}; paint-order: stroke; stroke: white; stroke-width: 7px; letter-spacing: 6px; }}
.pl {{ font-weight: 800; paint-order: stroke; stroke: white; stroke-width: 5px; }}
.road {{ font-size: 19px; font-weight: 700; letter-spacing: 4px; fill: #444; paint-order: stroke; stroke: white; stroke-width: 5px; }}
.na {{ font-size: 20px; font-weight: 700; text-anchor: middle; }}
</style></head><body><div class="page">
<div class="head"><h1>Miamisburg High School: Band Movement</h1><div class="sub">1860 Belvo Rd, Miamisburg, OH 45342</div></div>
<div class="map">{SVG}</div>
<div class="key">{KEY}<span class="note">Lots A &amp; B warm up at A or B; Lot C and the lane behind the school warm up at C.</span></div>
</div></body></html>'''
os.makedirs(OUT, exist_ok=True); hp = os.path.join(OUT, 'band_map.html'); open(hp, 'w').write(HTML)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1056, 'height': 816}, device_scale_factor=2.5)
    pg.goto('file://' + os.path.abspath(hp)); pg.wait_for_timeout(500)
    pg.pdf(path=os.path.join(OUT, 'band_map.pdf'), width='11in', height='8.5in', print_background=True, prefer_css_page_size=True)
    pg.locator('.page').screenshot(path=os.path.join(OUT, 'band_map.png')); b.close()
print('wrote', os.path.join(OUT, 'band_map.pdf'))
