"""Director packet maps for each visiting school, from the event's plan (paths: ev.py).
usage: EVENT=<id> python school_maps.py   -> events/<id>/out/school_maps/<slug>_vehicles.jpg, <slug>_band.jpg, index.json
Map 1 (vehicles): truck route in + truck bay, bus route to drop-off, drop-off point, bus route to the bus lot, bus parking (approx.).
Map 2 (band):     numbered walking steps from the bus drop through warm-up, the field, back to the trucks, the stands and the buses;
                  props path dashed."""
import json, math, os, re
import ev
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from shapely.geometry import LineString
Image.MAX_IMAGE_PIXELS = None

D = json.load(open(ev.plan_file()))
SITE = json.load(open(f'{ev.APP}/site.json'))
AA = ev.PLAN == 'aa'   # the AA Championships: no critique room, no props drawn (not simulated)
O = json.load(open(f'{ev.BASE}/ortho.json')); S0, X0, Y0 = O['S'], O['X0'], O['Y0']
BASE = Image.open(ev.AERIAL).convert('RGB')
BW, BH = BASE.size
XMIN, XMAX, YMAX, YMIN = X0, X0 + BW / S0, Y0, Y0 - BH / S0
L = SITE['layers']; ENTS = D['entities']
OUT = f'{ev.OUT}/school_maps'; os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONTB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
if not os.path.exists(FONT): FONT = FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
if not os.path.exists(FONT): FONT = FONTB = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'   # macOS
F = lambda s, b=False: ImageFont.truetype(FONTB if b else FONT, s)

