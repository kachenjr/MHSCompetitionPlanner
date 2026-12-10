"""Shared map pieces for the campus maps: aerial crop, site geometry (gates, lanes, routes) and a small SVG helper.
   Used by make_map.py (director logistics map) and tools/peak_parking/peak_map.py."""
import base64, io, json, math, os, sys
from PIL import Image, ImageEnhance
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('REPO', os.path.join(HERE, '..', '..'))
SITE = json.load(open(os.path.join(ROOT, '../school/base/site_oct24.json')))   # campus geometry as exported Oct 24 (site.json now holds the current event)
K = {}
for f in ['kml', 'kml_v4', 'kml_n1', 'kml_n2', 'kml_n3', 'kml_n4', 'kml_n5']:
    d = json.load(open(os.path.join(ROOT, f'../school/kml/{f}.json')))
    for k, v in d.items(): K[k] = v['pts'] if isinstance(v, dict) else v
O = json.load(open(os.path.join(ROOT, '../school/base/ortho.json')))
ORTHO = Image.open(os.path.join(ROOT, '../school/base/MHS_campus_ortho_clean.jpg')).convert('RGB')

AB, CC, BUS, LANE = '#1d5fd0', '#a3279f', '#e07b00', '#1b2a4a'
SHUT, DIR = '#0b8a84', '#1e7a35'
bay = {b['name']: b['pts'] for b in SITE['bays']}
def bay_of(prefix): return next(v for k, v in bay.items() if k.startswith(prefix))
G = SITE['layers']['gates']
def mid(g): a, b = G[g][0], G[g][-1]; return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
WU = SITE['layers']['warmups']

# ---- shared geometry (site feet)
def strip(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
LANES_AB = [strip(90, 305, a, a + 25) for a in (213, 238, 263, 288, 313)] + [strip(106, 303, a, a + 21.2) for a in (61, 82.2, 103.4, 124.6, 145.8)]
PULL_AB, PULL_C = bay_of('bus pull-through'), bay_of('bus drop (Lot C)')
def _to_line(a, b, l0, l1):   # extend a->b past b until it meets line l0-l1
    dx, dy = b[0] - a[0], b[1] - a[1]; ex, ey = l1[0] - l0[0], l1[1] - l0[1]
    den = dx * ey - dy * ex; t = ((l0[0] - a[0]) * ey - (l0[1] - a[1]) * ex) / den
    return (a[0] + t * dx, a[1] + t * dy)
def _pull_up(q):   # Lot C bays drawn reaching the pull-up line (east edge of the bus drop lane)
    p0, p1, p2, p3 = q; return [p0, p1, _to_line(p1, p2, PULL_C[0], PULL_C[1]), _to_line(p0, p3, PULL_C[0], PULL_C[1])]
LANES_C = [_pull_up(bay_of(f'C{i} ')) for i in range(1, 7)]
GEB = K['Gebhardt Church Center Lane'][::-1]                      # north -> south
R_AB = [(69, 420), (69, 366), (70, 330), (70, 130)]                # Gate A, down the west lane
R_AB_A = [(70, 300), (84, 300), (150, 300)]; R_AB_B = [(70, 115), (84, 115), (150, 115)]
R_C = [(1171, 420), (1170, 368), (1161, 282), (1211, 278), (1284, 247), (1328, 211), (1338, 172)]
def _lot_c_truck():   # down the east side of Lot C, then one curve into a lane (bay 3), cab toward the bus pull-through line
    q = LANES_C[2]; e = ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2); w = ((q[2][0] + q[3][0]) / 2, (q[2][1] + q[3][1]) / 2)
    ux, uy = (w[0] - e[0]), (w[1] - e[1]); L = (ux * ux + uy * uy) ** 0.5; ux, uy = ux / L, uy / L
    edge = lambda y: 1388 + (116 - y) * 44 / 193 + 11          # 11 ft east of the lot's east edge
    pts = [(1338, 172), (1356, 150), (edge(110), 110)] + [(edge(y), y) for y in (70, 40)]
    a, c, b = (edge(e[1] + 34), e[1] + 34), (edge(e[1] + 2), e[1] + 2), (e[0] + ux * 34, e[1] + uy * 34)   # one smooth curve into the lane
    pts += [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in [i / 12 for i in range(13)]]
    return pts + [(e[0] + ux * (L - 22), e[1] + uy * (L - 22))]
R_C_TRUCK = _lot_c_truck()
BUS_AB = [(292, 175), (320, 175), (372, 165), (395, 152), (410, 170), (414, 250), (420, 340), (428, 385), (440, 392),
          (650, 394), (1030, 395), (1300, 398), (1540, 400)] + [q for q in GEB if q[1] < 404 and q[1] > -230]
R_C_BUS = [(1336, 172), (1290, 50), (1291, 16)]   # Gate C buses: along the west edge into the Lot C drop lane
BUS_C = [(1342, -168), (1350, -178), (1392, -198), (1432, -228), (1500, -240)]
BUS_E = [q for q in GEB if -1250 < q[1] < -240] + [(1442, -1268), (1405, -1268), (1300, -1255)]

