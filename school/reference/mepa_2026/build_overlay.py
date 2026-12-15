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

# --- the clean floor plan ------------------------------------------------------------------------------------------
FONT_DIRS = ['/System/Library/Fonts/Supplemental', '/Library/Fonts', '/usr/share/fonts/truetype/dejavu']
def font(size, bold=False):
    from PIL import ImageFont
    for d in FONT_DIRS:
        for n in (['Arial Bold.ttf', 'DejaVuSans-Bold.ttf'] if bold else ['Arial.ttf', 'DejaVuSans.ttf']):
            if os.path.exists(os.path.join(d, n)): return ImageFont.truetype(os.path.join(d, n), size)
    return ImageFont.load_default(size)

def hexrgb(h, a=255): return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)

def clean_floorplan(page, flow, Hfp, ppf=4):
    """Last year's indoor map, redrawn: building outline, show zones, last year's routes, doors, room numbers. North-up, site feet."""
    from PIL import Image, ImageDraw
    FP = json.load(open(os.path.join(HERE, 'floorplan.json')))
    ol = to_ft(Hfp, FP['outline']); m = 20
    xmin, xmax = min(p[0] for p in ol) - m, max(p[0] for p in ol) + m
    ymin, ymax = min(p[1] for p in ol) - m, max(p[1] for p in ol) + m
    W, Hh = int((xmax - xmin) * ppf), int((ymax - ymin) * ppf)
    C = lambda pts: [((x - xmin) * ppf, (ymax - y) * ppf) for x, y in to_ft(Hfp, pts)]
    im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon(C(FP['outline']), fill=(250, 248, 242, 235), outline=(80, 80, 80, 255), width=5)
    for k, z in FP['zones'].items():
        if z.get('winds_only') and flow != 'winds': continue
        d.polygon(C(z['poly']), fill=hexrgb(z.get('fill_' + flow, z['fill']), 215))
    cq = FP['critique']; a = math.radians(cq['angle'])
    ell = [(cq['center'][0] + cq['axes'][0] * math.cos(t) * math.cos(a) - cq['axes'][1] * math.sin(t) * math.sin(a),
            cq['center'][1] + cq['axes'][0] * math.cos(t) * math.sin(a) + cq['axes'][1] * math.sin(t) * math.cos(a))
           for t in np.linspace(0, 2 * math.pi, 48)]
    d.polygon(C(ell), fill=(155, 63, 168, 60), outline=(155, 63, 168, 255), width=4)
    T = np.array([[ppf, 0, -(100 + xmin) * ppf], [0, ppf, (ymax - 420) * ppf], [0, 0, 1]]) @ Hfp
    # hallway and room walls: the plan's dark linework, minus its text (OCR'd word boxes keep only vertical wall runs),
    # inside the building but not inside the show zones (those are redrawn)
    hsv = cv2.cvtColor(page, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(page, cv2.COLOR_BGR2GRAY)
    wall = ((g < 160) & (hsv[..., 1] < 70)).astype(np.uint8)
    vert = cv2.morphologyEx(wall, cv2.MORPH_OPEN, np.ones((31, 1), np.uint8))
    for x0, y0, x1, y1 in FP['erase_text']: wall[y0:y1, x0:x1] = vert[y0:y1, x0:x1]
    for x0, y0, x1, y1 in FP['mask_text']: wall[y0:y1, x0:x1] = 0
    bm = np.zeros(g.shape, np.uint8); cv2.fillPoly(bm, [np.int32(FP['outline'])], 1); wall &= cv2.dilate(bm, np.ones((9, 9), np.uint8))
    for z in FP['zones'].values():
        zm = np.zeros(g.shape, np.uint8); cv2.fillPoly(zm, [np.int32(z['poly'])], 1); wall[cv2.erode(zm, np.ones((15, 15), np.uint8)) > 0] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(wall, connectivity=8)
    ok = np.zeros(n, bool); ok[1:] = (np.maximum(st[1:, 2], st[1:, 3]) >= 45) & (st[1:, cv2.CC_STAT_AREA] >= 80)
    wa = cv2.warpPerspective(ok[lab].astype(np.uint8) * 255, T, (W, Hh), flags=cv2.INTER_LINEAR)
    im = Image.alpha_composite(im, Image.fromarray(np.dstack([np.full((Hh, W, 3), 105, np.uint8), wa]), 'RGBA')); d = ImageDraw.Draw(im)
    # last year's routes: the small saturated marks (dashes, small arrows) on the page; boxes, big arrows, logos and text are left out
    hsv = cv2.cvtColor(page, cv2.COLOR_BGR2HSV)
    sat = ((hsv[..., 1] > 80) & (hsv[..., 2] > 45)).astype(np.uint8)
    for x0, y0, x1, y1 in FP['mask_text']: sat[y0:y1, x0:x1] = 0
    for z in FP['zones'].values():  # what's left of last year's label boxes; the zones are redrawn
        zm = np.zeros(sat.shape, np.uint8); cv2.fillPoly(zm, [np.int32(z['poly'])], 1); sat[cv2.dilate(zm, np.ones((41, 41), np.uint8)) > 0] = 0
    (cx, cy), (ax, ay) = cq['center'], cq['axes']; sat[int(cy - ay - 40):int(cy + ay + 85), int(cx - ax - 20):int(cx + ax + 20)] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(sat, connectivity=8)
    ok = np.zeros(n, bool); ok[1:] = (st[1:, cv2.CC_STAT_AREA] < 900) & (np.maximum(st[1:, 2], st[1:, 3]) < 70) & (st[1:, cv2.CC_STAT_AREA] > 45)
    inside = np.zeros(sat.shape, np.uint8); cv2.fillPoly(inside, [np.int32(FP['outline'])], 1)
    inside = cv2.dilate(inside, np.ones((61, 61), np.uint8))
    rmask = (ok[lab] & (inside > 0)).astype(np.uint8) * 255
    rmask = cv2.dilate(rmask, np.ones((2, 2), np.uint8))
    rgb = cv2.warpPerspective(page, T, (W, Hh), flags=cv2.INTER_LINEAR)
    al = cv2.warpPerspective(rmask, T, (W, Hh), flags=cv2.INTER_LINEAR)
    routes = Image.fromarray(np.dstack([rgb[..., ::-1], al]), 'RGBA')
    im = Image.alpha_composite(im, routes); d = ImageDraw.Draw(im)
    fr = font(int(6 * ppf))
    for r in FP['rooms']:
        (x, y), = C([r['at']]); d.text((x, y), r['n'], font=fr, fill=(70, 70, 70, 255), anchor='mm')
    for t1, t2, x, y, sc in FP['labels']['both'] + FP['labels'][flow]:
        (cx, cy), = C([(x, y)]); f1 = font(int(11 * ppf * sc), True); f2 = font(int(9 * ppf * sc), True)
        if t2:
            d.text((cx, cy - 5 * ppf * sc), t1, font=f1, fill=(25, 25, 25, 255), anchor='mm', stroke_width=3, stroke_fill=(255, 255, 255, 200))
            d.text((cx, cy + 6 * ppf * sc), t2, font=f2, fill=(25, 25, 25, 255), anchor='mm', stroke_width=3, stroke_fill=(255, 255, 255, 200))
        else:
            d.text((cx, cy), t1, font=f1, fill=(25, 25, 25, 255), anchor='mm', stroke_width=3, stroke_fill=(255, 255, 255, 200))
    fd = font(int(7 * ppf), True)
    for dr in FP['doors']:
        (x, y), = C([dr['at']]); dx, dy = dr['dir']; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L  # page px: y down, same as canvas
        L = 14 * ppf; tail = (x - dx * L, y - dy * L)
        d.line([tail, (x, y)], fill=(245, 130, 0, 255), width=int(2.2 * ppf))
        px, py = -dy, dx; hw = 4 * ppf
        d.polygon([(x + dx * 3 * ppf, y + dy * 3 * ppf), (x - dx * hw + px * hw, y - dy * hw + py * hw), (x - dx * hw - px * hw, y - dy * hw - py * hw)], fill=(245, 130, 0, 255))
        if not dr['name'].startswith('Gym'):
            d.text((tail[0] - dx * 4 * ppf, tail[1] - dy * 4 * ppf), dr['name'], font=fd, fill=(200, 90, 0, 255),
                   anchor='mm', stroke_width=4, stroke_fill=(255, 255, 255, 230))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA), (xmin, xmax, ymin, ymax)