def fmt(t):
    h = 10 + int(t // 60); m = int(round(t % 60))
    if m == 60: h += 1; m = 0
    return f"{(h - 1) % 12 + 1}:{m:02d} {'AM' if h < 12 else 'PM'}"

TRUCK = (247, 127, 0); BUS = (30, 136, 229); BUSLOT = (100, 181, 246)
STEP = {'drop': (255, 255, 255), 'wu': (46, 196, 182), 'field': (255, 209, 102), 'back': (239, 71, 111),
        'stands': (167, 139, 250), 'buses': (76, 201, 240)}
PROPS = (163, 230, 53)   # lime: props (kept clear of the orange truck colour)

class Canvas:
    def __init__(self, bbox, width=1600, max_h=1500):
        x0, y0, x1, y1 = bbox
        x0, x1 = max(x0, XMIN), min(x1, XMAX); y0, y1 = max(y0, YMIN), min(y1, YMAX)
        # keep aspect inside limits
        w_ft, h_ft = x1 - x0, y1 - y0
        sc = width / w_ft
        if h_ft * sc > max_h:   # too tall: widen
            need = h_ft * width / max_h; cx = (x0 + x1) / 2; x0, x1 = cx - need / 2, cx + need / 2
            x0, x1 = max(x0, XMIN), min(x1, XMAX); w_ft = x1 - x0; sc = width / w_ft
        self.x0, self.y1, self.sc = x0, y1, sc
        box = (int((x0 - X0) * S0), int((Y0 - y1) * S0), int((x1 - X0) * S0), int((Y0 - y0) * S0))
        im = BASE.crop(box).resize((width, max(1, int(round((y1 - y0) * sc)))), Image.LANCZOS)
        im = ImageEnhance.Color(im).enhance(0.55); im = ImageEnhance.Brightness(im).enhance(0.72)
        self.im = im.convert('RGBA'); self.ov = Image.new('RGBA', self.im.size, (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.ov); self.W, self.H = self.im.size; self.labels = []; self.pts_drawn = []
    def p(self, x, y): return ((x - self.x0) * self.sc, (self.y1 - y) * self.sc)
    def inside(self, q, m=0): return m <= q[0] <= self.W - m and m <= q[1] <= self.H - m
    def area(self, pts, fill, outline, w=3, dash=False):
        P = [self.p(*q) for q in pts]
        self.d.polygon(P, fill=fill)
        self.line(pts + [pts[0]], outline, w, casing=False, dash=dash, closed=True)
    def line(self, pts, col, w=7, casing=True, dash=False, arrows=False, closed=False, offset=0):
        if len(pts) < 2: return
        if offset:
            try:
                ls = LineString(pts).offset_curve(offset / self.sc, join_style=2, mitre_limit=3)
                if not ls.is_empty and ls.geom_type == 'LineString': pts = list(ls.coords)
            except Exception: pass
        P = [self.p(*q) for q in pts]
        for i in range(len(P) - 1):
            n = max(1, int(math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) / 12))
            self.pts_drawn += [(P[i][0] + (P[i + 1][0] - P[i][0]) * k / n, P[i][1] + (P[i + 1][1] - P[i][1]) * k / n) for k in range(n + 1)]
        segs = [(P[i], P[i + 1]) for i in range(len(P) - 1)]
        if dash: segs = self._dash(P, 18, 12)
        if casing:
            for a, b in segs: self.d.line([a, b], fill=(0, 0, 0, 200), width=w + 5)
            for q in (P if not dash else []): self.d.ellipse([q[0] - (w + 5) / 2, q[1] - (w + 5) / 2, q[0] + (w + 5) / 2, q[1] + (w + 5) / 2], fill=(0, 0, 0, 200))
        for a, b in segs: self.d.line([a, b], fill=col + (255,) if len(col) == 3 else col, width=w)
        if not dash:
            for q in P[1:-1]: self.d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=col + (255,) if len(col) == 3 else col)
        if arrows: self._arrows(P, col, w)
    def _dash(self, P, on, off):
        out = []; left = on; draw = True      # left = length remaining in the current dash/gap
        for i in range(len(P) - 1):
            (ax, ay), (bx, by) = P[i], P[i + 1]; L_ = math.hypot(bx - ax, by - ay); s = 0.0
            if L_ < 1e-6: continue
            while s < L_ - 1e-9:
                e = min(L_, s + left)
                if draw: out.append(((ax + (bx - ax) * s / L_, ay + (by - ay) * s / L_), (ax + (bx - ax) * e / L_, ay + (by - ay) * e / L_)))
                left -= (e - s); s = e
                if left <= 1e-9: draw = not draw; left = on if draw else off
        return out
    def _arrows(self, P, col, w, every=170):
        tot = 0; nxt = every * 0.6
        for i in range(len(P) - 1):
            (ax, ay), (bx, by) = P[i], P[i + 1]; L_ = math.hypot(bx - ax, by - ay)
            while L_ > 0 and tot + L_ >= nxt:
                f = (nxt - tot) / L_; x, y = ax + (bx - ax) * f, ay + (by - ay) * f; a = math.atan2(by - ay, bx - ax)
                s = w * 1.9 + 4
                tri = [(x + math.cos(a) * s, y + math.sin(a) * s), (x + math.cos(a + 2.5) * s, y + math.sin(a + 2.5) * s), (x + math.cos(a - 2.5) * s, y + math.sin(a - 2.5) * s)]
                self.d.polygon(tri, fill=(0, 0, 0, 230)); s2 = s - 3
                tri = [(x + math.cos(a) * s2, y + math.sin(a) * s2), (x + math.cos(a + 2.5) * s2, y + math.sin(a + 2.5) * s2), (x + math.cos(a - 2.5) * s2, y + math.sin(a - 2.5) * s2)]
                self.d.polygon(tri, fill=col + (255,)); nxt += every
            tot += L_
    def vehicle(self, x, y, hdg, ln, wd, col):
        a = math.radians(hdg); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
        c = [(x + dx * ln / 2 + nx * wd / 2, y + dy * ln / 2 + ny * wd / 2), (x + dx * ln / 2 - nx * wd / 2, y + dy * ln / 2 - ny * wd / 2),
             (x - dx * ln / 2 - nx * wd / 2, y - dy * ln / 2 - ny * wd / 2), (x - dx * ln / 2 + nx * wd / 2, y - dy * ln / 2 + ny * wd / 2)]
        self.d.polygon([self.p(*q) for q in c], fill=col + (255,), outline=(0, 0, 0, 255), width=2)
    def marker(self, x, y, txt, col, r=17, dark=True):
        q = self.p(x, y); self.pts_drawn += [q] * 8
        if not self.inside(q, 4): return
        self.d.ellipse([q[0] - r - 3, q[1] - r - 3, q[0] + r + 3, q[1] + r + 3], fill=(0, 0, 0, 235))
        self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col + (255,))
        f = F(int(r * 1.15), True); tw = self.d.textlength(txt, font=f)
        self.d.text((q[0] - tw / 2, q[1] - r * 0.72), txt, font=f, fill=(15, 20, 35, 255) if dark else (255, 255, 255, 255))
    def label(self, x, y, txt, size=19, col=(255, 255, 255), bg=(10, 15, 30, 205), anchor='c', dy=0):
        q = self.p(x, y); q = (q[0], q[1] + dy)
        self.labels.append((q, txt, size, col, bg, anchor))
    def _place_labels(self):
        placed = []
        for q, txt, size, col, bg, anchor in self.labels:
            if not self.inside(q, -10): continue
            f = F(size); lines = txt.split('\n'); tw = max(self.d.textlength(s, font=f) for s in lines); th = size * 1.25 * len(lines)
            x, y = q
            if anchor == 'c': x -= tw / 2; y -= th / 2
            elif anchor == 'l': y -= th / 2
            elif anchor == 'r': x -= tw; y -= th / 2
            for _ in range(12):     # nudge down to avoid overlaps
                r = (x - 6, y - 4, x + tw + 6, y + th + 2)
                if not any(not (r[2] < o[0] or r[0] > o[2] or r[3] < o[1] or r[1] > o[3]) for o in placed): break
                y += th * 0.6
            x = min(max(x, 8), self.W - tw - 14); y = min(max(y, 8), self.H - th - 8)
            r = (x - 6, y - 4, x + tw + 6, y + th + 2); placed.append(r)
            self.d.rounded_rectangle(r, 6, fill=bg)
            for i, s in enumerate(lines): self.d.text((x, y + i * size * 1.25), s, font=f, fill=col + (255,))
    def finish(self, title, legend, path, note=None):
        self._place_labels()
        im = Image.alpha_composite(self.im, self.ov)
        d = ImageDraw.Draw(im)
        # legend
        f = F(19); pad = 12; lh = 30
        lw = max(d.textlength(t, font=f) for _, t, _ in legend) + 70
        lhgt = pad * 2 + lh * len(legend)
        cands = [(self.W - lw - 14, self.H - lhgt - 14), (14, self.H - lhgt - 60), (self.W - lw - 14, 14), (70, 14)]
        def busy(r): return sum(1 for q in self.pts_drawn if r[0] - 10 <= q[0] <= r[2] + 10 and r[1] - 10 <= q[1] <= r[3] + 10)
        lx, ly = min(cands, key=lambda c_: busy((c_[0], c_[1], c_[0] + lw, c_[1] + lhgt)) * 10 + cands.index(c_))
        d.rounded_rectangle((lx, ly, lx + lw, ly + lhgt), 10, fill=(255, 255, 255, 235), outline=(0, 0, 0, 255), width=2)
        for i, (kind, t, col) in enumerate(legend):
            y = ly + pad + i * lh + lh / 2
            if kind == 'line': d.line([(lx + 14, y), (lx + 50, y)], fill=(0, 0, 0), width=10); d.line([(lx + 14, y), (lx + 50, y)], fill=col, width=6)
            elif kind == 'dash':
                for k in range(3): d.line([(lx + 14 + k * 13, y), (lx + 22 + k * 13, y)], fill=col, width=6)
            elif kind == 'box': d.rectangle([lx + 18, y - 9, lx + 46, y + 9], fill=col, outline=(0, 0, 0), width=2)
            elif kind.startswith('num'):
                d.ellipse([lx + 20, y - 13, lx + 46, y + 13], fill=(0, 0, 0)); d.ellipse([lx + 22, y - 11, lx + 44, y + 11], fill=col)
                n = kind[3:]; fb = F(17, True); d.text((lx + 33 - d.textlength(n, font=fb) / 2, y - 11), n, font=fb, fill=(15, 20, 35) if sum(col) > 400 else (255, 255, 255))
            d.text((lx + 62, y - 12), t, font=f, fill=(15, 20, 35))
        # title bar
        tb = 64 if not note else 92
        out = Image.new('RGB', (self.W, self.H + tb), (20, 33, 61))
        out.paste(im.convert('RGB'), (0, tb))
        d2 = ImageDraw.Draw(out)
        d2.text((18, 12), title, font=F(30, True), fill=(255, 255, 255))
        if note: d2.text((18, 54), note, font=F(19), fill=(252, 163, 17))
        # north arrow + scale
        nx, ny = 40, tb + 40
        d2.polygon([(nx, ny - 26), (nx - 12, ny + 8), (nx, ny), (nx + 12, ny + 8)], fill=(255, 255, 255), outline=(0, 0, 0))
        d2.text((nx - 7, ny + 10), 'N', font=F(18, True), fill=(255, 255, 255))
        ft = 200 if self.sc > 0.9 else 400; px = ft * self.sc; sx, sy = 20, tb + self.H - 30
        d2.rectangle([sx - 6, sy - 26, sx + px + 54, sy + 14], fill=(255, 255, 255))
        d2.line([(sx, sy), (sx + px, sy)], fill=(0, 0, 0), width=4)
        for e in (sx, sx + px): d2.line([(e, sy - 8), (e, sy + 8)], fill=(0, 0, 0), width=3)
        d2.text((sx, sy - 25), f'{ft} ft', font=F(16, True), fill=(0, 0, 0))
        out.save(path, 'JPEG', quality=84, optimize=True)
        return out.size

