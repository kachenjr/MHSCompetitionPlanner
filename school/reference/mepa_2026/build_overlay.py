"""MEPA 2026 maps on the marching-band KML.

Takes last year's MEPA maps (the two PDFs here, from the booster Drive "MEPA" folder) and puts them on the campus drawing
used for the fall shows (school/kml/North_Lot_Detailed_Competition_Parking_Planner_9.kml), in site feet like everything else.

  .venv/bin/python school/reference/mepa_2026/build_overlay.py

Writes
  school/kml/MEPA_2026_on_Marching_Plan.kmz   the marching KML + a "MEPA 2026" folder: last year's 4 maps as ground overlays,
                                              and the MEPA routes, gates, doors and rooms as placemarks (open in Google Earth)
  school/kml/MEPA_2026_layer.kml              just the MEPA placemarks (no pictures), for kml2json -> school/kml/kml_mepa.json
  school/reference/mepa_2026/preview.jpg      everything drawn on the campus aerial, to check by eye

How the maps were placed
  Outdoor pages 1 and 2 are Google aerials: matched to school/base/MHS_campus_ortho_clean.jpg by SIFT + RANSAC homography
  (about 2 ft rms on the matched points). The indoor pages are a floor plan: an affine fit to 7 roof corners (gym block,
  400s wing), least squares; it is good to about 10 ft (the slide's floor plan isn't quite to scale at the gym).
Needs pdftoppm (poppler), opencv, numpy, pillow.
"""
import json, math, os, subprocess, sys, tempfile, zipfile
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCHOOL = os.path.normpath(os.path.join(HERE, '..', '..'))
KML_DIR = os.path.join(SCHOOL, 'kml')
MARCHING = os.path.join(KML_DIR, 'North_Lot_Detailed_Competition_Parking_Planner_9.kml')
ORTHO = os.path.join(SCHOOL, 'base', 'MHS_campus_ortho_clean.jpg')  # 3 px/ft, x = px/3 - 100, y = 420 - py/3
OUTDOOR = os.path.join(HERE, 'MEPA Miamisburg Outdoor Map 2026.pdf')
INDOOR = os.path.join(HERE, 'MEPA Miamisburg Indoor Map 2026.pdf')

# site feet <-> lon/lat, the same as engine/pkg/kml2json.py
LAT0, LON0 = 39.6276, -84.2608
MX = 111320 * math.cos(math.radians(LAT0)) * 3.28084
MY = 110574 * 3.28084
def ll(x, y): return LON0 + x / MX, LAT0 + y / MY

def render(pdf, page, dpi, tmp):
    base = os.path.join(tmp, f'{os.path.basename(pdf)[:20]}-{page}-{dpi}')
    subprocess.run(['pdftoppm', '-r', str(dpi), '-png', '-singlefile', '-f', str(page), '-l', str(page), pdf, base],
                   check=True, stderr=subprocess.DEVNULL)
    return cv2.imread(base + '.png')

# --- placing the pages: page px -> ortho px at 1 px/ft (x_ft = u - 100, y_ft = 420 - v) ---------------------------
def match_aerial(img, ortho1):
    sift = cv2.SIFT_create(20000)
    ka, da = sift.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None)
    kb, db = sift.detectAndCompute(ortho1, None)
    good = [a for a, b in cv2.BFMatcher().knnMatch(da, db, k=2) if a.distance < 0.75 * b.distance]
    pa = np.float32([ka[g.queryIdx].pt for g in good]); pb = np.float32([kb[g.trainIdx].pt for g in good])
    H, m = cv2.findHomography(pa, pb, cv2.RANSAC, 4.0)
    r = cv2.perspectiveTransform(pa[m.ravel() == 1][None], H)[0] - pb[m.ravel() == 1]
    return H, int(m.sum()), float(np.sqrt((r ** 2).sum(1).mean()))

# floor plan (indoor page at 200 dpi, px) -> roof corners on the aerial (site feet)
FP_CONTROL = [((600, 1461), (632, -181)), ((1011, 1461), (773, -181)), ((522, 872), (611, 5)),      # gym block
              ((1817, 1250), (1010, -112)), ((2244, 1250), (1141, -112)), ((2244, 817), (1141, 16)), ((1817, 817), (1010, 16))]  # 400s