# --- the MEPA layer, in site feet --------------------------------------------------------------------------------
# Jarrett, Dec 14: use our Gate A-E names (we have signs for them, ours or football's).
GATE = {'A': (70, 356), 'B': (412, 363), 'C': (1172, 374), 'D': (1491, -236), 'E': (1410, -1268)}
BELVO_Y, GEBHART_X = 395, 1546   # road center lines in site feet (Belvo Rd. along the top, S. Gebhart Church Rd. on the right)

def mepa_features(Hp2, Hfp):
    k = 300 / 110  # page-2 points were read off a 110 dpi render
    p2 = lambda pts: to_ft(Hp2, [(x * k, y * k) for x, y in pts])
    fp = lambda pts: to_ft(Hfp, pts)
    n9 = json.load(open(os.path.join(KML_DIR, 'kml_n9.json')))
    F = []  # (folder, name, kind, coords, style, description)
    add = lambda *a: F.append(a)
    G = 'Gates (MEPA)'
    add(G, 'Gate D - EQUIPMENT ENTRANCE (S. Gebhart Church Rd.)', 'point', [GATE['D']], 'entrance',
        'The extra entrance for MEPA. Equipment in: each group usually brings one box truck or one pickup with an enclosed trailer. '
        'Buses OUT after drop-off. No buses in. So Gate D carries trucks in and buses out at the same time: staff it. '
        '2026: a staffer with barricades and an "Equipment Entrance" sign, plus "Equipment Only, NO BUSES".')
    add(G, 'Gate D line', 'line', [(1492.3, -220.1), (1489.4, -251.9)], 'entranceLine', '')
    add(G, 'Gate C - BUS ENTRANCE (Belvo Rd.)', 'point', [GATE['C']], 'bus',
        'Every bus comes in here, drops performers at the Performer Entrance, and leaves by Gate D. 2026: staffer, barricade, "Bus Entrance" sign.')
    add(G, 'Gate A - bus parking', 'point', [GATE['A']], 'bus',
        'Buses that stay come back in here (from Gate D: S. Gebhart Church Rd. up to Belvo Rd., left to Gate A) and park in Lot A. '
        'On the 2026 map this was a spectator drive and the front lot was "Bus Overflow".')
    add(G, 'Gate B - spectators', 'point', [GATE['B']], 'spectator', 'Spectator parking, Lots A/B (2026 map: "Spectator").')

    D = 'Equipment: Gate D, unload, re-load (MEPA)'
    add(D, 'Truck route in: Gate D to Truck Unload', 'line',
        [GATE['D'], (1440, -240), (1380, -228), (1300, -200), (1220, -178)] + p2([(1080, 238), (1010, 238), (900, 218), (800, 218)]),
        'truck', 'In at Gate D, then left along the drive below the school to the Truck Unload lane (2026 map).')
    add(D, 'Truck Unload lane', 'line', p2([(1010, 238), (900, 218), (800, 218), (700, 228), (590, 250)]), 'truck',
        'Equipment goes in the Prop/Equipment Entrance (2026 truck detail).')
    add(D, 'Truck Re-Load lane', 'line', p2([(548, 268), (440, 288), (330, 305), (232, 325)]), 'truck',
        'Outside the Prop/Equipment/Tarp Exit by the band room (2026 truck detail).')
    add(D, 'Truck egress lane (keep clear)', 'line', p2([(1080, 290), (900, 260), (700, 262), (560, 300), (400, 335), (190, 355)]),
        'egress', 'Orange hatched "Egress" lane beside the unload/re-load lanes (2026). Where trucks wait between unload and re-load, '
                  'and which gate they leave by, isn\'t on the 2026 map: to decide.')
    add(D, 'Semi truck parking', 'poly', p2([(18, 335), (178, 335), (178, 362), (18, 362), (18, 335)]), 'semi', '2026: one semi spot.')
    add(D, 'Truck Area post (staff + cone + "Equip. Drop Off" sign)', 'point', p2([(815, 225)]), 'post', '2026: one person. MEPA asks for 2-3 at the loading dock.')
    for i in range(1, 13):
        add(D, f'Lot C stall {i}', 'poly', n9[f'Bus Lane {i}'], 'stall', '')
    add(D, 'Lot C: 12 painted stalls', 'point', [(1365, 0)], 'stall',
        'The marching KML\'s 12 stalls (~82 ft x 14 ft). Each holds one bus, OR one pickup + trailer, OR two box trucks nose to tail. '
        'Not enough for every group\'s bus and truck; the 2026 plan to park buses here is out.')

    B = 'Buses (MEPA)'
    add(B, 'Bus route: Gate C, drop off, out Gate D', 'line',
        [(1169.8, 393.9), (1176.4, 299.8), (1282.6, 261.4), (1338.1, 214.8), (1352.3, 162.9), (1287.4, 39.7),
         (1347.9, -180.1), (1358.4, -220.4), GATE['D']], 'bus',
        'Every bus: in Gate C, drop performers at the Performer Entrance, out Gate D. Same drive as the marching "Lot C Bus Drop Off Path".')
    add(B, 'Bus drop-off at the Performer Entrance', 'point', fp([(2420, 860)]), 'bus', 'Drop off and keep moving; no parking on this drive.')
    add(B, 'Buses that stay: Gate D around to Gate A', 'line',
        [GATE['D'], (GEBHART_X, -238), (GEBHART_X, BELVO_Y), (GATE['A'][0], BELVO_Y), GATE['A'], (69, 300)], 'busPark',
        'Out Gate D, up S. Gebhart Church Rd., left on Belvo Rd., in at Gate A, park in Lot A. On public roads, so no staff needed '
        'on the way, but it puts every staying bus through the Belvo/Gebhart light.')
    add(B, 'Bus parking: Lot A', 'point', [(215, 290)], 'bus',
        'Front lot inside Gate A (2026 "Bus Overflow"). Marching lanes: about 213 ft each, 6 lanes, so roughly 25-30 buses single file. '
        'At pick-up, buses may come back through Gate C to the drop-off (2026 how-to).')
    add(B, 'Spectator parking (Lots A/B)', 'point', [(250, 60)], 'spectator', 'Through Gate B (and A if buses don\'t fill it).')

    I = 'Inside the school (MEPA 2026 floor plan)'
    rooms = [('Main Gym - PERFORM', (836, 1054), '"FRONT" (judges, audience) is the top side. MEPA tabulation at the top of the seating; sound table by the gym entrance.'),
             ('Auxiliary Gym - WARM UP', (509, 636), 'Color guard: warm-up body/equipment. Winds/percussion: Warm Up A.'),
             ('Band Room - TARP (guard) / WARM UP B (winds, percussion)', (1151, 1163), ''),
             ('Commons - CONCESSIONS', (1500, 627), 'MEPA merchandise on the right-hand wall coming in (2025-26 how-to).'),
             ('Critique', (1364, 445), 'Rooms 215/216, off the Commons.'),
             ('Equipment staging area', (1236, 854), 'Winds/percussion: hallway right of the choir room.'),
             ('Group check-in', (2282, 773), 'Inside the Performer Entrance, by room 311.'),
             ('Hospitality - Viking Conference Room', (790, 830), 'Judges and MEPA staff only (2026 how-to).')]
    for n, p, d in rooms: add(I, n, 'point', fp([p]), 'room', d)
    doors = [('Performer Entrance (bus drop-off)', (2360, 810), 'From the Gate C bus drop-off.'),
             ('Prop/Equipment Entrance (Truck Unload)', (1770, 1030), 'From the Truck Unload lane.'),
             ('Prop/Equipment/Tarp Exit (Truck Re-Load)', (1110, 1360), 'To the Truck Re-Load lane.'),
             ('Spectator Entrance', (390, 940), 'From spectator parking, Lots A/B.')]
    for n, p, d in doors: add(I, n, 'point', fp([p]), 'door', d)
    FPJ = json.load(open(os.path.join(HERE, 'floorplan.json')))
    for r in FPJ['rooms']: add('Room numbers', r['n'], 'point', fp([r['at']]), 'roomNo', '')
    return F