def bbox_of(pts_lists, pad=60):
    xs = [p[0] for P in pts_lists for p in P]; ys = [p[1] for P in pts_lists for p in P]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)

def context(c, wu=None, layers=('wu', 'field', 'stands', 'buslot', 'gates', 'staging')):
    if 'field' in layers:
        c.area(L['field'], (60, 160, 60, 60), (200, 255, 200)); fx = sum(p[0] for p in L['field']) / len(L['field']); fy = sum(p[1] for p in L['field']) / len(L['field'])
        c.label(fx, fy - 95, 'Performance\nfield', 18)
    if 'stands' in layers:
        for k, v in L['stands'].items():
            c.area(v, (255, 255, 255, 40), (230, 230, 230), 2)
            cx = sum(p[0] for p in v) / len(v); cy = sum(p[1] for p in v) / len(v)
            c.label(cx, cy + 50, 'Home\nstands' if k == 'home' else 'Visitor\nstands', 16)
    if 'staging' in layers:
        v = L['staging'][0]
        c.area(v, (163, 230, 53, 40), PROPS, 2, dash=True)
        cx = sum(p[0] for p in v) / len(v); cy = sum(p[1] for p in v) / len(v)
        c.label(cx - 40, cy + 8, 'Prop Staging 1', 15, col=(205, 245, 150))
        se = L.get('spectatorEntrance')
        if se:
            c.area(se, (255, 255, 255, 60), (255, 255, 255), 3)
            c.label(sum(p[0] for p in se) / len(se) - 10, max(p[1] for p in se) + 18, 'Spectator gate\n(main entrance, concessions)', 15)
    if 'wu' in layers:
        for k, v in L['warmups'].items():
            mine = (k == wu)
            c.area(v, (46, 196, 182, 95 if mine else 30), STEP['wu'] if mine else (170, 200, 200), 4 if mine else 2, dash=not mine)
            cx = sum(p[0] for p in v) / len(v); cy = sum(p[1] for p in v) / len(v)
            c.label(cx, cy, f'Warm-up {k}' + ('\n(yours)' if mine else ''), 20 if mine else 15, col=(255, 255, 255) if mine else (200, 210, 215))
    if 'buslot' in layers:
        c.area(L['busLot'], (100, 181, 246, 45), BUSLOT, 2, dash=True)
        bx = sum(p[0] for p in L['busLot']) / len(L['busLot']); by = max(p[1] for p in L['busLot'])
        c.label(bx, by + 30, 'Bus lot', 18)
    if 'gates' in layers:
        for k, v in L['gates'].items():
            cx = sum(p[0] for p in v) / len(v); cy = sum(p[1] for p in v) / len(v)
            c.line(v, (255, 255, 255), 6)
            c.label(cx, cy, k, 16, col=(20, 33, 61), bg=(255, 255, 255, 230), dy=-22)