# golf cart shuttle loop: bus lot <-> Hospitality entrance (centerline of KML 'Path From Bus Lot ( shuttle available )', on to the entrance)
SHUTTLE = [(865, -1248), (870, -766), (869, -616), (906, -552), (896, -277), (862, -200), (845, -120), (836, -60)]
HOSP = (836, -54); WEST_RH = (566, -26)
DIR_AB = (352, 178); DIR_C = (1185, 25)   # Nov 7 (KML 10): A/B moved from the west end of the grass island to the east end, at the bus drop-off

def aerial(XL, XR, YT, YB, px_per_ft):
    S, X0, Y0 = O['S'], O['X0'], O['Y0']
    im = ORTHO.crop((int((XL - X0) * S), int((Y0 - YT) * S), int((XR - X0) * S), int((Y0 - YB) * S)))
    im = im.resize((int((XR - XL) * px_per_ft), int((YT - YB) * px_per_ft)), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(0.35)
    im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.30)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=86); return base64.b64encode(buf.getvalue()).decode()

MARKERS = ''.join(f'<marker id="h{k}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                  for k, c in (('AB', AB), ('C', CC), ('B', BUS), ('S', SHUT)))

class Map:
    def __init__(s, XL, XR, YT, YB, ppf): s.XL, s.XR, s.YT, s.YB = XL, XR, YT, YB; s.W, s.H = XR - XL, YT - YB; s.o = []; s.img = aerial(XL, XR, YT, YB, ppf)
    def p(s, x, y): return (x - s.XL, s.YT - y)
    def pts(s, L): return ' '.join('%.1f,%.1f' % s.p(x, y) for x, y in L)
    def add(s, t): s.o.append(t)
    def route(s, L, col, mk, w, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        m = f' marker-end="url(#h{mk})"' if mk else ''
        s.add(f'<polyline points="{s.pts(L)}" fill="none" stroke="white" stroke-width="{w + 4}" stroke-linejoin="round" stroke-linecap="round" opacity="0.9"/>')
        s.add(f'<polyline points="{s.pts(L)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{d}{m}/>')
    def pin(s, at, col, glyph, r=12):
        x, y = s.p(*at); s.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}" stroke="white" stroke-width="{max(3, r / 4):.0f}"/>'
                               f'<text x="{x:.0f}" y="{y + r * 0.42:.0f}" style="font-size:{r * 1.15:.0f}px" class="gl">{glyph}</text>'); return x, y
    def label(s, x, y, lines, col, anchor='start', fs=16):
        for i, l in enumerate(lines): s.add(f'<text x="{x:.0f}" y="{y + i * fs * 1.15:.0f}" class="pl" style="font-size:{fs}px" fill="{col}" text-anchor="{anchor}">{l}</text>')
    def badge(s, g, letter, col, r):
        x, y = s.p(*mid(g)); s.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}" stroke="white" stroke-width="{r / 5:.1f}"/>'
                                   f'<text x="{x:.0f}" y="{y + r * 0.42:.0f}" style="font-size:{r * 1.25:.0f}px" class="gl">{letter}</text>'); return x, y
    def text(s, x, y, t, cls, fill=None, anchor=None, rot=None):
        X, Y = s.p(x, y); f = f' fill="{fill}"' if fill else ''; a = f' text-anchor="{anchor}"' if anchor else ''; r = f' transform="rotate({rot} {X:.0f} {Y:.0f})"' if rot else ''
        s.add(f'<text x="{X:.0f}" y="{Y:.0f}" class="{cls}"{f}{a}{r}>{t}</text>')
    def callout(s, x, y, w, lines, col, anchor=None, title=None, fs=21):
        lh = fs * 1.25; h = 18 + lh * len(lines) + (fs * 1.5 if title else 0)
        if anchor:
            ax, ay = s.p(*anchor); s.add(f'<line x1="{ax:.0f}" y1="{ay:.0f}" x2="{x + w / 2:.0f}" y2="{y + h / 2:.0f}" stroke="{col}" stroke-width="2.5"/><circle cx="{ax:.0f}" cy="{ay:.0f}" r="6" fill="{col}"/>')
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.0f}" rx="8" fill="white" fill-opacity="0.96" stroke="{col}" stroke-width="3"/>')
        ty = y + fs * 1.4
        if title: s.add(f'<text x="{x + 12}" y="{ty:.0f}" class="ct" style="font-size:{fs * 1.12:.0f}px" fill="{col}">{title}</text>'); ty += fs * 1.5
        for l in lines: s.add(f'<text x="{x + 12}" y="{ty:.0f}" class="cb" style="font-size:{fs}px">{l}</text>'); ty += lh
    def svg(s, extra=''):
        return (f'<svg viewBox="0 0 {s.W} {s.H}" xmlns="http://www.w3.org/2000/svg"><defs>{MARKERS}</defs>'
                f'<image href="data:image/jpeg;base64,{s.img}" x="0" y="0" width="{s.W}" height="{s.H}"/>' + '\n'.join(s.o) + extra + '</svg>')