def fit_floorplan():
    src = np.float64([s for s, _ in FP_CONTROL]); dst = np.float64([(x + 100, 420 - y) for _, (x, y) in FP_CONTROL])
    A = np.c_[src, np.ones(len(src))]
    M, *_ = np.linalg.lstsq(A, dst, rcond=None)
    res = np.hypot(*(A @ M - dst).T)
    return np.vstack([M.T, [0, 0, 1]]), float(res.max())

def to_ft(H, pts):
    a = cv2.perspectiveTransform(np.float32([pts]), H)[0]
    return [(round(float(u) - 100, 1), round(420 - float(v), 1)) for u, v in a]

def warp_to_box(img, alpha, H, ppf):
    """Warp a page into a north-up box in site feet at ppf px/ft. Returns (rgba, (xmin, xmax, ymin, ymax))."""
    h, w = img.shape[:2]
    c = to_ft(H, [(0, 0), (w, 0), (w, h), (0, h)])
    xs, ys = [p[0] for p in c], [p[1] for p in c]
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    # ft1px (u, v) -> box px: X = (u - 100 - xmin) * ppf, Y = (ymax - 420 + v) * ppf
    T = np.array([[ppf, 0, -(100 + xmin) * ppf], [0, ppf, (ymax - 420) * ppf], [0, 0, 1]]) @ H
    size = (int(round((xmax - xmin) * ppf)), int(round((ymax - ymin) * ppf)))
    rgb = cv2.warpPerspective(img, T, size, flags=cv2.INTER_AREA)
    a = cv2.warpPerspective(alpha, T, size, flags=cv2.INTER_LINEAR)
    return np.dstack([rgb, a]), (xmin, xmax, ymin, ymax)