HOSP = (240, 120, 200); DIRC = (255, 255, 255)
def cen(v): return (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v))
def poi(c, which=('hosp', 'flag', 'picnic', 'dump')):
    P = L.get('poi', {})
    if 'picnic' in which and P.get('picnic'):
        c.area(P['picnic'], (120, 200, 90, 50), (150, 220, 110), 2, dash=True); x, y = cen(P['picnic']); c.label(x, y, 'Picnic area', 15)
    if 'dump' in which and P.get('dumpsters'):
        c.area(P['dumpsters'], (90, 90, 90, 120), (200, 200, 200), 2); x, y = cen(P['dumpsters']); c.label(x, y - 24, 'Dumpsters', 14)
    if 'flag' in which and P.get('flagPole'):
        x, y = cen(P['flagPole']); c.marker(x, y, 'F', (255, 255, 255), r=13); c.label(x - 60, y, 'Flag pole:\ndrum majors report', 14)
    if 'hosp' in which:
        if P.get('hospitality'): x, y = cen(P['hospitality']); c.marker(x, y, 'H', HOSP, r=15, dark=False); c.label(x + 10, y + 34, 'Hospitality entrance\n(Commons' + ('' if AA else ', critiques') + ')', 14)
        if P.get('restrooms'): x, y = cen(P['restrooms']); c.marker(x, y, 'R', HOSP, r=13, dark=False); c.label(x - 10, y + 32, 'Restrooms +\nhospitality', 13)

