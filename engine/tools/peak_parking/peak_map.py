"""Peak-state truck parking plan: every band's equipment vehicles drawn in its lane on the painted lot lines.
   python3 tools/peak_parking/peak_map.py <event_dir> <plan.json> [out_dir]
plan.json: {"_title", "rotation": schedule_rotation_X.csv or null, "lanes": {"A1": [front band, back band], ...}, "behind": [...]}
(best_plan.py writes these). Lane geometry: lanes.py. Vehicle lengths and drive times: bands.py.
Also writes the printouts (Oct 29): lot_maps_print.pdf (one page per truck lot, for the parking crew) and
director_checkin_schedule.pdf (every school in check-in order). The event's copies live in <event_dir>/printouts/."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lanes import lot_a, lot_b, lot_c, behind_school
from bands import load, items, run, need, tag, LEN, GAP, UNKNOWN
from best_plan import split2
from maplib import Map, LANE, BUS, PULL_AB, PULL_C, SITE
from bays import bays as all_bays, band_bays, bay_label
PB = all_bays(); VEH = {}   # school -> its drawn vehicles [{c, h, len}] (to name the bays it's in)

EV, PLAN = sys.argv[1], sys.argv[2]; OUT = sys.argv[3] if len(sys.argv) > 3 else EV
P = json.load(open(PLAN)); STEM = os.path.splitext(os.path.basename(PLAN))[0]
B = load(EV, P.get('rotation'))
COL = {'finalist': '#1d5fd0', 'bubble': '#d98a00', 'other': '#6b6b6b'}
# NEUTRAL=1: the crew printouts. They never show who we think will make finals (Jarrett, Nov 2): one colour, no #rank.
NEUTRAL = bool(os.environ.get('NEUTRAL'))
if NEUTRAL: COL = {k: '#4a5d78' for k in COL}; tag = lambda b: b['short']
LA, LB = lot_a(), lot_b(); LC, C_ANG, C_STALL, C_TRUCK, C_USABLE = lot_c(); LS = behind_school()
LANES = {L.id: L for L in LA + LB + LC}
placed = [s for v in P['lanes'].values() for s in v] + [c['band'] for c in P.get('lotC', [])] + P.get('behind', [])
assert sorted(placed) == sorted(B), (set(B) - set(placed), [s for s in placed if placed.count(s) > 1])
report = []

def veh_rect(f, t, l):
    (x, y), u, L, half = f; n = (-u[1], u[0])
    pt = lambda tt, ss: (x + u[0] * tt + n[0] * ss, y + u[1] * tt + n[1] * ss)
    return [pt(t, -half), pt(t + l, -half), pt(t + l, half), pt(t, half)]
def mid_of(f, t): (x, y), u, L, half = f; return (x + u[0] * t, y + u[1] * t)

def draw_lane(M, L, bands):
    M.add(f'<polygon points="{M.pts(L.poly)}" class="lanebox"/>')
    lens = [f[2] for f in L.files]
    # what goes in each file: [(band, kind, len)]
    if len(L.files) == 1: files = [[(b, k, l) for b in bands for k, l in items(B[b])]]
    elif len(bands) == 1:
        fs = [[], []]
        for k, l in sorted(items(B[bands[0]]), key=lambda t: -t[1]):
            j = min((0, 1), key=lambda j: run([(0, x[2]) for x in fs[j]] + [(0, l)]) - lens[j]); fs[j].append((bands[0], k, l))
        files = fs
    else:
        order = sorted(range(2), key=lambda j: -lens[j]); bb = sorted(bands, key=lambda s: -need(B[s]))
        files = [[], []]
        for j, s in zip(order, bb): files[j] = [(s, k, l) for k, l in items(B[s])]
    over = 0; starts = {}
    spread = 0      # shared single-file lane listed in plan 'spread': split the free room so each band has the same room behind it
    if len(L.files) == 1 and len(bands) == 2 and L.id in P.get('spread', []):
        spread = max(0, (lens[0] - 2 - run([(0, x[2]) for x in files[0]])) / 2)
    for f, fl in zip(L.files, files):
        t = 2; prev = None
        for s, k, l in fl:
            if prev is not None:
                t += GAP + (spread if s != prev else 0)
                # the second school starts at the back bay (the middle of the lane) when it fits there, as day_sim (bays, Nov 2)
                if s != prev and len(L.files) == 1 and t <= f[2] / 2 + 1 and f[2] / 2 + 1 + need(B[s]) <= f[2] - 1: t = f[2] / 2 + 1
            starts.setdefault(s, []).append((f, t)); prev = s
            VEH.setdefault(s, []).append(dict(c=mid_of(f, t + l / 2), h=math.atan2(f[1][1], f[1][0]), len=l))
            red = ' style="stroke:#d11;stroke-width:2.2;stroke-dasharray:3 2"' if t + l > f[2] else ''
            M.add(f'<polygon points="{M.pts(veh_rect(f, t, l))}" class="veh{" unk" if k == "?" else ""}" fill="{COL[B[s]["tier"]]}"{red}/>')
            if k != '?' and l >= 30 and L.kind == 'angled': c = M.p(*mid_of(f, t + l / 2)); M.add(f'<text x="{c[0]:.0f}" y="{c[1] + 3.5:.0f}" class="vk">{k}</text>')
            t += l
        over = max(over, t - f[2])
    need_ = sum(run([(0, x[2]) for x in fl]) for fl in files if fl)           # single file: includes the gap between bands
    report.append((L.id, bands, int(need_), int(sum(lens)), int(max(0, over))))
    return files, starts

# ------------------------------------------------------------- Lots A and B
M = Map(18, 420, 352, 22, 3.0)
M.add(f'<polygon points="{M.pts(PULL_AB)}" fill="{BUS}" fill-opacity="0.22" stroke="{BUS}" stroke-width="1.6"/>')
x, y = M.p(194, 175); M.add(f'<text x="{x:.0f}" y="{y + 4:.0f}" class="inl" text-anchor="middle">BUS DROP-OFF</text>')
for L in LA + LB:
    bands = P['lanes'].get(L.id, [])
    files, starts = draw_lane(M, L, bands)
    f = L.files[0]; (x0, y0), u, ln, half = f
    for s in bands:                       # band name on the lane, over its first vehicle
        t = starts[s][0][1]; tot = need(B[s]); m = t + tot / 2
        if abs(m - ln / 2) < 25 and t < ln / 2: m = (t + ln / 2) / 2   # would sit on the back bay's label (a full lane, Henry County Nov 5): centre it in the front bay
        c = M.p(*mid_of(f, m))
        M.add(f'<text x="{c[0]:.0f}" y="{c[1] + 2.6:.0f}" class="bln" text-anchor="middle">{tag(B[s])}{" (est.)" if B[s]["veh"] is None else ""}</text>')
    used = (sum(need(B[s]) for s in bands) + GAP * max(0, len(bands) - 1)) if bands else 0
    back = M.p(*mid_of(f, ln)); front = M.p(x0, y0)
    if used > ln: M.add(f'<text x="{back[0] - 4:.0f}" y="{back[1] + 4:.0f}" class="over" text-anchor="end">+{int(used - ln)} ft</text>')
    elif L.id in P.get('spread', []) and len(bands) == 2:
        M.add(f'<text x="{back[0] - 4:.0f}" y="{back[1] + 4:.0f}" class="spare" text-anchor="end">{int((ln - 2 - used) / 2)} ft behind each</text>')
    else: M.add(f'<text x="{back[0] - 4:.0f}" y="{back[1] + 4:.0f}" class="spare" text-anchor="end">{int(ln - used)} ft free</text>')
for t, (x0, y0) in (('LOT A', (198, 343)), ('LOT B', (198, 30))): x, y = M.p(x0, y0); M.add(f'<text x="{x:.0f}" y="{y:.0f}" class="lot" text-anchor="middle">{t}</text>')
x, y = M.p(330, 346); M.add(f'<text x="{x:.0f}" y="{y:.0f}" class="sm">front (east) ›</text>')
# the bays (Nov 2): every lane is two bays, A1 = the top lane's front (right) half, A2 its back (left) half; names at each bay's
# front end, a dashed line where the back bay starts
for x in PB:
    if x['lot'] not in 'AB': continue
    fx_, fy_ = x['front']; u = x['u']
    if x['part'] == 'back': a, b2 = x['pts'][1], x['pts'][2]; M.add(f'<polyline points="{M.pts([a, b2])}" fill="none" stroke="#111" stroke-width="1.1" stroke-dasharray="3 2"/>')
    c = M.p(fx_ + u[0] * 3, fy_ + u[1] * 3); M.add(f'<text x="{c[0]:.0f}" y="{c[1] + 3:.0f}" class="ln" text-anchor="end">{x["id"]}</text>')
SVG_AB = M.svg()

# ------------------------------------------------------------- Lot C
from shapely.geometry import Polygon as _Poly
STACK = 20
C = Map(1268, 1478, 178, -198, 4.0)
_w0, _w1 = C_USABLE[1], C_USABLE[2]; _dx, _dy = _w1[0] - _w0[0], _w1[1] - _w0[1]; _ln = (_dx * _dx + _dy * _dy) ** 0.5; _nx, _ny = _dy / _ln, -_dx / _ln   # normal pointing west
DROP = [_w0, _w1, (_w1[0] + _nx * 12, _w1[1] + _ny * 12), (_w0[0] + _nx * 12, _w0[1] + _ny * 12)]
C.add(f'<polygon points="{C.pts(DROP)}" fill="{BUS}" fill-opacity="0.22" stroke="{BUS}" stroke-width="1.6"/>')
_m = C.p((_w0[0] + _w1[0]) / 2 + _nx * 6, (_w0[1] + _w1[1]) / 2 + _ny * 6); _a = -math.degrees(math.atan2(_dy, _dx))
C.add(f'<text x="{_m[0]:.0f}" y="{_m[1] + 2:.0f}" class="inl" text-anchor="middle" transform="rotate({_a + 180:.1f} {_m[0]:.0f} {_m[1]:.0f})">BUS DROP-OFF</text>')
C.add(f'<polyline points="{C.pts([_w0, _w1])}" fill="none" stroke="#111" stroke-width="2.2" stroke-dasharray="6 4"/>')   # trucks pull up to this line
clear = _Poly(C_USABLE).difference(_Poly(C_TRUCK))
for g in getattr(clear, 'geoms', [clear]):
    if g.area > 50: C.add(f'<polygon points="{C.pts(list(g.exterior.coords))}" fill="{BUS}" fill-opacity="0.16" stroke="{BUS}" stroke-width="1" stroke-dasharray="4 3"/>')
S_BY = {L.id: L for L in LC}
for L in LC:
    C.add(f'<polygon points="{C.pts(L.poly)}" class="lanebox"/>')
    (fx, fy), u, ln, half = L.files[0]; c = C.p(fx - u[0] * 5, fy - u[1] * 5)   # number at the front (west end, at the bus line)
    C.add(f'<text x="{c[0]:.0f}" y="{c[1] + 2.5:.0f}" class="ln" text-anchor="end" style="font-size:6.5px">C{L.num}</text>')
used = set()
for a in P.get('lotC', []):
    b = B[a['band']]; strips = [S_BY[i] for i in a['stalls']]; used |= set(a['stalls'])
    # vehicles in each strip from the front with STACK ft between; files list kinds; unknown bands one block
    kinds = a['files'] if b['veh'] is not None else [['?']]
    worst = 0
    for S_, ks in zip(strips, kinds):
        f = S_.files[0]; t = 2
        for k in ks:
            l = LEN.get(k, UNKNOWN); red = ' style="stroke:#d11;stroke-width:2.2;stroke-dasharray:3 2"' if t + l > f[2] else ''
            C.add(f'<polygon points="{C.pts(veh_rect(f, t, l))}" class="veh{" unk" if k == "?" else ""}" fill="{COL[b["tier"]]}"{red}/>')
            VEH.setdefault(a['band'], []).append(dict(c=mid_of(f, t + l / 2), h=math.atan2(f[1][1], f[1][0]), len=l))
            if k != '?': p = C.p(*mid_of(f, t + l / 2)); C.add(f'<text x="{p[0]:.0f}" y="{p[1] + 3:.0f}" class="vk">{k}</text>')
            worst = max(worst, t + l - f[2]); t += l + STACK
    nd = max(sum(LEN.get(k, UNKNOWN) for k in ks) + STACK * (len(ks) - 1) for ks in kinds)
    lab = '–'.join(str(S_BY[i].num) for i in (a['stalls'][0], a['stalls'][-1])) if len(a['stalls']) > 1 else str(S_BY[a['stalls'][0]].num)
    f0 = strips[0].files[0]; ks0 = kinds[0]; t_end = 2 + sum(LEN.get(k, UNKNOWN) for k in ks0) + STACK * (len(ks0) - 1)
    p = C.p(*mid_of(f0, t_end + 4)); ang = -math.degrees(math.atan2(f0[1][1], f0[1][0]))
    if f0[2] - t_end < 40: p = C.p(*mid_of(f0, f0[2] + 4))      # no room left in the stall: label just past its back end
    C.add(f'<text x="{p[0]:.0f}" y="{p[1] + 2.2:.0f}" class="cl" transform="rotate({ang:.1f} {p[0]:.0f} {p[1]:.0f})">{tag(b)}{" (est.)" if b["veh"] is None else ""}</text>')
    report.append(('C ' + lab, [a['band']], int(nd), int(min(S_.files[0][2] for S_ in strips)), int(max(0, worst))))
SPARE_C = [L.num for L in LC if L.id not in used]
x, y = C.p(1300, 150); C.add(f'<text x="{x:.0f}" y="{y:.0f}" class="lot">LOT C</text>')
x, y = C.p(1438, 30); C.add(f'<text x="{x:.0f}" y="{y:.0f}" class="sm" transform="rotate(-75 {x:.0f} {y:.0f})">truck lane: keep clear ↓</text>')
x, y = C.p(1474, -194); C.add(f'<text x="{x:.0f}" y="{y:.0f}" class="sm" text-anchor="end">bays C1–C12 = your Bus Lanes 1–12 (C1 = north)</text>')
SVG_C = C.svg()

# ------------------------------------------------------------- lane behind the school
S = Map(990, 1430, -135, -265, 3.0)
S.add(f'<polygon points="{S.pts(LS.poly)}" class="lanebox"/>')
cl = LS.files[0][1]; cum = [0]
for a, b in zip(cl, cl[1:]): cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
def at(d):
    for k in range(len(cl) - 1):
        if d <= cum[k + 1] or k == len(cl) - 2:
            a, b = cl[k], cl[k + 1]; seg = cum[k + 1] - cum[k]; f = (d - cum[k]) / seg; ux, uy = (b[0] - a[0]) / seg, (b[1] - a[1]) / seg
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), (-uy, ux)
def seg(d0, d1, half=4.6):
    pts = [at(d0 + (d1 - d0) * j / 8) for j in range(9)]
    return [(p[0] + n[0] * half, p[1] + n[1] * half) for p, n in pts] + [(p[0] - n[0] * half, p[1] - n[1] * half) for p, n in pts[::-1]]
d = 4
for s in P.get('behind', []):
    d0 = d
    for k, l in items(B[s]):
        S.add(f'<polygon points="{S.pts(seg(d, d + l))}" class="veh" fill="{COL[B[s]["tier"]]}"/>')
        (cx, cy), _ = at(d + l / 2); c = S.p(cx, cy); S.add(f'<text x="{c[0]:.0f}" y="{c[1] + 3.5:.0f}" class="vk">{k}</text>'); d += l + GAP
    (cx, cy), _ = at((d0 + d) / 2); c = S.p(cx, cy); S.add(f'<text x="{c[0]:.0f}" y="{c[1] - 11:.0f}" class="bl" text-anchor="middle">{tag(B[s])}</text>')
    report.append(('Behind school', [s], int(d - GAP - d0), int(cum[-1]), 0))
x, y = S.p(1000, -150); S.add(f'<text x="{x:.0f}" y="{y:.0f}" class="lot" style="font-size:10px">LANE BEHIND THE SCHOOL · BAY L1</text>')
x, y = S.p(1395, -259); S.add(f'<text x="{x:.0f}" y="{y:.0f}" class="sm" text-anchor="end">enter at Gate D (east end), like Lakota West on Oct 24</text>')
SVG_S = S.svg()

# ------------------------------------------------------------- page
import re as _re2
def table(prefixes):
    rows = ''
    LB_ = {}   # lane id -> its bays ('A6' -> 'A1–A2'), Lot C 'C 3–1' -> 'C1–C3' (Nov 2: the sheet speaks bays)
    for x in PB: LB_.setdefault(x['lane'], []).append(x['id'])
    def bayname(lid):
        if lid in LB_: return '–'.join(LB_[lid])
        n = sorted(int(v) for v in lid[2:].split('–')) if lid.startswith('C ') else None
        return (f'C{n[0]}' if len(n) == 1 else f'C{n[0]}–C{n[-1]}') if n else 'L1 (behind school)' if lid.startswith('Behind') else lid
    for lid, bands, nd, have, ov in sorted(report, key=lambda r: (r[0][:1], int(_re2.findall(r'\d+', bayname(r[0]))[0]) if _re2.findall(r'\d+', bayname(r[0])) else 0)):
        if not ((lid[:1] in prefixes and lid[1:].replace(' ', '').replace('–', '').isdigit()) or (lid.startswith('Behind') and 'Behind' in prefixes)): continue
        bad = ov > 0; free = have - nd
        names = ' + '.join(tag(B[s]) + (' (est.)' if B[s]['veh'] is None else '') for s in bands) or '<span style="color:#999">empty</span>'
        rows += f'<tr class="{"bad" if bad else ""}"><td style="white-space:nowrap">{bayname(lid)}</td><td>{names}</td><td style="white-space:nowrap">{nd}/{have} · {("+" + str(ov) + " over") if bad else str(free) + " free"}</td></tr>'
    if 'C' in prefixes and SPARE_C: rows += f'<tr><td>{", ".join("C" + str(n) for n in sorted(SPARE_C))}</td><td colspan="2" style="color:#1a7a3a">spare bays</td></tr>'
    return '<table><tr><th>Bays</th><th>Bands (front first)</th><th>Need/have ft</th></tr>' + rows + '</table>'
shared = sum(len(v) == 2 for v in P['lanes'].values()); nover = sum(r[4] > 0 for r in report)
inC = sorted((s for s, b in B.items() if b['area'] == 'C' and s not in P.get('behind', [])), key=lambda s: B[s]['rank'] or 99)
summary = (f"{'Warm-ups rotated (cycle starts at C).' if P.get('rotation') else 'Published warm-up letters.'} "
           f"Warm-up C bands: {', '.join(inC)}. Shared lanes: {shared}. Lanes over: {nover}. Hart County behind the school.")
HTML = f"""<!doctype html><html><head><meta charset="utf-8"><title>Peak Truck Parking Plan</title><style>
@page {{ size: 11in 8.5in; margin: 0.28in; }}
* {{ box-sizing: border-box; }} body {{ margin: 0; font-family: "Helvetica Neue", Arial, sans-serif; color: #1a1a1a; }}
.page {{ width: 10.44in; height: 7.94in; display: grid; grid-template-columns: 6.2in 1fr; grid-template-rows: auto auto 1fr; gap: 0.05in 0.18in; }}
h1 {{ font-size: 15pt; margin: 0; grid-column: 1 / 3; }} h1 small {{ font-weight: 400; color: #555; font-size: 9.5pt; margin-left: 8px; }}
.sum {{ grid-column: 1 / 3; font-size: 8.4pt; color: #333; }}
.col svg {{ width: 100%; height: auto; display: block; border: 1px solid #aaa; }} .cmap svg {{ width: auto; height: 3.7in; }}
.side {{ font-size: 7.8pt; line-height: 1.25; margin-top: 4px; }}
table {{ border-collapse: collapse; font-size: 7.4pt; width: 100%; margin-top: 3px; }} td, th {{ border-bottom: 1px solid #ddd; padding: 1.2px 4px; text-align: left; vertical-align: top; }}
th {{ font-size: 7pt; color: #555; }} tr.bad td {{ color: #b00; font-weight: 700; }}
.key span {{ display: inline-flex; align-items: center; gap: 4px; margin-right: 10px; }} .sw {{ width: 18px; height: 9px; display: inline-block; }}
svg text {{ font-family: "Helvetica Neue", Arial, sans-serif; }}
.lanebox {{ fill: rgba(255,255,255,.5); stroke: {LANE}; stroke-width: 1.3; }}
.veh {{ fill-opacity: 0.88; stroke: white; stroke-width: 0.9; }} .unk {{ fill-opacity: 0.35; stroke-dasharray: 3 2; stroke: #222; }}
.vk {{ font-size: 6.5px; font-weight: 800; fill: white; text-anchor: middle; }}
.bl {{ font-size: 8px; font-weight: 800; fill: #111; paint-order: stroke; stroke: white; stroke-width: 2.6px; }}
.bln {{ font-size: 7.2px; font-weight: 800; fill: white; paint-order: stroke; stroke: #111; stroke-width: 2.2px; }}
.cl {{ font-size: 6.2px; font-weight: 800; fill: #111; paint-order: stroke; stroke: white; stroke-width: 2px; }}
.ln {{ font-size: 7.5px; font-weight: 800; fill: {LANE}; paint-order: stroke; stroke: white; stroke-width: 2px; }}
.over {{ font-size: 8.5px; font-weight: 800; fill: #c00; paint-order: stroke; stroke: white; stroke-width: 2.6px; }}
.spare {{ font-size: 7px; font-weight: 700; fill: #1a7a3a; paint-order: stroke; stroke: white; stroke-width: 2.4px; }}
.lot {{ font-size: 13px; font-weight: 800; fill: {LANE}; paint-order: stroke; stroke: white; stroke-width: 3px; letter-spacing: 1px; }}
.inl {{ font-size: 6px; font-weight: 800; fill: #7a3f00; paint-order: stroke; stroke: white; stroke-width: 2px; }}
.sm {{ font-size: 6.5px; font-weight: 700; fill: #333; paint-order: stroke; stroke: white; stroke-width: 2px; }}
</style></head><body><div class="page">
<h1>Peak truck parking plan <small>AA Championships, Nov 7 · all 26 bands on site, about 2:10–4:30 PM · {P.get('_title', '')}</small></h1>
<div class="sum">{summary}</div>
<div class="col">{SVG_AB}
<div class="side key"><span><i class="sw" style="background:{COL['finalist']}"></i>Likely finalist (#rank)</span><span><i class="sw" style="background:{COL['bubble']}"></i>Bubble (#11–13)</span><span><i class="sw" style="background:{COL['other']}"></i>Other</span><span><i class="sw" style="background:{COL['other']};opacity:.4;outline:1px dashed #222"></i>Not reported: assumed {UNKNOWN} ft</span><br>
Lanes follow the painted stall rows and drive aisles; front at the east end; B1–B5 run 5 stalls further east. Each block is one vehicle: box truck {LEN['B']} ft, pickup + trailer {LEN['T']}, semi {LEN['S']}, converted bus {LEN['C']}, parent car {LEN['P']}; single file, {GAP} ft apart. In Lot C: B box, T trailer, S semi, C conv. bus, P car.</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:0 10px;align-items:start">{table(('A',))}{table(('B',))}</div></div>
<div class="col"><div class="cmap">{SVG_C}</div><div style="margin-top:4px">{SVG_S}</div>
<div class="side">Lot C: trucks come down the east side to the farthest free stall, turn in and pull up to the dashed bus line ({STACK} ft between stacked trucks); they leave forward into the bus lane toward Gate D. Stalls fill south to north in arrival order. Bands with several longer trucks get them side by side.</div>{table(('C', 'Behind'))}</div>
</div></body></html>"""
os.makedirs(OUT, exist_ok=True); hp = os.path.join(OUT, STEM + '.html'); open(hp, 'w').write(HTML)
from playwright.sync_api import sync_playwright
if not NEUTRAL:
  with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1056, 'height': 816}, device_scale_factor=3)
    pg.goto('file://' + os.path.abspath(hp)); pg.wait_for_timeout(400)
    pg.pdf(path=os.path.join(OUT, STEM + '.pdf'), width='11in', height='8.5in', print_background=True, prefer_css_page_size=True)
    pg.locator('.page').screenshot(path=os.path.join(OUT, STEM + '.png')); b.close()
if not NEUTRAL: print('crew printouts: run again with NEUTRAL=1 (no finalist guesses on them)'); sys.exit(0)
for r in report: print(r[0], ' + '.join(r[1]), r[2], '/', r[3], ('OVER %d' % r[4]) if r[4] else '')

# ------------------------------------------------------------- printouts (Jarrett, Oct 29)
# 1) one page per truck lot for the parking crew who cover it, so they don't have to check a phone for every truck;
# 2) the director check-in logistics schedule (every school, in check-in order).
import csv as _csv, re as _re
SCHED = {r['short']: r for r in _csv.DictReader(open(os.path.join(EV, 'schedule.csv')))}
BUSES = {r['short']: r['passenger_buses'] for r in _csv.DictReader(open(os.path.join(EV, 'vehicles.csv')))}
def hm(m): h, mi = divmod(int(round(m)), 60); return f"{(h - 1) % 12 + 1}:{mi:02d} {'AM' if h < 12 else 'PM'}"
def mins(s): m = _re.match(r'(\d+):(\d+)\s*([AP])M', s.strip().upper()); return (int(m[1]) % 12 + (12 if m[3] == 'P' else 0)) * 60 + int(m[2])
VNAME = {'B': ('box truck', 'box trucks'), 'T': ('trailer', 'trailers'), 'S': ('semi', 'semis'), 'C': ('converted bus', 'converted buses'), 'P': ('parent car', 'parent cars')}
def vehicles(s):
    v = B[s]['veh']
    if v is None: return '<i>not reported</i>'
    return ', '.join(f"{v.count(k)} {VNAME[k][0] if v.count(k) == 1 else VNAME[k][1]}" for k in 'STBCP' if v.count(k))
SPOT = {}   # school -> (lot, 'Bays A1–A2', [bay ids]): the bays its planned trucks are in (bays.py, Nov 2)
for s in B:
    ids = ['L1'] if s in P.get('behind', []) else band_bays(VEH[s])
    SPOT[s] = ({'A': 'Lot A', 'B': 'Lot B', 'C': 'Lot C', 'L': 'Behind the school'}[ids[0][0]], bay_label(ids).replace(' (lane behind the school)', ''), ids)
BKEY = lambda ids: (ids[0][0], int(ids[0][1:]))
GATE = {'Lot A': 'Gate A', 'Lot B': 'Gate A', 'Lot C': 'Gate C', 'Behind the school': 'Gate D'}
TABLE = {'Lot A': 'A/B', 'Lot B': 'A/B', 'Lot C': 'C', 'Behind the school': 'C (closest to Gate D)'}
def lane_rows(pred):
    rows = []
    # in the order they should show up at the gate (Jarrett, Nov 2: the schools due at their gate and when)
    for s in sorted((s for s in B if pred(SPOT[s])), key=lambda s: (mins(SCHED[s]['check_in']), BKEY(SPOT[s][2]))):
        r = SCHED[s]; ci = mins(r['check_in'])
        rows.append(f"<tr><td class='nw'><b>{hm(ci - 30)}</b></td><td><b>{s}</b></td><td class='nw'><b>{SPOT[s][1].replace('Bays ', '').replace('Bay ', '')}</b></td><td>{vehicles(s)}</td>"
                    f"<td class='nw'>{r['check_in']}</td><td class='nw'>{r['perform']}</td></tr>")
    return '<table class="pt"><tr><th>Trucks ~</th><th>School</th><th>Bay</th><th>Equipment vehicles</th><th>Check-in</th><th>Performs</th></tr>' + ''.join(rows) + '</table>'
PAGES = [
    ('Gate A · Truck Lots A &amp; B', 'Gate A crew, Gate A truck attendant, parking lead', SVG_AB, lambda sp: sp[0] in ('Lot A', 'Lot B'),
     'Every lane is two bays: A1 is the top lane’s right (front) half, A2 its left (back) half, A3/A4 the next lane down. Trucks come in Gate A '
     'and pull east (right) to the front of their bay; a school in a back bay (even number) stops at the dashed line. '
     'Each block is one vehicle. Buses drop students at the yellow pull-through, then go to the bus lot (Gate E).'),
    ('Gate C · Truck Lot C', 'Gate C crew, Gate C truck attendant', f'<div class="cmapp">{SVG_C}</div>', lambda sp: sp[0] == 'Lot C',
     'One bay per stall, C1 (top) to C12. Trucks come in Gate C, run down the right (east) side to their bay, turn in and pull up to the dashed bus line; no backing up. '
     'They leave forward into the bus lane toward Gate D. Buses follow the sidewalk down the left side to the drop-off, then go to the bus lot.'),
    ('Gate D · Lane behind the school', 'Gate D attendants', SVG_S, lambda sp: sp[0] == 'Behind the school',
     'Bay L1. Hart County comes in Gate D and parks in the lane behind the school (where Lakota West parked on Oct 24).'),
]
PCSS = """@page { size: 11in 8.5in; margin: 0.3in; } * { box-sizing: border-box; } body { margin: 0; font-family: "Helvetica Neue", Arial, sans-serif; color: #1a1a1a; }
.pp { width: 10.4in; height: 7.9in; page-break-after: always; display: flex; flex-direction: column; gap: 6px; overflow: hidden; }
h1 { font-size: 20pt; margin: 0; } h1 small { font-size: 10pt; font-weight: 400; color: #555; margin-left: 10px; }
.note { font-size: 9.5pt; margin: 0; } .body { display: flex; gap: 12px; flex: 1; min-height: 0; } .body.stack { flex-direction: column; }
.pmap svg { width: 100%; height: auto; border: 1px solid #999; display: block; } .cmapp svg { height: 6.6in; width: auto; }
table.pt { border-collapse: collapse; font-size: 8.6pt; width: 100%; } .nw { white-space: nowrap; } table.pt td, table.pt th { border-bottom: 1px solid #ccc; padding: 2px 4px; text-align: left; vertical-align: top; }
table.pt th { font-size: 8.5pt; color: #555; } table.pt tr:nth-child(even) td { background: #f4f6f8; }
.foot { font-size: 8.5pt; color: #444; margin-top: auto; } .wr { width: 1in; }
"""
def lot_page(title, who, svg, pred, note):
    stack = 'behind' in title; w = '' if stack else ('flex:none;width:5.7in' if 'A &amp; B' in title else 'flex:none')
    return (f'<div class="pp"><h1>{title} <small>AA Championships · Sat Nov 7 · for {who}</small></h1><p class="note">{note}</p>'
            f'<div class="body{" stack" if stack else ""}"><div class="pmap" style="{w}">{svg}</div><div style="flex:1">{lane_rows(pred)}'
            f'<p class="foot">Times are the plan: trucks usually arrive about 30 minutes before check-in. Pick the school in the parking app (Trucks in): it suggests '
            f'their bays (another open one if theirs is taken). If they take other bays, tap those so everyone sees where they are.</p></div></div></div>')
# Gate E (bus lot): every school's buses in the order they should arrive, from the day simulation (no leave times: those would
# hint at who we think makes finals)
os.environ['AA_EVENT'], os.environ['AA_PLAN'], os.environ['AA_NO_FINALISTS'] = EV, PLAN, '1'
sys.path.insert(0, os.path.join(HERE, '..', 'day_sim')); import day_sim as _DS
_bus = {}
for v in _DS.V:
    if v['kind'] == 'BUS': _bus.setdefault(v['band'], []).append(v)
def bus_page():
    rows = []
    for s in sorted(_bus, key=lambda s: min(v['park'][0] for v in _bus[s])):
        vs = _bus[s]; est = vs[0]['est']; drop = 'Lot B pull-through' if B[s]['area'] in 'AB' else 'Lot C drop-off lane'
        t0, t1 = min(v['t_drop'] for v in vs), min(v['park'][0] for v in vs)
        rows.append(f"<tr><td class='nw'><b>{hm(t1 - 2)}</b></td><td><b>{s}</b></td><td>{len(vs)}{' (est.)' if est else ''}</td><td>{drop}</td><td class='nw'>{hm(t0)}</td></tr>")
    return (f'<div class="pp"><h1>Gate E · Bus lot <small>AA Championships · Sat Nov 7 · for the bus lot manager and the shuttle driver</small></h1>'
            f'<p class="note">Buses drop their students first (at the school’s lot), then come down Gebhart Church Rd and in at Gate E. In order of arrival; '
            f'a school’s buses come a minute or so apart. Every bus driver gets a wristband (the shuttle driver has them). (est.) = not reported, we assume 2.</p>'
            f'<table class="pt"><tr><th>At Gate E ~</th><th>School</th><th>Buses</th><th>Drops students at</th><th>Drop ~</th></tr>{"".join(rows)}</table>'
            f'<p class="foot">Times are the plan: buses arrive about 7 minutes after the school’s trucks. Up to about 47 buses are in the lot at once (52 bays).</p></div>')
PRINT = f'<!doctype html><html><head><meta charset="utf-8"><title>Truck lot maps</title><style>{PCSS}</style>' + \
        '<style>' + HTML[HTML.index('svg text'):HTML.index('</style>')] + '</style></head><body>' + ''.join(lot_page(*p) for p in PAGES) + bus_page() + '</body></html>'
# director check-in: every school in check-in order
drows = []
for s in sorted(B, key=lambda s: mins(SCHED[s]['check_in'])):
    r = SCHED[s]; lot, lane, _ids = SPOT[s]; ci = mins(r['check_in'])
    drows.append(f"<tr><td>{r['check_in']}</td><td><b>{s}</b></td><td>{TABLE[lot]}</td><td>{hm(ci - 30)}</td><td>{GATE[lot]}</td><td>{lot}{' · Bay L1' if lot.startswith('Behind') else ' · ' + lane}</td>"
                 f"<td>{vehicles(s)}</td><td>{BUSES.get(s) or '?'}</td><td>{r['warm_up']} · {r['warm_up_area']}</td><td>{r['perform']}</td></tr>")
DIR = (f'<!doctype html><html><head><meta charset="utf-8"><title>Director check-in schedule</title><style>{PCSS} table.pt {{ font-size: 8.6pt; }} table.pt td {{ padding: 2.2px 4px; }}</style></head><body>'
       f'<div class="pp"><h1>Director check-in: logistics schedule <small>AA Championships · Sat Nov 7 · in check-in order</small></h1>'
       f'<p class="note">Table: which director check-in table the school comes to. Trucks ~ is when its trucks should arrive (30 min before check-in). '
       f'Wristbands: one for each of the school’s directors and staff (bus drivers get theirs from the shuttle driver).</p>'
       f'<table class="pt"><tr><th>Check-in</th><th>School</th><th>Table</th><th>Trucks ~</th><th>Gate</th><th>Parks</th><th>Equipment vehicles</th><th>Buses</th><th>Warm-up</th><th>Performs</th></tr>{"".join(drows)}</table>'
       f'<p class="foot">From the locked parking plan. Trucks can end up in other bays on the day; the parking app shows where they actually are.</p></div></body></html>')
# 3) "Where everyone is parked" (Jarrett, Nov 6): one clean page for director check-in and the band guides, made to print in BLACK AND
# WHITE (he asked for it this time; color stays the default): the same lot drawings with the photo washed out, white vehicles with
# black outlines, black names, no "ft free" notes, and every school in A to Z order with its bay, gate and check-in table.
BWCSS = f"""@page {{ size: 11in 8.5in; margin: 0.3in; }} * {{ box-sizing: border-box; }} body {{ margin: 0; font-family: "Helvetica Neue", Arial, sans-serif; color: #000; }}
.pp {{ width: 10.4in; height: 7.9in; display: flex; flex-direction: column; gap: 6px; overflow: hidden; }}
h1 {{ font-size: 22pt; margin: 0; }} h1 small {{ font-size: 10pt; font-weight: 400; margin-left: 10px; }} .note {{ font-size: 9pt; margin: 0; }}
.top {{ display: flex; gap: 10px; justify-content: space-between; align-items: flex-start; }} .top svg {{ height: 5.05in; width: auto; display: block; border: 1.2px solid #000; }}
.bottom {{ display: flex; gap: 12px; align-items: flex-start; }} .lane svg {{ width: 3.55in; height: auto; display: block; border: 1.2px solid #000; }}
.az {{ flex: 1; display: grid; grid-auto-flow: column; grid-template-rows: repeat(7, auto); column-gap: 14px; font-size: 8.6pt; }}
.az div {{ display: flex; justify-content: space-between; gap: 6px; border-bottom: .7px solid #000; padding: 1.5px 0; white-space: nowrap; }} .az b.bay {{ font-weight: 800; }}
.key {{ font-size: 8.2pt; margin: 3px 0 0; }} .foot {{ font-size: 7.6pt; margin: 2px 0 0; }}
svg text {{ font-family: "Helvetica Neue", Arial, sans-serif; }}
svg image {{ opacity: .22; filter: grayscale(1) contrast(.7) brightness(1.2); }}
.lanebox {{ fill: none; stroke: #000; stroke-width: 1.3; }}
.veh {{ fill: #fff !important; fill-opacity: 1; stroke: #000; stroke-width: .9; }} .unk {{ stroke-dasharray: 3 2; }}
.vk {{ font-size: 6px; font-weight: 800; fill: #000; text-anchor: middle; }}
.bln, .bl, .cl {{ fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 2.6px; font-weight: 800; }} .bln {{ font-size: 8px; }} .bl {{ font-size: 12px; }} .cl {{ font-size: 7.4px; stroke-width: 2.2px; }}
.ln {{ font-size: 7.5px; font-weight: 800; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 2px; }}
.spare, .over {{ display: none; }} .lot {{ font-size: 13px; font-weight: 800; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 3px; letter-spacing: 1px; }}
.inl {{ font-size: 6px; font-weight: 800; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 2px; }} .sm {{ font-size: 6.5px; font-weight: 700; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 2px; }}
polygon[fill="{BUS}"] {{ fill: #fff; fill-opacity: 1; stroke: #000; stroke-dasharray: 4 3; }}"""
_az = ''.join(f"<div><span>{s}{' (est.)' if B[s]['veh'] is None else ''}</span><b class='bay'>{SPOT[s][1].replace('Bays ', '').replace('Bay ', '')}</b></div>" for s in sorted(B))
# Nov 6 (Jarrett): "scale it down a bit and still show an outline of the school": one campus map, both truck lots, the lane behind
# the school and the school between them, every school's name in its bays (squeezed to fit), bay numbers at the bay ends.
# The school outline is traced by hand from the aerial (site feet), simplified: it's for "where is that, roughly", not for scale.
SCHOOL = [(520, 50), (560, 75), (635, 108), (660, 145), (775, 208), (800, 200), (805, 225), (880, 262), (890, 250), (935, 235), (955, 255),
          (980, 260), (1020, 225), (1045, 210), (1120, 165), (1180, 150), (1225, 125), (1230, 105), (1190, 45), (1170, 20), (1140, 30), (1140, -110),
          (1120, -125), (1015, -112), (1010, -92), (970, -95), (930, -90), (850, -60), (835, -60), (830, -120), (790, -125), (780, -180), (615, -180),
          (605, -150), (610, -35), (580, -30), (570, -10), (540, 20)]
W = Map(68, 1508, 386, -254, 1.3)
from maplib import mid, G
from bays import bays as _bays
_PB = {x['id']: x for x in _bays()}
def _wt(x, y, t, cls, anchor='middle', rot=None, fit=None, fs=None):
    X, Y = W.p(x, y); r = f' transform="rotate({rot:.1f} {X:.1f} {Y:.1f})"' if rot else ''
    tl = f' textLength="{fit:.0f}" lengthAdjust="spacingAndGlyphs"' if fit and fs and len(t) * fs * 0.6 > fit else ''
    W.add(f'<text x="{X:.1f}" y="{Y:.1f}" class="{cls}" text-anchor="{anchor}" dominant-baseline="central"{r}{tl}>{t}</text>')
W.add(f'<polygon points="{W.pts(SCHOOL)}" class="wschool"/>'); _wt(880, 75, 'MIAMISBURG HIGH SCHOOL', 'wschl')
_wt(785, -150, 'band room ▸ volunteer check-in', 'wsm', anchor='end')
for k, pts in SITE['layers']['warmups'].items():
    W.add(f'<polygon points="{W.pts(pts)}" class="wwu"/>'); cx = sum(q[0] for q in pts) / len(pts); cy = sum(q[1] for q in pts) / len(pts); _wt(cx, cy, f'Warm-up {k}', 'wwul')
for x in _PB.values():   # every bay: outline, dashed back half, its number at the far end
    W.add(f'<polygon points="{W.pts(x["pts"])}" class="wbay"/>')
for x in _PB.values():
    if x['lot'] in 'AB':
        (fx, fy), u = x['front'], x['u']; ln = x['len']
        if x['part'] == 'front': _wt(fx - u[0] * 6, fy - u[1] * 6, x['id'], 'wid', anchor='end')
        else: _wt(fx + u[0] * (ln - 3), fy + u[1] * (ln - 3), x['id'], 'wid', anchor='start')
    elif x['lot'] == 'C':
        q = x['pts']; a = min(q, key=lambda p: p[0]); _wt(a[0] - 4, a[1], x['id'], 'wid', anchor='end')
_used = {}
for s in B:
    for i in SPOT[s][2]: _used[i] = _used.get(i, 0) + 1
for s in B:   # the school's name across its bays, along them (only its own bays when it shares one: Finneytown B11-B12 with Northwest in B12)
    ids = [i for i in SPOT[s][2] if _used[i] == 1] or SPOT[s][2]; pts = [q for i in ids for q in _PB[i]['pts']]; cx = sum(q[0] for q in pts) / len(pts); cy = sum(q[1] for q in pts) / len(pts)
    if ids[0][0] in 'AB':
        fit = sum(_PB[i]['len'] for i in ids) - (34 if len(ids) == 1 else 44); _wt(cx - (7 if _PB[ids[0]]['part'] == 'front' else -7) * (len(ids) == 1), cy, s, 'wname', fit=fit, fs=13)
    elif ids[0][0] == 'C':
        q = _PB[ids[0]]['pts']; far = max(((a, b) for a in q for b in q), key=lambda ab: math.dist(*ab)); (ax, ay), (bx, by) = sorted(far)
        ang = -math.degrees(math.atan2(by - ay, bx - ax)); fit = math.dist(*far) * 0.92 * len(ids); _wt(cx, cy, s, 'wnamec', rot=ang, fit=fit, fs=12)
    else: _wt(cx + 60, cy + 22, f'{s} (L1)', 'wname')
for g in ('Gate A', 'Gate B', 'Gate C', 'Gate D'):
    gx, gy = mid(g); W.add(f'<polyline points="{W.pts(G[g])}" class="wgate"/>')
    if g == 'Gate D': _wt(gx - 12, gy + 16, 'GATE D', 'wgl', anchor='end')
    elif g == 'Gate A': _wt(gx + 22, gy + 2, 'GATE A', 'wgl', anchor='start')
    else: _wt(gx, gy - 16, g.upper(), 'wgl')
_wt(700, 378, 'BELVO RD', 'wroad'); _wt(1497, 120, 'GEBHART CHURCH RD', 'wroad', rot=-90)
_wt(1430, -244, 'to the bus lot, Gate E ↓', 'wsm', anchor='end'); _wt(700, -244, 'stadium and field ↓', 'wsm')
for (x, y), t in (((352, 178), 'Director check-in A/B'), ((1185, 25), 'Director check-in C')):
    X, Y = W.p(x, y); W.add(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="7" class="wdot"/>'); _wt(x + 12, y, t, 'wsm', anchor='start') if x < 500 else _wt(x - 12, y - 14, t, 'wsm', anchor='end')
_wt(250, 366, 'LOT A', 'wlot'); _wt(200, 10, 'LOT B', 'wlot'); _wt(1265, 190, 'LOT C', 'wlot', anchor='end')
SVG_W = W.svg()
WCSS = """.pp .az { flex: none; font-size: 9pt; } .wmap svg { width: 100%; height: auto; display: block; border: 1.2px solid #000; } .wmap svg image { opacity: .16; filter: grayscale(1) contrast(.6) brightness(1.25); }
.wschool { fill: #dcdcdc; stroke: #000; stroke-width: 2.4; } .wschl { font-size: 26px; font-weight: 800; fill: #000; letter-spacing: 2px; }
.wbay { fill: #fff; stroke: #000; stroke-width: 1.4; } .wwu { fill: none; stroke: #000; stroke-width: 1.6; stroke-dasharray: 8 6; } .wwul { font-size: 15px; font-weight: 700; fill: #000; }
.wid { font-size: 10px; font-weight: 800; fill: #000; } .wname { font-size: 13px; font-weight: 800; fill: #000; } .wnamec { font-size: 12px; font-weight: 800; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 2.5px; }
.wgate { fill: none; stroke: #000; stroke-width: 6; } .wgl { font-size: 15px; font-weight: 900; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 4px; }
.wroad { font-size: 15px; font-weight: 800; fill: #000; letter-spacing: 3px; } .wsm { font-size: 13px; font-weight: 700; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 3px; }
.wlot { font-size: 22px; font-weight: 900; fill: #000; paint-order: stroke; stroke: #fff; stroke-width: 4px; letter-spacing: 2px; } .wdot { fill: #000; stroke: #fff; stroke-width: 2; }"""
PARKED = (f'<!doctype html><html><head><meta charset="utf-8"><title>Where everyone is parked</title><style>{BWCSS}{WCSS}</style></head><body><div class="pp">'
          f'<h1>Where everyone is parked <small>MSBA Class AA Championships · Saturday, November 7 · Miamisburg High School</small></h1>'
          f'<p class="note">Trucks and trailers park in their school’s bay. Every lane in Lots A and B is two bays: A1 is the top lane’s front (right, east) half, A2 its back half. '
          f'Buses drop students at their school’s lot, then park in the <b>bus lot at Gate E</b>.</p>'
          f'<div class="wmap">{SVG_W}</div>'
          f'<div class="az">{_az}</div>'
          f'<p class="key"><b>A and B bays:</b> in at Gate A, director check-in A/B. <b>C bays:</b> in at Gate C, director check-in C. <b>L1</b> (lane behind the school): in at Gate D, director check-in C. '
          f'(est.) = vehicles not reported yet. This is the plan; on the day a school can end up in another bay, and the parking app shows where they really are.</p>'
          f'</div></body></html>')
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1056, 'height': 816}, device_scale_factor=2)
    for name, html in (('lot_maps_print', PRINT), ('director_checkin_schedule', DIR), ('where_everyone_is_parked', PARKED)):
        hp = os.path.join(OUT, name + '.html'); open(hp, 'w').write(html); pg.goto('file://' + os.path.abspath(hp)); pg.wait_for_timeout(400)
        pg.pdf(path=os.path.join(OUT, name + '.pdf'), width='11in', height='8.5in', print_background=True, prefer_css_page_size=True)
        for i, el in enumerate(pg.locator('.pp').all()): el.screenshot(path=os.path.join(OUT, f'{name}_{i + 1}.png'))
    b.close()
print('printouts:', os.path.join(OUT, 'lot_maps_print.pdf'), os.path.join(OUT, 'director_checkin_schedule.pdf'), os.path.join(OUT, 'where_everyone_is_parked.pdf'))