STYLES = {  # KML colors are aabbggrr
    'entrance': ('ff00a5ff', 'http://maps.google.com/mapfiles/kml/paddle/orange-stars.png', 1.4),
    'entranceLine': ('ff00a5ff', None, 0), 'truck': ('ffe38a1e', None, 0), 'egress': ('ff0090ff', None, 0),
    'semi': ('ff2f2fd3', None, 0), 'post': ('ffe38a1e', 'http://maps.google.com/mapfiles/kml/shapes/man.png', 1.0),
    'bus': ('ff2f2fd3', 'http://maps.google.com/mapfiles/kml/shapes/bus.png', 1.0),
    'spectator': ('ff3cb44b', 'http://maps.google.com/mapfiles/kml/paddle/grn-circle.png', 1.0),
    'room': ('ffb0279c', 'http://maps.google.com/mapfiles/kml/paddle/purple-square.png', 0.9),
    'door': ('ff00a5ff', 'http://maps.google.com/mapfiles/kml/paddle/orange-blank.png', 1.0),
    'busPark': ('ff2f2fd3', None, 0), 'stall': ('ffe38a1e', 'http://maps.google.com/mapfiles/kml/paddle/blu-blank.png', 0.8),
    'roomNo': ('ff555555', 'http://maps.google.com/mapfiles/kml/shapes/placemark_circle.png', 0.4),
}
WIDTH = {'entranceLine': 8, 'truck': 5, 'egress': 5, 'semi': 3, 'bus': 5, 'busPark': 4, 'stall': 2}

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
    return '\n'.join(f'<Folder><name>{esc(f)}</name>' + ('<visibility>0</visibility>' if f == 'Room numbers' else '<open>1</open>') + '\n'
                     + '\n'.join(p.replace('<Placemark>', '<Placemark><visibility>0</visibility>') if f == 'Room numbers' else p for p in ps) + '\n</Folder>'
                     for f, ps in folders.items())

