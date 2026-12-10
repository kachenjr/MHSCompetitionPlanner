"""Director logistics map: where trucks and buses enter, the truck lanes, and the bus route to the bus lot.
   python3 make_map.py [out_dir]  -> logistics_map.html / .pdf (Letter landscape) / .png
Geometry comes from pkg/base/site_oct24.json (gates, bays, warm-ups) and pkg/data/kml*.json (roads), in site feet
(x east, y north; aerial placement in pkg/base/ortho.json). No school names on purpose: it works for any event at this campus.
Set REPO=<repo root> if running from somewhere else."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maplib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

# ======================= detail map: the lots, Belvo Rd to just past Gate D
D = Map(-60, 1620, 420, -310, 2.2)
for k, col in (('A', AB), ('B', AB), ('C', CC)):
    w = WU[k]; D.add(f'<polygon points="{D.pts(w)}" fill="none" stroke="{col}" stroke-width="2.4" stroke-dasharray="8 5"/>')
    cx = sum(q[0] for q in w[:-1]) / (len(w) - 1); cy = sum(q[1] for q in w[:-1]) / (len(w) - 1)
    D.text(cx, cy - 8, f'Warm-up {k}', 'wu', fill=col, anchor='middle')
for L in LANES_AB + LANES_C: D.add(f'<polygon points="{D.pts(L)}" class="lane"/>')
for L in LANES_C:    # Lot C: front is the west end, at the pull-up line
    e = ((L[0][0] + L[1][0]) / 2, (L[0][1] + L[1][1]) / 2); w = ((L[2][0] + L[3][0]) / 2, (L[2][1] + L[3][1]) / 2)
    (ex, ey), (wx, wy) = D.p(*e), D.p(*w); ln = ((wx - ex) ** 2 + (wy - ey) ** 2) ** 0.5; ux, uy = (wx - ex) / ln, (wy - ey) / ln
    tx, ty = wx - ux * 14, wy - uy * 14; px, py = -uy, ux
    D.add(f'<path d="M{tx - ux * 7 + px * 6:.1f},{ty - uy * 7 + py * 6:.1f} L{tx:.1f},{ty:.1f} L{tx - ux * 7 - px * 6:.1f},{ty - uy * 7 - py * 6:.1f}" class="chev"/>')
for L in LANES_AB:   # chevron at the east (front) end
    (x0, y0), (x1, _), _, (_, y1) = L; x, y = D.p(x1 - 12, (y0 + y1) / 2)
    D.add(f'<path d="M{x - 7:.1f},{y - 6:.1f} L{x:.1f},{y:.1f} L{x - 7:.1f},{y + 6:.1f}" class="chev"/>')
for L in (PULL_AB, PULL_C): D.add(f'<polygon points="{D.pts(L)}" fill="{BUS}" fill-opacity="0.22" stroke="{BUS}" stroke-width="2.2"/>')
D.add(f'<polyline points="{D.pts([PULL_C[0], PULL_C[1]])}" fill="none" stroke="white" stroke-width="7"/><polyline points="{D.pts([PULL_C[0], PULL_C[1]])}" fill="none" stroke="#111" stroke-width="3.6" stroke-dasharray="10 6"/>')   # Lot C: pull up to here
D.route(BUS_AB, BUS, 'B', 5, '14 9'); D.route(BUS_C, BUS, 'B', 5, '14 9')
D.route([q for q in GEB if -310 < q[1] < -180] + [(1505, -305)], BUS, 'B', 5, '14 9')
D.route(R_AB, AB, 'AB', 7); D.route(R_AB_A, AB, 'AB', 5); D.route(R_AB_B, AB, 'AB', 5)
D.route(R_C_BUS, BUS, 'B', 5, '14 9'); D.route(R_C, CC, None, 7); D.route(R_C_TRUCK, CC, 'C', 6)
x, y = D.badge('Gate A', 'A', AB, 24); D.add(f'<text x="{x - 32:.0f}" y="{y + 10:.0f}" class="gsub" fill="{AB}" text-anchor="end">GATE A</text>')
x, y = D.badge('Gate C', 'C', CC, 24); D.add(f'<text x="{x + 32:.0f}" y="{y + 10:.0f}" class="gsub" fill="{CC}">GATE C</text>')
x, y = D.badge('Gate B', 'B', '#555', 16); D.add(f'<text x="{x + 24:.0f}" y="{y + 30:.0f}" class="gx">Gate B (exit)</text>')
x, y = D.badge('Gate D', 'D', '#555', 16); D.add(f'<text x="{x - 24:.0f}" y="{y - 14:.0f}" class="gx" text-anchor="end">Gate D (exit)</text>')
D.text(700, 405, 'BELVO RD', 'road')
D.text(1585, 10, 'GEBHART CHURCH RD', 'road', anchor='middle', rot=-86)
for t, x0, y0 in (('LOT A', 197, 343), ('LOT B', 205, 47), ('LOT C', 1425, 160)): D.text(x0, y0, t, 'lot', anchor='middle')
x, y = D.p(194, 175); D.add(f'<text x="{x:.0f}" y="{y + 5:.0f}" class="inl" text-anchor="middle">BUS DROP-OFF · one way →</text>')
(ax, ay), (bx, by) = D.p(1292, 2), D.p(1342, -166); ang = math.degrees(math.atan2(by - ay, bx - ax)); L = math.hypot(bx - ax, by - ay); nx, ny = (by - ay) / L, -(bx - ax) / L   # unit normal pointing west
cx, cy = ax + (bx - ax) * 0.36 - nx * 6, ay + (by - ay) * 0.36 - ny * 6
D.add(f'<text x="{cx:.0f}" y="{cy + 5:.0f}" class="inl" text-anchor="middle" transform="rotate({ang:.1f} {cx:.0f} {cy:.0f})">BUS DROP-OFF →</text>')
D.route([q for q in SHUTTLE if q[1] > -330], SHUT, 'S', 4.5, '3 7')
x, y = D.pin(HOSP, SHUT, 'H'); D.label(x + 18, y + 5, ['Hospitality entrance', '(shuttle stop)'], SHUT)
x, y = D.pin(WEST_RH, SHUT, 'R'); D.label(x, y + 34, ['Restrooms &amp; Hospitality', '(west entrance)'], SHUT, 'middle')
x, y = D.pin(DIR_AB, DIR, '✓', 11); D.label(x - 16, y - 30, ['Director', 'check-in'], DIR, 'end', 15)
x, y = D.pin(DIR_C, DIR, '✓', 11); D.label(x - 16, y - 8, ['Director check-in', 'Restrooms &amp; Hospitality'], DIR, 'end', 15)
x, y = D.p(905, -300); D.add(f'<text x="{x + 14:.0f}" y="{y:.0f}" class="gx" fill="{SHUT}">golf cart shuttle from bus lot ↓</text>')
D.callout(600, 255, 400, ['Pull all the way up to the', 'bus pull-through line (dashed)', 'so you have the most room', 'behind your trucks to unload.'], CC, anchor=(1338, -131), title='LOT C TRUCKS', fs=19)
D.callout(24, 420, 380, ['Trucks: pull to the east', '(front) end of your lane ›'], LANE, anchor=(296, 100))
x, y = D.p(1490, -298); D.add(f'<text x="{x:.0f}" y="{y:.0f}" class="gx" text-anchor="end" fill="#a85a00">to bus lot at Gate E ↓</text>')
D.add(f'<g transform="translate(470,{D.H - 40})"><rect x="0" y="0" width="200" height="10" fill="#222"/><rect x="100" y="0" width="100" height="10" fill="white" stroke="#222" stroke-width="2"/><text x="100" y="32" class="na">200 ft</text></g>'
      f'<g transform="translate(720,{D.H - 52})"><path d="M0,-34 L13,8 L0,0 L-13,8 z" fill="#222"/><text x="0" y="30" class="na">N</text></g>')

# ======================= overview: whole campus, the bus lot at Gate E
V = Map(-60, 1620, 420, -1345, 0.75)
V.add(f'<rect x="0" y="0" width="{V.W}" height="{V.p(0, -310)[1]:.0f}" fill="none" stroke="#111" stroke-width="7" stroke-dasharray="20 12"/>')
bl = K['Bus Lot']; V.add(f'<polygon points="{V.pts(bl)}" fill="{BUS}" fill-opacity="0.25" stroke="{BUS}" stroke-width="6"/>')
V.route(BUS_AB, BUS, 'B', 11, '30 18'); V.route(BUS_C, BUS, 'B', 11, '30 18'); V.route(BUS_E, BUS, 'B', 11, '30 18')
V.route(SHUTTLE, SHUT, 'S', 9, '6 14')
V.route(R_C_BUS, BUS, 'B', 11, '30 18'); V.route(R_AB, AB, 'AB', 13); V.route(R_C, CC, None, 13); V.route(R_C_TRUCK, CC, 'C', 11)
V.pin(HOSP, SHUT, 'H', 30)
x, y = V.p(905, -900); V.add(f'<text x="{x + 30:.0f}" y="{y:.0f}" class="vb" style="font-size:46px;fill:{SHUT}">golf cart</text><text x="{x + 30:.0f}" y="{y + 52:.0f}" class="vb" style="font-size:46px;fill:{SHUT}">shuttle</text>')
for g, l, c in (('Gate A', 'A', AB), ('Gate C', 'C', CC), ('Gate E', 'E', BUS)): V.badge(g, l, c, 52)
x, y = V.p(820, -1300); V.add(f'<text x="{x:.0f}" y="{y + 18:.0f}" class="vb" text-anchor="middle">BUS LOT</text>')
x, y = V.p(*mid('Gate E')); V.add(f'<text x="{x - 70:.0f}" y="{y - 60:.0f}" class="vb" text-anchor="end" fill="#a85a00">GATE E</text>')
x, y = V.p(-40, -258); V.add(f'<text x="{x:.0f}" y="{y:.0f}" class="vb" style="font-size:52px" fill="#111">area shown above</text>')

DET, OVR = D.svg(), V.svg()
HTML = f'''<!doctype html><html><head><meta charset="utf-8"><title>Truck and Bus Logistics Map</title>
<style>
@page {{ size: 11in 8.5in; margin: 0.28in; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "Helvetica Neue", Arial, sans-serif; color: #1a1a1a; background: white; }}
.page {{ width: 10.44in; height: 7.94in; display: flex; flex-direction: column; gap: 0.1in; }}
.head {{ display: flex; align-items: baseline; justify-content: space-between; }}
h1 {{ font-size: 18pt; margin: 0; }}
.sub {{ color: #555; font-size: 10pt; }}
.det svg {{ width: 10.44in; height: auto; display: block; border: 1px solid #aaa; }}
.row {{ display: flex; gap: 0.16in; flex: 1; min-height: 0; }}
.ovr svg {{ height: 100%; width: auto; display: block; border: 1px solid #aaa; }}
.ovr {{ height: 100%; flex: none; }}
.boxes {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.14in; font-size: 9.2pt; line-height: 1.24; }}
.box {{ border-top: 6px solid; padding-top: 5px; }}
.box h2 {{ font-size: 11.5pt; margin: 0 0 4px; }}
.box p {{ margin: 0 0 4px; }}
.ab {{ border-color: {AB}; }} .ab h2 {{ color: {AB}; }}
.c {{ border-color: {CC}; }} .c h2 {{ color: {CC}; }}
.bus {{ border-color: {BUS}; }} .bus h2 {{ color: #a85a00; }}
.key {{ grid-column: 1 / 4; display: flex; flex-wrap: wrap; gap: 3px 16px; font-size: 8.3pt; color: #333; align-self: end; }}
.key span.i {{ display: inline-flex; align-items: center; gap: 6px; }}
.sw {{ width: 28px; height: 0; border-top: 5px solid; }}
.lanesw {{ width: 26px; height: 10px; border: 2px solid {LANE}; background: rgba(255,255,255,.6); }}
svg text {{ font-family: "Helvetica Neue", Arial, sans-serif; }}
.wu {{ font-size: 21px; font-weight: 700; paint-order: stroke; stroke: white; stroke-width: 5px; }}
.lane {{ fill: rgba(255,255,255,.55); stroke: {LANE}; stroke-width: 2.4; }}
.chev {{ fill: none; stroke: {LANE}; stroke-width: 2.6; }}
.gl {{ font-weight: 800; fill: white; text-anchor: middle; }}
.gsub {{ font-size: 26px; font-weight: 800; paint-order: stroke; stroke: white; stroke-width: 6px; }}
.gx {{ font-size: 19px; font-weight: 700; fill: #444; paint-order: stroke; stroke: white; stroke-width: 5px; }}
.road {{ font-size: 19px; font-weight: 700; letter-spacing: 4px; fill: #444; paint-order: stroke; stroke: white; stroke-width: 5px; }}
.ct {{ font-weight: 800; }}
.cb {{ fill: #1a1a1a; }}
.lot {{ font-size: 27px; font-weight: 800; fill: {LANE}; paint-order: stroke; stroke: white; stroke-width: 6px; letter-spacing: 2px; }}
.inl {{ font-size: 13px; font-weight: 800; fill: #7a3f00; paint-order: stroke; stroke: white; stroke-width: 4px; letter-spacing: 1px; }}
.pl {{ font-weight: 800; paint-order: stroke; stroke: white; stroke-width: 4.5px; }}
.dot {{ width: 16px; height: 16px; border-radius: 50%; color: white; font-size: 10px; font-weight: 800; display: inline-flex; align-items: center; justify-content: center; }}
.na {{ font-size: 20px; font-weight: 700; text-anchor: middle; }}
.vb {{ font-size: 64px; font-weight: 800; paint-order: stroke; stroke: white; stroke-width: 12px; fill: #a85a00; }}
</style></head><body><div class="page">
<div class="head"><h1>Truck &amp; Bus Logistics</h1><div class="sub">Miamisburg High School · 1860 Belvo Rd, Miamisburg, OH 45342</div></div>
<div class="det">{DET}</div>
<div class="row">
  <div class="ovr">{OVR}</div>
  <div class="boxes">
    <div class="box ab"><h2>Warm-up A or B → Gate A</h2><p>Trucks <b>and</b> buses enter <b>Gate A</b> off Belvo Rd and drive down the west lane.</p><p>Trucks turn east into a truck lane in Lot A or Lot B and pull to the east (front) end.</p><p><b>Director check-in</b> (✓) is at the east end of the bus pull-through. Restrooms &amp; Hospitality: west entrance (R).</p></div>
    <div class="box c"><h2>Warm-up C → Gate C</h2><p>Trucks <b>and</b> buses enter <b>Gate C</b> off Belvo Rd into Lot C.</p><p>Trucks come down the east side of Lot C and curve into a lane, pulling all the way up to the bus pull-through line so you have as much room as possible behind you. Buses keep to the west side.</p><p><b>Director check-in</b> (✓) and the way in to Restrooms &amp; Hospitality are at the east end of the school, by Lot C.</p></div>
    <div class="box bus"><h2>Buses → bus lot at Gate E</h2><p>Drop students on the bus pull-through, then go to the bus lot.</p><p><b>From Gate A:</b> out Gate B, east on Belvo, right on Gebhart Church Rd, into Gate E.</p><p><b>From Gate C:</b> out Gate D, right on Gebhart Church Rd, into Gate E.</p><p><b>Golf cart shuttle</b> runs a loop between the bus lot and the Hospitality entrance for anyone who needs it.</p></div>
    <div class="key">
      <span class="i"><span class="sw" style="border-color:{AB}"></span>Warm-up A/B trucks &amp; buses</span>
      <span class="i"><span class="sw" style="border-color:{CC}"></span>Warm-up C trucks &amp; buses</span>
      <span class="i"><span class="sw" style="border-color:{BUS};border-top-style:dashed"></span>Buses to the bus lot</span>
      <span class="i"><span class="lanesw"></span>Truck lanes</span>
      <span class="i"><span class="sw" style="border-color:#111;border-top-style:dashed;border-top-width:3px"></span>Lot C pull-up line</span>
      <span class="i"><span class="sw" style="border-color:{SHUT};border-top-style:dotted"></span>Golf cart shuttle (bus lot ↔ Hospitality)</span>
      <span class="i"><span class="dot" style="background:{DIR}">✓</span>Director check-in</span>
      <span class="i"><span class="dot" style="background:{SHUT}">R</span>Restrooms &amp; Hospitality entrance</span>
    </div>
  </div>
</div></div></body></html>'''
os.makedirs(OUT, exist_ok=True)
hp = os.path.join(OUT, 'logistics_map.html'); open(hp, 'w').write(HTML)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1056, 'height': 816}, device_scale_factor=3)
    pg.goto('file://' + os.path.abspath(hp)); pg.wait_for_timeout(400)
    pg.pdf(path=os.path.join(OUT, 'logistics_map.pdf'), width='11in', height='8.5in', print_background=True, prefer_css_page_size=True)
    pg.locator('.page').screenshot(path=os.path.join(OUT, 'logistics_map.png')); b.close()
print('wrote', OUT)
