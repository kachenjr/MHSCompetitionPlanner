"""The MEPA site map for an indoor event's website, from the MEPA map layer (build_overlay.py's KMZ).
usage: .venv/bin/python school/reference/mepa_2026/gen_event_map.py <event-id> [--flow guard|winds]
reads   school/kml/MEPA_2026_on_Marching_Plan.kmz   gates, truck and bus routes, Lot C stalls, the inside of the school (placemarks),
                                                    and the cleaned indoor floor plan (a north-up picture)
        school/site_base.json                       the campus aerial and its transform (site feet)
writes  events/<id>/app/site.json                  the school's base map with no units yet (the schedule fills them in later)
        events/<id>/app/mepa_map.json              areas, routes and points in site feet, plus where the floor plan picture goes
        events/<id>/public/map/indoor_<flow>.webp  the floor plan picture, sized for the site's map
Site feet: x = (lon - lon0) * ftPerDegLon, y = (lat - lat0) * ftPerDegLat (the same as every other layer). © 2026 Short Guy Studios."""
import io, json, os, re, sys, zipfile, html
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if not args: sys.exit(__doc__)
EID = args[0]; FLOW = sys.argv[sys.argv.index('--flow') + 1] if '--flow' in sys.argv else 'guard'
EV = f'{ROOT}/events/{EID}'; CFG = json.load(open(f'{EV}/event.json'))
BASE = json.load(open(f'{ROOT}/school/site_base.json')); G = BASE['geo']
ft = lambda lon, lat: [round((lon - G['lon0']) * G['ftPerDegLon'], 1), round((lat - G['lat0']) * G['ftPerDegLat'], 1)]

kmz = zipfile.ZipFile(f'{ROOT}/school/kml/MEPA_2026_on_Marching_Plan.kmz'); doc = kmz.read('doc.kml').decode()
# what each KML style means on the site's map: (color, kind)
STYLE = {'mepa_entrance': ('#ff9f1c', 'gate'), 'mepa_entranceLine': ('#ff9f1c', 'gate'), 'mepa_truck': ('#1e8ae3', 'truck'),
         'mepa_egress': ('#ff9000', 'truck'), 'mepa_semi': ('#d32f2f', 'truck'), 'mepa_post': ('#1e8ae3', 'post'),
         'mepa_bus': ('#e63946', 'bus'), 'mepa_busPark': ('#e63946', 'bus'), 'mepa_spectator': ('#3cb44b', 'spectator'),
         'mepa_room': ('#b07cff', 'room'), 'mepa_door': ('#ff9f1c', 'door'), 'mepa_stall': ('#1e8ae3', 'stall')}
def coords(s): return [ft(float(a), float(b)) for a, b, *_ in (c.split(',') for c in s.split())]
def clean(s): return html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()
areas, routes, points = [], [], []
for m in re.finditer(r'<Placemark>(.*?)</Placemark>', doc, re.S):
    b = m.group(1); name = clean(re.search(r'<name>(.*?)</name>', b, re.S).group(1))
    st = (re.search(r'<styleUrl>#(.*?)</styleUrl>', b) or [None, ''])[1]
    if st == 'mepa_roomNo' or st not in STYLE: continue   # room numbers are on the floor plan picture already
    color, kind = STYLE[st]; desc = clean((re.search(r'<description>(.*?)</description>', b, re.S) or [None, ''])[1])
    pts = coords(re.search(r'<coordinates>(.*?)</coordinates>', b, re.S).group(1))
    item = {'name': name, 'kind': kind, 'color': color, 'note': desc}
    if '<Polygon>' in b: areas.append({**item, 'pts': pts})
    elif '<LineString>' in b: routes.append({**item, 'pts': pts})
    else: points.append({**item, 'at': pts[0]})

# the cleaned floor plan: a north-up picture, so its box in site feet is two corners
ov = re.search(rf'<GroundOverlay><name>[^<]*cleaned: {"color guard" if FLOW == "guard" else "winds"}[^<]*</name>.*?<href>(.*?)</href>.*?'
               r'<north>(.*?)</north><south>(.*?)</south><east>(.*?)</east><west>(.*?)</west>', doc, re.S)
href, n, s, e, w = ov.groups(); x0, y1 = ft(float(w), float(n)); x1, y0 = ft(float(e), float(s))
im = Image.open(io.BytesIO(kmz.read(href))).convert('RGBA')
S = BASE['map']['S']; width = round((x1 - x0) * S * 2)   # 2x the aerial's own resolution, so it stays sharp when zoomed in
im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
os.makedirs(f'{EV}/public/map', exist_ok=True); img = f'map/indoor_{FLOW}.webp'
im.save(f'{EV}/public/{img}', 'WEBP', quality=82, method=6)

MAP = {'note': 'MEPA site map (school/reference/mepa_2026/gen_event_map.py). Site feet; colors by what moves there.',
       'indoor': {'img': img, 'box': [x0, y0, x1, y1], 'flow': FLOW}, 'areas': areas, 'routes': routes, 'points': points}
json.dump(MAP, open(f'{EV}/app/mepa_map.json', 'w'), indent=1)
SITE = {k: v for k, v in BASE.items() if k != 'note'}
SITE.update({'title': CFG['name'], 'date': CFG['day'], 'plan': 'MEPA site map (no units yet)', 'version': EID, 'bays': [], 'parkBays': [], 'bands': [],
             'spectators': {'regularDay': 0, 'regularEvening': 0, 'handicap': 0, 'lateOpens': None, 'awards': [0, 0]}})
json.dump(SITE, open(f'{EV}/app/site.json', 'w'), separators=(',', ':'))
print(f'{EID}: {len(areas)} areas, {len(routes)} routes, {len(points)} points; floor plan {im.width}x{im.height} px, '
      f'{os.path.getsize(f"{EV}/public/{img}") // 1000} kB; box x {x0}..{x1}, y {y0}..{y1} ft')
