"""Read a SignUpGenius "Download to spreadsheet" export (the .csv, or the same file saved from Numbers as .numbers) into the
items the importers use (sug_status.py, sug_roster.py). One row per spot: a row with a first/last name is a filled spot (Qty =
how many spots that person took), a row without one is an open spot, and "N More Remaining" in the sign-up comment is SUG's own
count of open spots for that slot (Bake Sale Items) and wins over the blank rows beside it. Location = the slot's note (the band, for Band Guides). Nov 3, AA Championships.
.numbers needs the numbers-parser package (pip install numbers-parser). Names stay in memory: callers write counts, or the
encrypted roster, never the export itself. © 2026 Short Guy Studios."""
import csv, os, re

def _rows(path):
    if path.lower().endswith('.numbers'):
        import numbers_parser
        t = numbers_parser.Document(path).sheets[0].tables[0]
        return [['' if v is None else str(v) for v in r] for r in t.rows(values_only=True)]
    with open(path, newline='', encoding='utf-8-sig') as f: return [r for r in csv.reader(f)]

def _hm(s):   # '11/07/2026 06:30 AM' -> ('6:30AM', minutes after 10:00 AM); a date alone -> (None, None)
    m = re.search(r'(\d{1,2}):(\d{2})\s*([AP])M', s or '')
    if not m: return None, None
    h = int(m[1]) % 12 + (12 if m[3] == 'P' else 0)
    return f'{int(m[1])}:{m[2]}{m[3]}M', (h - 10) * 60 + int(m[2])

LINE = re.compile(r'^\d{1,2}/\d{1,2}/\d{4}\s+(?:(\d{1,2}:\d{2}\s*[AP]M)\s*-\s*(\d{1,2}:\d{2}\s*[AP]M)\s*-\s*[A-Z]{2,4}\s+)?(.*)$')

def load(path, base=None):
    rows = _rows(path); head = [h.strip().lower() for h in rows[0]]
    if 'sign up items' in head: return _signups_only(rows, head, base)
    col = lambda *names: next(i for i, h in enumerate(head) if any(h.startswith(n) for n in names))
    c_st, c_en, c_loc, c_q, c_item = col('start'), col('end'), col('location'), col('qty'), col('item')
    c_fn, c_ln, c_sc = col('first'), col('last'), col('sign up comment')
    items, by = [], {}
    for r in rows[1:]:
        r = r + [''] * (len(head) - len(r))
        if not r[c_item].strip(): continue   # footer ("* Sign Ups with no Time Zone")
        a, sa = _hm(r[c_st]); b, sb = _hm(r[c_en]); title = r[c_item].strip(); note = r[c_loc].strip()
        key = (title, sa, sb, note)
        if key not in by:
            if title not in {i['title'] for i in items}: items.append({'title': title, 'slots': []})
            slot = {'time': f'{a} - {b}' if a and b else '', 'start': sa, 'end': sb, 'cap': 0, 'filled': 0, 'note': note, 'names': [], 'firsts': []}
            next(i for i in items if i['title'] == title)['slots'].append(slot); by[key] = slot
        slot = by[key]; name = f'{r[c_fn].strip()} {r[c_ln].strip()}'.strip()
        q = int(float(r[c_q] or 1)); more = re.search(r'(\d+)\s+More Remaining', r[c_sc] or '')
        if name: slot['filled'] += q; slot['cap'] += q; slot['names'].append([name, q]); slot['firsts'].append([r[c_fn].strip(), r[c_ln].strip(), q])
        elif more: slot['more'] = int(more[1])
        else: slot['cap'] += 1
    for it in items:
        for s in it['slots']:   # "N More Remaining" is SUG's own count of open spots: it wins over the blank rows next to it
            if 'more' in s: s['cap'] = s['filled'] + s.pop('more')
        it['slots'].sort(key=lambda s: (s['start'] is not None, s['start'] or 0, s['note']))
    return items

def _signups_only(rows, head, base):
    """SUG's "sign-ups only" export (Nov 6): one row per PERSON (First Name, Last Name, Sign Up Items), each item a line like
    '11/07/2026 9:00AM-1:30PM - EST Concessions (2) - comment'. It has no open spots, sizes or slot locations (the band, for Band
    Guides), so those come from an earlier full export (base = sug_status.py's BASE=<file>): its names are dropped and every slot is
    filled from this file. A slot that isn't in the base is added with its size = who signed up, and reported."""
    if not base: raise SystemExit('This is the sign-ups-only export: give an earlier full export too (BASE=<full export>)')
    items = load(base); added = []
    for it in items:
        for s in it['slots']: s.update(filled=0, names=[], firsts=[])
    titles = sorted({i['title'] for i in items}, key=len, reverse=True)
    c_fn, c_ln, c_it = head.index('first name'), head.index('last name'), head.index('sign up items')
    for r in rows[1:]:
        r = r + [''] * (len(head) - len(r)); fn, ln = r[c_fn].strip(), r[c_ln].strip()
        for line in (r[c_it] or '').split('\n'):
            m = LINE.match(line.strip())
            if not m: continue
            rest = m[3].strip(); title = next((t for t in titles if rest == t or rest.startswith(t + ' ')), None)
            if not title: added.append(f'UNKNOWN JOB: {rest[:40]}'); continue
            q = re.match(r'\s*\((\d+)\)', rest[len(title):]); q = int(q[1]) if q else 1
            a, sa = _hm(m[1]); b, sb = _hm(m[2]); it = next(i for i in items if i['title'] == title)
            slot = next((x for x in it['slots'] if x['start'] == sa and x['end'] == sb), None)
            if slot is None:
                slot = {'time': f'{a} - {b}' if a and b else '', 'start': sa, 'end': sb, 'cap': 0, 'filled': 0, 'note': '', 'names': [], 'firsts': [], 'new': True}
                it['slots'].append(slot); added.append(f'NEW SLOT: {title} {slot["time"] or "all day"}')
            slot['filled'] += q; slot['names'].append([f'{fn} {ln}'.strip(), q]); slot['firsts'].append([fn, ln, q])
    for it in items:
        for s in it['slots']:
            if s.pop('new', False) or s['filled'] > s['cap']: s['cap'] = max(s['cap'], s['filled'])
        it['slots'].sort(key=lambda s: (s['start'] is not None, s['start'] or 0, s['note']))
    for a in added: print('  sug_load:', a)
    return items

def asof_from(path):   # 'AA SUG Nov 3.numbers' -> 'Nov 3'
    m = re.search(r'([A-Z][a-z]{2} \d{1,2})', os.path.basename(path)); return m[1] if m else ''