def floorplan_alpha(img):
    """Floor plan: white paper see-through, linework and colored marks solid; slide titles/logos/legends masked off."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    a = np.where((g > 225) & (hsv[..., 1] < 25), 0, 255).astype(np.uint8)
    a = cv2.dilate(a, np.ones((2, 2), np.uint8))
    for x0, y0, x1, y1 in [(0, 0, 545, 585), (0, 0, 730, 335), (2040, 0, 2667, 215), (2470, 0, 2667, 1500),
                           (2150, 1380, 2667, 1500), (0, 0, 140, 1500), (760, 20, 1020, 240), (1980, 0, 2667, 300)]:
        a[y0:y1, x0:x1] = 0
    return a

# --- the MEPA layer, in site feet --------------------------------------------------------------------------------
GATE_D = (1491, -236)   # S. Gebhart Church Rd. gate ("Gate D" in the marching KML)
GATE_C = (1172, 374)    # Belvo gate east of the spectator entrance ("Gate C")

def mepa_features(Hp2, Hfp):
    k = 300 / 110  # page-2 points were read off a 110 dpi render
    p2 = lambda pts: to_ft(Hp2, [(x * k, y * k) for x, y in pts])
    fp = lambda pts: to_ft(Hfp, pts)
    F = []  # (folder, name, kind, coords, style, description)
    add = lambda *a: F.append(a)
    D = 'Equipment entrance (MEPA)'
    add(D, 'EQUIPMENT ENTRANCE - S. Gebhart Church Rd. gate (Gate D)', 'point', [GATE_D], 'entrance',
        'The extra entrance for MEPA: equipment trucks, trailers and prop vehicles come in here from S. Gebhart Church Rd. '
        'NO BUSES in. Buses leave by this gate after unloading (Bus Exit), so it is in for trucks, out for buses. '
        '2026: a staffer with barricades and an "Equipment Entrance" sign; "Equipment Only, NO BUSES" sign at the gate.')
    add(D, 'Equipment entrance gate line', 'line', [(1492.3, -220.1), (1489.4, -251.9)], 'entranceLine', 'Same gate as "Gate D" in the marching plan.')
    add(D, 'Truck route in: Gebhart gate to Truck Unload', 'line',
        [GATE_D, (1440, -240), (1380, -228), (1300, -200), (1220, -178)] + p2([(1080, 238), (1010, 238), (900, 218), (800, 218)]),
        'truck', 'From the 2026 map (blue "Truck Entry" and "Truck Unload" arrows): down S. Gebhart Church Rd., in at the gate, then left along the drive below the school.')
    add(D, 'Truck Unload lane', 'line', p2([(1010, 238), (900, 218), (800, 218), (700, 228), (590, 250)]), 'truck',
        'Blue "Truck Unload" lane on the 2026 truck detail. Equipment goes in the Prop/Equipment Entrance (up arrow).')
    add(D, 'Truck Re-Load lane', 'line', p2([(548, 268), (440, 288), (330, 305), (232, 325)]), 'truck',
        'Blue "Truck Re-Load" lane, outside the Prop/Equipment/Tarp Exit by the band room.')
    add(D, 'Truck egress lane (keep clear)', 'line', p2([(1080, 290), (900, 260), (700, 262), (560, 300), (400, 335), (190, 355)]),
        'egress', 'Orange hatched "Egress" lane beside the unload/reload lanes: trucks leave to the left, past the gym. '
        '2026 map shows the trucks heading left from here (Truck Re-load arrow); which gate they leave by isn\'t marked.')
    add(D, 'Semi truck parking', 'poly', p2([(18, 335), (178, 335), (178, 362), (18, 362), (18, 335)]), 'semi', '2026: one semi spot at the left end of the egress lane.')
    add(D, 'Truck Area post (staff + cone + "Equip. Drop Off" sign)', 'point', p2([(815, 225)]), 'post', '2026 staffing map: one person at the truck area.')

    B = 'Buses and spectators (MEPA)'
    add(B, 'BUS ENTRANCE - Belvo gate (Gate C)', 'point', [GATE_C], 'bus',
        '2026: buses come in from Belvo Rd. at the gate right of the spectator entrances. Staffer with barricade and "Bus Entrance" sign.')
    add(B, 'Bus route: Belvo gate, drop off, park, out the Gebhart gate', 'line',
        [(1169.8, 393.9), (1176.4, 299.8), (1282.6, 261.4), (1338.1, 214.8), (1352.3, 162.9), (1287.4, 39.7),
         (1347.9, -180.1), (1358.4, -220.4), GATE_D], 'bus',
        'Same drive as the marching "Lot C Bus Drop Off Path". 2026: "Bus Unload & Parking" in the lot right of the school, "Bus Exit" to S. Gebhart Church Rd.')
    add(B, 'Bus Unload & Parking (lot right of the school)', 'point', [(1400, -60)], 'bus', '2026 map label.')
    add(B, 'Bus Overflow parking (front lot)', 'point', [(215, 300)], 'bus', '2026 map: overflow buses in the upper-left front lot; "Bus Overflow Parking" sign at the far-left Belvo drive.')
    add(B, 'Spectator entrance - far-left Belvo drive (Gate A)', 'point', [(70, 356)], 'spectator', '2026 map: "Spectator" arrow. In the marching plan this is the bus/truck gate.')
    add(B, 'Spectator entrance - Belvo drive (Gate B)', 'point', [(412, 363)], 'spectator', '2026 map: "Spectator" arrow.')
    add(B, 'Spectator parking (Lots A/B)', 'point', [(250, 60)], 'spectator', '')

    I = 'Inside the school (MEPA 2026 floor plan)'
    rooms = [('Main Gym - PERFORM', (836, 1054), 'Performance floor. "FRONT" (judges/audience side) is the top side.'),
             ('Auxiliary Gym - WARM UP A', (509, 636), 'Color guard: warm-up body/equipment. Winds/percussion: Warm Up A.'),
             ('Band Room - TARP (guard) / WARM UP B (winds, percussion)', (1151, 1163), ''),
             ('Commons - CONCESSIONS', (1500, 627), 'Also hospitality/restrooms in the marching plan.'),
             ('Critique', (1364, 445), 'Rooms 215/216 area, off the Commons.'),
             ('Equipment staging area', (1236, 854), 'Winds/percussion map: hallway right of the choir room.'),
             ('Group check-in', (2282, 773), 'Inside the performer entrance, by room 311.')]
    for n, p, d in rooms: add(I, n, 'point', fp([p]), 'room', d)
    doors = [('PERFORMER ENTRANCE (bus drop off)', (2336, 809), 'Performers come in here from the bus drop-off.'),
             ('PROP/EQUIPMENT ENTRANCE (truck unload)', (1751, 1073), 'Props and equipment in, from the Truck Unload lane.'),
             ('PROP/EQUIPMENT/TARP EXIT (truck re-load)', (1109, 1418), 'Out by the band room to the Truck Re-Load lane.'),
             ('SPECTATOR ENTRANCE', (364, 936), 'Left side of the building, from spectator parking.')]
    for n, p, d in doors: add(I, n, 'point', fp([p]), 'door', d)
    return F

STYLES = {  # KML colors are aabbggrr
    'entrance': ('ff00a5ff', 'http://maps.google.com/mapfiles/kml/paddle/orange-stars.png', 1.4),
    'entranceLine': ('ff00a5ff', None, 0), 'truck': ('ffe38a1e', None, 0), 'egress': ('ff0090ff', None, 0),
    'semi': ('ff2f2fd3', None, 0), 'post': ('ffe38a1e', 'http://maps.google.com/mapfiles/kml/shapes/man.png', 1.0),
    'bus': ('ff2f2fd3', 'http://maps.google.com/mapfiles/kml/shapes/bus.png', 1.0),
    'spectator': ('ff3cb44b', 'http://maps.google.com/mapfiles/kml/paddle/grn-circle.png', 1.0),
    'room': ('ffb0279c', 'http://maps.google.com/mapfiles/kml/paddle/purple-square.png', 0.9),
    'door': ('ff00a5ff', 'http://maps.google.com/mapfiles/kml/paddle/orange-blank.png', 1.0),
}
WIDTH = {'entranceLine': 8, 'truck': 5, 'egress': 5, 'semi': 3, 'bus': 5}

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def styles_kml():
    out = []
    for k, (col, icon, sc) in STYLES.items():
        s = f'<Style id="mepa_{k}">'
        if icon: s += f'<IconStyle><color>ffffffff</color><scale>{sc}</scale><Icon><href>{icon}</href></Icon></IconStyle>'
        s += f'<LabelStyle><scale>{0.9 if icon else 0}</scale></LabelStyle><LineStyle><color>{col}</color><width>{WIDTH.get(k, 3)}</width></LineStyle>'
        s += f'<PolyStyle><color>60{col[2:]}</color></PolyStyle></Style>'
        out.append(s)
    return '\n'.join(out)

def coords(pts): return ' '.join('%.7f,%.7f,0' % ll(x, y) for x, y in pts)

def placemarks_kml(F):
    folders = {}
    for folder, name, kind, pts, style, desc in F:
        g = {'point': f'<Point><coordinates>{coords(pts)}</coordinates></Point>',
             'line': f'<LineString><tessellate>1</tessellate><coordinates>{coords(pts)}</coordinates></LineString>',
             'poly': f'<Polygon><outerBoundaryIs><LinearRing><coordinates>{coords(pts)}</coordinates></LinearRing></outerBoundaryIs></Polygon>'}[kind]
        folders.setdefault(folder, []).append(
            f'<Placemark><name>{esc(name)}</name><description>{esc(desc)}</description><styleUrl>#mepa_{style}</styleUrl>{g}</Placemark>')
    return '\n'.join(f'<Folder><name>{esc(f)}</name><open>1</open>\n' + '\n'.join(p) + '\n</Folder>' for f, p in folders.items())

def overlay_kml(name, href, box, visible, opacity, desc):
    xmin, xmax, ymin, ymax = box
    w, s = ll(xmin, ymin); e, n = ll(xmax, ymax)
    return (f'<GroundOverlay><name>{esc(name)}</name><visibility>{visible}</visibility><description>{esc(desc)}</description>'
            f'<color>{opacity:02x}ffffff</color><drawOrder>{5 if "indoor" in href else 3}</drawOrder><Icon><href>{href}</href></Icon>'
            f'<LatLonBox><north>{n:.7f}</north><south>{s:.7f}</south><east>{e:.7f}</east><west>{w:.7f}</west></LatLonBox></GroundOverlay>')

def main():
    tmp = tempfile.mkdtemp()
    o3 = cv2.imread(ORTHO); o1 = cv2.cvtColor(cv2.resize(o3, (o3.shape[1] // 3, o3.shape[0] // 3), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    pages = {'out1': render(OUTDOOR, 1, 300, tmp), 'out2': render(OUTDOOR, 2, 300, tmp),
             'in1': render(INDOOR, 1, 200, tmp), 'in2': render(INDOOR, 2, 200, tmp)}
    H1, n1, r1 = match_aerial(pages['out1'], o1); H2, n2, r2 = match_aerial(pages['out2'], o1)
    Hfp, rf = fit_floorplan()
    print(f'outdoor p1: {n1} matches, {r1:.1f} ft rms; p2: {n2} matches, {r2:.1f} ft rms; floor plan: worst corner {rf:.1f} ft')
    if r1 > 4 or r2 > 4: sys.exit('aerial match is off; check the pages')

    full = lambda im: np.full(im.shape[:2], 255, np.uint8)
    rasters = [  # key, name, page, H, alpha, px/ft, visible, opacity, file type, description
        ('out1', '2026 outdoor traffic map (buses, trucks, spectators)', pages['out1'], H1, full(pages['out1']), 2, 1, 0xd0, 'jpg',
         'Page 1 of "MEPA Miamisburg Outdoor Map 2026". Pages 4-5 (signs, staffed gates) are the same picture with signs; see the placemarks.'),
        ('out2', '2026 truck lanes detail (unload, re-load, egress)', pages['out2'], H2, full(pages['out2']), 4, 0, 0xe0, 'jpg',
         'Page 2 of "MEPA Miamisburg Outdoor Map 2026".'),
        ('indoor_guard', '2026 indoor: color guard flow', pages['in1'], Hfp, floorplan_alpha(pages['in1']), 3, 0, 0xff, 'png',
         'Page 1 of "MEPA Miamisburg Indoor Map 2026", fitted to the roof to about 10 ft.'),
        ('indoor_winds', '2026 indoor: winds/percussion flow', pages['in2'], Hfp, floorplan_alpha(pages['in2']), 3, 1, 0xff, 'png',
         'Page 2 of "MEPA Miamisburg Indoor Map 2026", fitted to the roof to about 10 ft.'),
    ]
    files, overlays, boxes = {}, [], {}
    for key, name, img, H, a, ppf, vis, op, ext, desc in rasters:
        rgba, box = warp_to_box(img, a, H, ppf)
        if ext == 'jpg':  # trim the warp's slivers so no black edge shows
            h, w = img.shape[:2]; tl, tr, br, bl = to_ft(H, [(0, 0), (w, 0), (w, h), (0, h)]); xmin, xmax, ymin, ymax = box
            x0 = int(np.ceil((max(tl[0], bl[0]) - xmin) * ppf)) + 1; x1 = int((min(tr[0], br[0]) - xmin) * ppf) - 1
            y0 = int(np.ceil((ymax - min(tl[1], tr[1])) * ppf)) + 1; y1 = int((ymax - max(bl[1], br[1])) * ppf) - 1
            rgba = rgba[y0:y1, x0:x1]
            box = (xmin + x0 / ppf, xmin + x1 / ppf, ymax - y1 / ppf, ymax - y0 / ppf)
            data = cv2.imencode('.jpg', rgba[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tobytes()
        else:
            data = cv2.imencode('.png', rgba, [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tobytes()
        href = f'files/mepa2026_{key}.{ext}'; files[href] = data; boxes[key] = (rgba, box)
        overlays.append(overlay_kml(name, href, box, vis, op, desc))

    F = mepa_features(H2, Hfp)
    mepa_folder = ('<Folder><name>MEPA 2026 (last year\'s maps)</name><open>1</open>'
                   '<description>From the MEPA Miamisburg Indoor and Outdoor Map 2026 PDFs (booster Drive, MEPA folder), placed on this '
                   'drawing by school/reference/mepa_2026/build_overlay.py. The orange star is the extra entrance for equipment: '
                   'the S. Gebhart Church Rd. gate (Gate D).</description>\n'
                   + styles_kml() + '\n<Folder><name>Last year\'s maps (pictures)</name>\n' + '\n'.join(overlays) + '\n</Folder>\n'
                   + placemarks_kml(F) + '\n</Folder>\n')

    marching = open(MARCHING, encoding='utf-8').read()
    i = marching.rindex('</Document>')
    doc = marching[:i] + mepa_folder + marching[i:]
    doc = doc.replace('<name>North Lot Detailed Competition Paking Planner</name>',
                      '<name>North Lot Detailed Competition Parking Planner + MEPA 2026</name>', 1)
    kmz = os.path.join(KML_DIR, 'MEPA_2026_on_Marching_Plan.kmz')
    with zipfile.ZipFile(kmz, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('doc.kml', doc)
        for k, v in files.items(): z.writestr(k, v)
    layer = ('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document>'
             '<name>MEPA 2026 layer (from last year\'s maps)</name>\n' + styles_kml() + '\n' + placemarks_kml(F) + '\n</Document></kml>\n')
    open(os.path.join(KML_DIR, 'MEPA_2026_layer.kml'), 'w', encoding='utf-8').write(layer)
    print('wrote', os.path.relpath(kmz), f'({os.path.getsize(kmz) // 1024} KB) and school/kml/MEPA_2026_layer.kml')

    # preview: aerial + overlays + marching gates/paths + MEPA layer, 1.5 px/ft
    k = 1.5; X0, X1, Y0, Y1 = -60, 1660, -420, 410
    img = cv2.resize(o3, None, fx=k / 3, fy=k / 3, interpolation=cv2.INTER_AREA)
    P = lambda x, y: (int(round((x + 100) * k)), int(round((420 - y) * k)))
    def paste(key, op):
        rgba, (xmin, xmax, ymin, ymax) = boxes[key]
        w, h = int(round((xmax - xmin) * k)), int(round((ymax - ymin) * k))
        r = cv2.resize(rgba, (w, h), interpolation=cv2.INTER_AREA); x, y = P(xmin, ymax)
        if y < 0: r, h, y = r[-y:], h + y, 0          # the 2026 aerial reaches past the top of the campus aerial
        if x < 0: r, w, x = r[:, -x:], w + x, 0
        h, w = min(h, img.shape[0] - y), min(w, img.shape[1] - x); r = r[:h, :w]
        a = r[..., 3:].astype(float) / 255 * op; reg = img[y:y + h, x:x + w]
        img[y:y + h, x:x + w] = (reg * (1 - a) + r[..., :3] * a).astype(np.uint8)
    paste('out1', 0.55); paste('indoor_winds', 0.85)
    site = json.load(open(os.path.join(SCHOOL, 'site_base.json')))['layers']
    for n, g in site['gates'].items():
        cv2.line(img, P(*g[0]), P(*g[1]), (0, 255, 255), 4); cv2.putText(img, n, P(g[0][0] + 6, g[0][1] + 8), 0, 0.6, (0, 255, 255), 2)
    bgr = lambda c: (int(c[2:4], 16), int(c[4:6], 16), int(c[6:8], 16))
    for folder, name, kind, pts, style, desc in F:
        col = bgr(STYLES[style][0])
        if kind == 'point':
            p = P(*pts[0]); big = style == 'entrance'
            cv2.circle(img, p, 14 if big else 7, (255, 255, 255), -1); cv2.circle(img, p, 14 if big else 7, col, -1 if not big else 5)
            if style in ('entrance', 'door', 'bus'):
                label = name.split(' (')[0].split(' - ')[0] if style != 'entrance' else 'EQUIPMENT ENTRANCE (Gebhart gate)'
                q = (p[0] - (330 if style == 'entrance' else 0) + 10, p[1] + (40 if style == 'entrance' else -10))
                cv2.putText(img, label, q, 0, 0.75 if big else 0.5, (255, 255, 255), 5); cv2.putText(img, label, q, 0, 0.75 if big else 0.5, col, 2)
        else:
            cv2.polylines(img, [np.array([P(*q) for q in pts])], kind == 'poly', col, 4 if style != 'entranceLine' else 8)
    a, b = P(X0, Y1), P(X1, Y0)
    cv2.imwrite(os.path.join(HERE, 'preview.jpg'), img[a[1]:b[1], a[0]:b[0]], [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('wrote school/reference/mepa_2026/preview.jpg')

if __name__ == '__main__':
    main()
