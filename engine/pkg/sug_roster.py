"""Who signed up for what, from SUG's "Print SignUp View" PDF export (or, AA Nov 3, its spreadsheet export), for Control's Sign-ups tab.
   python3 sug_roster.py <export.pdf | export.csv | export.numbers> [../internal] [PASSPHRASE]
Names only (no emails or phone numbers). The internal site's files are public, so the roster is written ENCRYPTED to
<internal>/src/data/roster.enc.json (AES-GCM, key = PBKDF2-SHA256 of the passphrase, default: the control code word from
site/amplify/backend.ts). Control unlocks it with its own sign-in code word; anyone else just sees a locked box.
Keep the PDF itself out of git: it has everyone's email."""
import base64, json, os, re, subprocess, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

PDF = sys.argv[1]; INTERNAL = sys.argv[2] if len(sys.argv) > 2 else '../internal'
PASS = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else re.search(r"control:\s*'(\w+)'", open('../site/amplify/backend.ts').read())[1]
SHEET = PDF.lower().endswith(('.numbers', '.csv'))   # AA (Nov 3): the spreadsheet export instead of the PDF (sug_load.py)
if SHEET:
    import sug_load; asof = sug_load.asof_from(PDF); raw = []
else:
    txt = subprocess.run(['pdftotext', '-layout', PDF, '-'], capture_output=True, text=True, check=True).stdout
    asof = (re.search(r'^(\d+/\d+/\d+, [\d:]+ [AP]M)', txt, re.M) or [None, ''])[1]
    raw = [l for l in txt.split('\n') if l.strip() and not l.startswith('https://') and 'Print SignUp View' not in l and 'Dates are in' not in l]
SLOT = re.compile(r'^\s{2,6}((\d{1,2}:\d{2}[AP]M - \d{1,2}:\d{2}[AP]M)\s*)?\((\d+)\)\s+Name:\s*(.*?)\s+Email:')
NAME = re.compile(r'^\s{20,}Name:\s*(.*?)\s+Email:')
NOHYPHEN = ('Concessions Grill', 'Parking Leads', 'Judges Hospitality', 'Score Tabulator', 'Field Manager', 'Hall/Gym Monitor', 'Water Table',
            'Volunteer Check-In', 'Popcorn- Setup', 'Spectator Monitors', 'Popcorn Assistants', 'Split The Pot Raffle Ticket Salesperson')
def tmin(t):   # '11:45AM' -> minutes after 10:00 AM
    m = re.match(r'(\d+):(\d+)([AP])M', t); h = int(m[1]) % 12 + (12 if m[3] == 'P' else 0); return (h - 10) * 60 + int(m[2])
items = []; cur = slot = None
for i, l in enumerate(raw):
    m = SLOT.match(l); n = NAME.match(l)
    if m:
        a, b = (m.group(2).split(' - ') if m.group(2) else (None, None))
        slot = {'start': tmin(a) if a else None, 'end': tmin(b) if b else None, 'cap': int(m.group(3)), 'note': '', 'names': []}; cur['slots'].append(slot); nm = m.group(4)
    elif n: nm = n.group(1)
    else:
        s = l.strip(); nxt = raw[i + 1] if i + 1 < len(raw) else ''
        if SLOT.match(nxt) and (' - ' in s or s in NOHYPHEN) and 'Created By' not in s:
            cur = {'job': s.split(' - ')[0].strip(), 'slots': []}; items.append(cur); slot = None
        elif slot is not None and not s.startswith('©'): slot['note'] = (slot['note'] + ' ' + s).strip()
        continue
    nm = (nm or '').strip()
    if nm:
        k = re.search(r'\s*\((\d+)\)\s*$', nm); slot['names'].append([re.sub(r'\s*\(\d+\)\s*$', '', nm), int(k.group(1)) if k else 1])
if SHEET:   # names only (first + last) and how many spots; sign-up comments are left out (they can name other people)
    items = [{'job': it['title'], 'slots': [{'start': x['start'], 'end': x['end'], 'cap': x['cap'], 'note': x['note'], 'names': x['names']} for x in it['slots']]}
             for it in sug_load.load(PDF, os.environ.get('BASE'))]
    BANDS = [b['name'] for b in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'src', 'data', 'site.json')))['bands']]
def band(note):   # SUG slot note -> short band name ("Kings High School" -> "Kings"); same rules as sug_status.py
    if SHEET:
        hit = [b for b in BANDS if b.lower() in note.lower()]
        if hit: return max(hit, key=len)
        m = re.match(r'Finalist-?\s*(\d+)', note.strip(), re.I)
        if m: return f'Finals band {m[1]}'
        import difflib   # a typo on the SUG ("Frankin", Nov 7): the closest band name, if it's clearly that band
        w = [b for b in BANDS if difflib.SequenceMatcher(None, b.lower(), note.strip().lower()[:len(b)]).ratio() >= 0.85]
        if len(w) == 1: return w[0]
    n = re.sub(r'\s*(©|Inc\.|www\.|All Rights|Privacy|Terms).*$', '', note).strip()
    n = re.sub(r'\b(High School|HS|Marching Band|Marching Royals|Marching|Band|School|Blazer|Traditional)\b', '', n)
    n = re.sub(r'\b(High Sc\w*|Marchi\w*|Ba)$', '', n.strip())
    n = re.sub(r'\s+', ' ', n).replace('Exhibition: Lakota West Football', 'Lakota West Football Band (exhibition)').replace('Exhibition: Lakota West Footba', 'Lakota West Football Band (exhibition)').strip()
    return n
for it in items:
    for s in it['slots']:
        s['note'] = re.sub(r'\s*(©|Inc\.|www\.|All Rights|Privacy|Terms).*$', '', s['note']).strip()
        if it['job'] == 'Band Guides': s['note'] = band(s['note'])
data = {'asOf': asof, 'items': items}
plain = json.dumps(data, separators=(',', ':')).encode()
salt, iv = os.urandom(16), os.urandom(12); ITER = 250000
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(PASS.strip().upper().encode())
ct = AESGCM(key).encrypt(iv, plain, None)
b64 = lambda x: base64.b64encode(x).decode()
json.dump({'v': 1, 'asOf': asof, 'iter': ITER, 'salt': b64(salt), 'iv': b64(iv), 'ct': b64(ct)}, open(f'{INTERNAL}/src/data/roster.enc.json', 'w'))
print('as of', asof, '|', len(items), 'jobs |', sum(len(s['slots']) for s in [{'slots': it['slots']} for it in items]), 'slots |',
      sum(n for it in items for s in it['slots'] for _, n in s['names']), 'people-spots | encrypted', len(ct), 'bytes')
if '--show' in sys.argv:
    for it in items:
        print(it['job']); [print('   ', s['start'], s['end'], s['cap'], s['note'][:30], s['names']) for s in it['slots']]