def overlay_kml(name, href, box, visible, opacity, desc):
    xmin, xmax, ymin, ymax = box
    w, s = ll(xmin, ymin); e, n = ll(xmax, ymax)
    return (f'<GroundOverlay><name>{esc(name)}</name><visibility>{visible}</visibility><description>{esc(desc)}</description>'
            f'<color>{opacity:02x}ffffff</color><drawOrder>{5 if "indoor" in href else 3}</drawOrder><Icon><href>{href}</href></Icon>'
            f'<LatLonBox><north>{n:.7f}</north><south>{s:.7f}</south><east>{e:.7f}</east><west>{w:.7f}</west></LatLonBox></GroundOverlay>')

def legend(flow):
    FP = json.load(open(os.path.join(HERE, 'floorplan.json')))
    return 'Route colors: ' + '; '.join(f'{c}: {t}' for c, t in FP['route_legend'][flow]) + '.'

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
        ('out1', '2026 outdoor traffic map (buses, trucks, spectators)', pages['out1'], H1, full(pages['out1']), 2, 0, 0xd0, 'jpg',
         'Page 1 of "MEPA Miamisburg Outdoor Map 2026", for reference: the 2027 bus plan (MEPA folder) replaces its bus parking. Pages 4-5 (signs, staffed gates) are the same picture with signs; see the placemarks.'),
        ('out2', '2026 truck lanes detail (unload, re-load, egress)', pages['out2'], H2, full(pages['out2']), 4, 0, 0xe0, 'jpg',
         'Page 2 of "MEPA Miamisburg Outdoor Map 2026".'),
        ('indoor_guard_clean', '2026 indoor, cleaned: color guard flow', None, Hfp, 'guard', 4, 0, 0xff, 'png',
         'Last year\'s color guard flow, redrawn: building outline, show areas, the 2026 routes, doors, room numbers. ' + legend('guard')),
        ('indoor_winds_clean', '2026 indoor, cleaned: winds/percussion flow', None, Hfp, 'winds', 4, 1, 0xff, 'png',
         'Last year\'s winds/percussion flow, redrawn. ' + legend('winds')),
        ('indoor_guard', '2026 indoor, original slide: color guard flow', pages['in1'], Hfp, floorplan_alpha(pages['in1']), 3, 0, 0xff, 'png',
         'Page 1 of "MEPA Miamisburg Indoor Map 2026", as drawn, fitted to the roof to about 10 ft.'),
        ('indoor_winds', '2026 indoor, original slide: winds/percussion flow', pages['in2'], Hfp, floorplan_alpha(pages['in2']), 3, 0, 0xff, 'png',
         'Page 2 of "MEPA Miamisburg Indoor Map 2026", as drawn, fitted to the roof to about 10 ft.'),
    ]
    files, overlays, boxes = {}, [], {}
    for key, name, img, H, a, ppf, vis, op, ext, desc in rasters:
        if img is None: rgba, box = clean_floorplan(pages['in1' if a == 'guard' else 'in2'], a, H, ppf)
        else: rgba, box = warp_to_box(img, a, H, ppf)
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

    # preview: plain aerial + clean floor plan + the MEPA layer, 1.5 px/ft
    from PIL import Image, ImageDraw
    k = 1.5; X0, X1, Y0, Y1 = -60, 1660, -420, 410
    img = cv2.resize(o3, None, fx=k / 3, fy=k / 3, interpolation=cv2.INTER_AREA)
    img = (img * 0.8 + 255 * 0.2).astype(np.uint8)
    P = lambda x, y: (round((x + 100) * k), round((420 - y) * k))
    def paste(key, op):
        rgba, (xmin, xmax, ymin, ymax) = boxes[key]
        w, h = int(round((xmax - xmin) * k)), int(round((ymax - ymin) * k))
        r = cv2.resize(rgba, (w, h), interpolation=cv2.INTER_AREA); x, y = P(xmin, ymax)
        a = r[..., 3:].astype(float) / 255 * op; reg = img[y:y + h, x:x + w]
        img[y:y + h, x:x + w] = (reg * (1 - a) + r[..., :3] * a).astype(np.uint8)
    paste('indoor_winds_clean', 1.0)
    im = Image.fromarray(img[..., ::-1]).convert('RGBA'); d = ImageDraw.Draw(im)
    rgb = lambda c: (int(c[6:8], 16), int(c[4:6], 16), int(c[2:4], 16), 255)
    def dashed(pts, col, w, on=18, off=12):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); t = 0
            while t < L:
                t1 = min(t + on, L); d.line([(x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L), (x0 + (x1 - x0) * t1 / L, y0 + (y1 - y0) * t1 / L)], fill=col, width=w); t = t1 + off
    def arrow(pts, col, w):
        (x0, y0), (x1, y1) = pts[-2], pts[-1]; L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L; s_ = 3.2 * w
        d.polygon([(x1 + ux * s_ * 0.6, y1 + uy * s_ * 0.6), (x1 - ux * s_ - uy * s_ * 0.6, y1 - uy * s_ + ux * s_ * 0.6), (x1 - ux * s_ + uy * s_ * 0.6, y1 - uy * s_ - ux * s_ * 0.6)], fill=col)
    for folder, name, kind, pts, style, desc in F:
        if style in ('roomNo', 'room', 'door', 'post') or kind == 'point': continue
        q = [P(*v) for v in pts]; col = rgb(STYLES[style][0])
        if kind == 'poly': d.polygon(q, outline=col, width=3)
        elif style == 'busPark': dashed(q, col, 6); arrow(q, col, 6)
        elif style == 'entranceLine': d.line(q, fill=col, width=10)
        else: d.line(q, fill=col, width=6 if style in ('bus', 'truck') else 5, joint='curve'); arrow(q, col, 6) if style in ('bus', 'truck') else None
    fb, fm, fs = font(30, True), font(22, True), font(19)
    def label(xy, text, col, f=fm, anchor='mm'):
        d.text(xy, text, font=f, fill=col, anchor=anchor, stroke_width=5, stroke_fill=(255, 255, 255, 235))
    for g, (x, y) in GATE.items():
        if g == 'E': continue
        p = P(x, y); d.ellipse([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], fill=(255, 214, 0, 255), outline=(40, 40, 40, 255), width=3)
        d.text(p, g, font=fb, fill=(20, 20, 20, 255), anchor='mm')
    label(P(1505, -275), 'Gate D: EQUIPMENT IN, buses out', (220, 110, 0, 255), fb, anchor='rm')
    label(P(1172, 330), 'Gate C: every bus in', (200, 30, 30, 255))
    label(P(70, 320), 'Gate A: buses that stay', (200, 30, 30, 255), anchor='lm')
    label(P(412, 330), 'Gate B: spectators', (40, 140, 60, 255), anchor='lm')
    label(P(215, 260), 'Bus parking: Lot A', (200, 30, 30, 255), fb, anchor='mm')
    label(P(1390, 190), 'Lot C: 12 stalls', (30, 110, 200, 255), fm)
    label(P(1262, 75), 'bus drop-off', (200, 30, 30, 255), fs)
    label(P(1000, -205), 'Truck Unload', (30, 110, 200, 255), fs); label(P(700, -238), 'Re-Load / egress', (30, 110, 200, 255), fs)
    label(P(800, 375), 'Belvo Rd.  <  buses that stay go around  <', (200, 30, 30, 255), fs)
    label(P(1535, 120), 'S. Gebhart Church Rd.', (200, 30, 30, 255), fs, anchor='rm')
    # legend, bottom left
    lx, ly = P(-50, -285); d.rectangle([lx, ly, lx + 1060, ly + 200], fill=(255, 255, 255, 230), outline=(80, 80, 80, 255), width=2)
    rows = [('bus', 'Every bus: in Gate C, drop off at the Performer Entrance, out Gate D'),
            ('busPark', 'Buses that stay: up Gebhart, left on Belvo, in Gate A, park in Lot A'),
            ('truck', 'Equipment (1 box truck or pickup + trailer per group): in Gate D, Truck Unload, Re-Load'),
            ('egress', 'Egress lane: keep clear'), ('stall', 'Lot C stalls: each 1 bus, OR 1 pickup + trailer, OR 2 box trucks')]
    for i, (st_, t) in enumerate(rows):
        y = ly + 25 + i * 37; col = rgb(STYLES[st_][0])
        if st_ == 'busPark': dashed([(lx + 15, y), (lx + 85, y)], col, 6)
        elif st_ == 'stall': d.rectangle([lx + 25, y - 10, lx + 75, y + 10], outline=col, width=3)
        else: d.line([(lx + 15, y), (lx + 85, y)], fill=col, width=6)
        d.text((lx + 100, y), t, font=fs, fill=(25, 25, 25, 255), anchor='lm')
    img = np.array(im.convert('RGB'))[..., ::-1]
    a, b = P(X0, Y1), P(X1, Y0)
    cv2.imwrite(os.path.join(HERE, 'preview.jpg'), img[a[1]:b[1], a[0]:b[0]], [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('wrote school/reference/mepa_2026/preview.jpg')

if __name__ == '__main__':
    main()
