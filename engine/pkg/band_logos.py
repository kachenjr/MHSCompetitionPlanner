"""Band logos for the field: crop the emblem out of each 3x3 social card (900x900, in performance order) and
make its background see-through. Writes site/public/logos/<slug>.png. Usage: python band_logos.py <cards dir>
Card order = performance order of the bands in site.json plus the exhibitions that have a card (EXHIBITION_CARDS)."""
import json, re, sys, os
from collections import deque
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'site', 'public', 'logos')   # both apps serve site/public
EXHIBITION_CARDS = [('Lakota West Football Band', 375)]   # exhibitions with a card; the MS/elementary guards have none
slug = lambda s: re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')

def emblem(path, size=320):
    im = Image.open(path).convert('RGB'); W, H = im.size
    box = (int(W * .22), int(H * .17), int(W * .78), int(H * .60))   # above the school name, clear of the corner stripe
    c = im.crop(box).convert('RGBA'); w, h = c.size; px = c.load()
    bg = im.getpixel((W // 2, int(H * .62)))   # card colour, just above the school name
    near = lambda p: sum(abs(p[i] - bg[i]) for i in range(3)) < 60
    # flood the card colour in from the edges, so white inside a logo stays white
    seen = set(); q = deque((x, y) for x in range(w) for y in (0, h - 1)); q.extend((x, y) for y in range(h) for x in (0, w - 1))
    while q:
        x, y = q.popleft()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h): continue
        seen.add((x, y))
        if not near(px[x, y]): continue
        px[x, y] = (0, 0, 0, 0); q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    for y in range(h):   # the coloured corner stripe: everything left of its diagonal edge
        edge = W * .37 - .49 * (box[1] + y) * W / H - box[0]   # measured: x = 312 - 0.49y on a 900px card, plus margin
        for x in range(max(0, min(w, int(edge) + 1))): px[x, y] = (0, 0, 0, 0)
    bb = c.getbbox()
    c = c.crop(bb) if bb else c
    c.thumbnail((size, size), Image.LANCZOS)
    return c

def main(src):
    site = json.load(open(os.path.join(ROOT, 'site', 'src', 'data', 'site.json')))
    order = sorted([(b['perform'], b['name']) for b in site['bands']] + [(t, n) for n, t in EXHIBITION_CARDS])
    cards = sorted([f for f in os.listdir(src) if f.endswith('.png')], key=lambda f: int(re.sub(r'\D', '', f)))
    if len(cards) != len(order): sys.exit(f'{len(cards)} cards but {len(order)} performances')
    os.makedirs(OUT, exist_ok=True)
    for (t, name), f in zip(order, cards):
        e = emblem(os.path.join(src, f)); e.save(os.path.join(OUT, slug(name) + '.png'), optimize=True)
        print(f'{f:>7} -> {slug(name)}.png {e.size}')

if __name__ == '__main__': main(sys.argv[1])