def band_legs(nm):
    be = next(e for e in ENTS if e['kind'] == 'band' and e['name'] == nm)
    tl = sorted(be['timeline'], key=lambda x: x['t'])
    out = []
    for g in be['legs']:
        key = None
        for x in tl:
            if x['t'] <= g['t0'] + 0.6: key = x['key']
        out.append((key, g))
    return be, tl, out

def slug(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')

INDEX = {}
ONLY = os.environ.get("ONLY")
for b in SITE["bands"]:
    if ONLY and b["name"] not in ONLY.split(","): continue
    nm = b['name']; sl = slug(nm)
    be, tl, legs = band_legs(nm)
    T = {x['key']: x['t'] for x in tl}
    props = next((e for e in ENTS if e['kind'] == 'props' and e.get('band') == nm), None)
    trucks = b['trucks']; buses = b['buses']
    in_lot = any(u['park'][1] < -1100 for u in buses)
    def first_gate(route):
        """gate nearest the point where the route first enters campus (off Belvo Rd y~394 / Gebhart Rd x~1566)"""
        inside = lambda q: q[1] < 345 and q[0] < 1480 and q[0] > -60
        for i in range(len(route) - 1):
            for k in range(41):
                q = (route[i][0] + (route[i + 1][0] - route[i][0]) * k / 40, route[i][1] + (route[i + 1][1] - route[i][1]) * k / 40)
                if inside(q):
                    return min(L['gates'], key=lambda g: math.hypot(q[0] - sum(p[0] for p in L['gates'][g]) / 2, q[1] - sum(p[1] for p in L['gates'][g]) / 2))
        return None
    gate_in = first_gate(trucks[0]['routeIn']) if trucks else 'Gate A'
    bus_gate = first_gate(buses[0]['routeDrop']) if buses else gate_in
    host = bool(b.get('host'))
    if host: gate_in = bus_gate = None; s1 = None
    # ---------------- map 1: vehicles
    if host: pass
    elif not in_lot:   # Lakota West: buses park in the lane where they drop; routeLot is their departure, not drawn
        for u in buses: u['routeLot'] = []; u['park'] = u['drop']
    if not host:
      P = [t['routeIn'] for t in trucks] + [u['routeDrop'] for u in buses] + [u['routeLot'] for u in buses if u['routeLot']] + [p for p in b['bay']]
      dk = 'directorAB' if b.get('directorCheckin') == 'AB' else 'directorC'; dpt = cen(L['poi'][dk]) if L.get('poi', {}).get(dk) else None
      if dpt: P.append([dpt])
      c = Canvas(bbox_of(P, 70), 1600, 1700)
      context(c, b['wu'], ('field', 'stands', 'buslot', 'gates', 'wu'))
      for bay in b['bay']: c.area(bay, (247, 127, 0, 90), TRUCK, 4)
      if buses and buses[0]['routeLot']: c.line(buses[0]['routeLot'], BUSLOT, 6, dash=True)
      if buses: c.line(buses[0]['routeDrop'], BUS, 7, arrows=True)   # lead bus; the others follow it
      if buses and buses[0]['routeLot']:
          c.line(buses[0]['routeLot'], BUSLOT, 1, casing=False, arrows=True)   # direction arrows on the lot route
      seen = set()
      for t in trucks:
          k = json.dumps(t['routeIn'][-4:])
          if k in seen: continue
          seen.add(k); c.line(t['routeIn'], TRUCK, 8, arrows=True)
      for t in trucks: c.vehicle(t['park'][0], t['park'][1], t['park'][2], t['len'], t['wid'], (255, 196, 120))
      for u in buses:
          if in_lot: c.vehicle(u['park'][0], u['park'][1], 64, 40, 10, (150, 205, 255))
          else: c.vehicle(u['park'][0], u['park'][1], 180, 40, 10, (150, 205, 255))
      # markers
      tp = trucks[0]['park'] if trucks else b['lotpt']
      gi = L['gates'][gate_in]; gx = sum(p[0] for p in gi) / 2; gy = sum(p[1] for p in gi) / 2
      c.marker(gx, gy - 28, '1', TRUCK)
      c.marker(tp[0], tp[1], '2', TRUCK)
      dp = buses[0]['drop'] if buses else None
      if dp: c.marker(dp[0], dp[1] + 22, '3', BUS, dark=False)
      if buses:
          bp = buses[len(buses) // 2]['park']; c.marker(bp[0], bp[1] + (40 if in_lot else 22), '4', BUSLOT)
      if dpt: c.marker(dpt[0], dpt[1], 'D', DIRC); c.label(dpt[0], dpt[1] + 40, 'Director\ncheck-in', 15)
      legend = [('line', f'Trucks in ({gate_in})', TRUCK), ('line', f'Buses to drop-off ({bus_gate})', BUS),
                *([('dash', 'Buses to the bus lot (Gate E)', BUSLOT)] if in_lot else []),
                ('num1', f'Trucks enter {gate_in}', TRUCK), ('num2', f'Truck parking: {b["lotLabel"]}', TRUCK), ('num3', 'Bus drop-off', BUS),
                ('num4', 'Bus parking (approx.)' if in_lot else 'Buses wait in the lane', BUSLOT)] + ([('numD', 'Director check-in', DIRC)] if dpt else [])
      note = 'Bus parking spots are approximate; staff in the bus lot will direct drivers.' if in_lot else None
      s1 = c.finish(f'{nm} — trucks & buses', legend, f'{OUT}/{sl}_vehicles.jpg', note)
    # ---------------- map 2: band movement
    steps = []
    for key, g in legs:
        if key == 'buses_drop' or (key == 'trucks_arrive' and g is legs[0][1]): steps.append(('drop', g))
        elif key == 'leave_for_wu' or key == 'wu_start': steps.append(('wu', g))
        elif key in ('leave_for_field', 'perform'): steps.append(('field', g))
        elif key == 'back_to_trucks': steps.append(('back', g))
        elif key in ('to_stands', 'awards'): steps.append(('stands', g))
        elif key in ('to_buses', 'trucks_leave'): steps.append(('buses', g))
        # 'exhibition' legs (Lakota West) are left off the map
    core = [g['pts'] for k, g in steps if k != 'buses'] + b['bay']
    if props: core += [g['pts'] for g in props['legs']]
    bb = bbox_of(core, 70)
    c = Canvas(bb, 1600, 1500)
    context(c, b['wu'])
    for bay in b['bay']: c.area(bay, (247, 127, 0, 110), TRUCK, 4)
    ls = L['paths'].get('Less Steep Entrance for Frontline or Smaller Props')
    if ls: c.line(ls, (225, 225, 225), 3, casing=True, dash=True)
    if props:
        for g in props['legs']: c.line(g['pts'], PROPS, 5, dash=True, offset=-10)
    c.label(700, -418, 'North end zone: band + props stage', 14, col=(255, 230, 160))   # (AA too: props stage there)
    poi(c)
    off = {'drop': 0, 'wu': 7, 'field': 7, 'back': -8, 'stands': 9, 'buses': -6}
    for k, g in steps:
        if k == 'stands': continue   # V1.4b: students go back in through the spectator gate on their own; no walking route drawn
        c.line(g['pts'], STEP[k], 7, arrows=True, offset=off[k])
    # where the walk to the buses leaves the frame
    ex = None
    for k, g in steps:
        if k == 'buses':
            pts = g['pts']
            for i in range(len(pts) - 1):
                for k in range(41):
                    q = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k / 40, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k / 40)
                    if c.inside(c.p(*q), 45): ex = q
    lp = b['lotpt']
    first = {k: g for k, g in reversed(steps)}
    c.marker(lp[0], lp[1], '1', TRUCK)
    w = L['warmups'][b['wu']]; c.marker(sum(p[0] for p in w) / len(w), max(p[1] for p in w) - 20, '2', STEP['wu'])
    if 'field' in first:
        fpts = [g for k, g in steps if k == 'field']; ent = fpts[0]['pts'][-1]
        c.marker(ent[0] + 18, ent[1] + 18, '3', STEP['field'])
        fe = fpts[-1]['pts'][-1]; c.marker(fe[0], fe[1] - 18, '4', STEP['back'], dark=False)
    if 'stands' in first:
        sp = [g for k, g in steps if k == 'stands'][-1]['pts'][-1]; c.marker(sp[0] + 20, sp[1], '5', STEP['stands'], dark=True)
    if 'buses' in first:
        bp = [g for k, g in steps if k == 'buses'][-1]['pts'][-1]
        if c.inside(c.p(*bp), 20): c.marker(bp[0], bp[1], '6', STEP['buses'])
        elif ex: c.marker(ex[0], ex[1], '6', STEP['buses']); c.label(ex[0], ex[1], 'to the bus lot', 16, dy=30)
    if host:
        c.label(lp[0] + 70, lp[1] + 10, 'Band room\n(check-in)', 15)
        legend = [('line', 'Band room to Warm-up A (2)', STEP['wu']), ('line', 'Warm-up to band entrance (3), perform (4)', STEP['field']),
                  ('line', 'Off the field, back to the band room (1)', STEP['back']), ('numH', 'Hospitality entrance', HOSP), ('numF', 'Flag pole: drum majors report', (255, 255, 255))]
    else:
      legend = [('line', 'Bus drop-off to trucks (1)', STEP['drop']), ('line', f'Trucks to Warm-up {b["wu"]} (2)', STEP['wu']),
              ('line', 'Warm-up to band entrance (3), perform (4)', STEP['field']), ('line', 'Off the field, back to trucks (1)', STEP['back']),
              ('num5', 'Visitor stands: awards', STEP['stands']), ('line', 'After awards: to the buses (6)', STEP['buses']),
              *([] if AA else [('dash', 'Props: Staging 1, end zone, field, Exit 2', PROPS)]), ('dash', 'Less steep: front line / small props', (225, 225, 225)),
              ('numH', 'Hospitality entrance (Commons)', HOSP)]
    s2 = c.finish(f'{nm} — band movement', legend, f'{OUT}/{sl}_band.jpg')
    gate_out = first_gate(trucks[0]['routeOut'][::-1]) if trucks else None
    bus_out = first_gate(buses[0]['routeLot'][::-1]) if buses and buses[0]['routeLot'] else None
    def leave_gate(route):
        inside = lambda q: q[1] < 345 and q[0] < 1480 and q[0] > -60
        last = None
        for i in range(len(route) - 1):
            for k in range(41):
                q = (route[i][0] + (route[i + 1][0] - route[i][0]) * k / 40, route[i][1] + (route[i + 1][1] - route[i][1]) * k / 40)
                if inside(q): last = q
                elif last: return min(L['gates'], key=lambda g: math.hypot(last[0] - sum(p[0] for p in L['gates'][g]) / 2, last[1] - sum(p[1] for p in L['gates'][g]) / 2))
        return None
    bus_leave = leave_gate(buses[0]['routeLot']) if buses and buses[0]['routeLot'] else None
    INDEX[nm] = {'slug': sl, 'vehicles': None if host else f'{sl}_vehicles.jpg', 'band': f'{sl}_band.jpg', 'in_lot': in_lot, 'gate_in': gate_in, 'bus_gate': bus_gate,
                 'gate_out': gate_out, 'bus_lot_gate': bus_out, 'bus_leave_after_drop': bus_leave}
    print(nm, s1, s2)
json.dump(INDEX, open(f'{OUT}/index.json', 'w'), indent=1)
