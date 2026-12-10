"""Any event, even one with no schools, jobs or tasks yet: every route on both sites opens with no page error and shows the event's
own name and date (not another event's). The other tests check AA's data; this one checks the engine copes with the current event.
Runs against the previews from run_all.sh (internal 4179, public 4181). Rehearsal words: DAY (day code), CONTROL.
Screenshots: tests/shots/smoke_<site>_<route>.png. © 2026 Short Guy Studios."""
import json, os, re
from playwright.sync_api import sync_playwright
U = 'http://localhost:4179/'; P = 'http://localhost:4181/'
HERE = os.path.dirname(os.path.abspath(__file__)); SHOTS = os.environ.get('SHOTS', os.path.join(HERE, 'shots'))
EV = json.load(open(os.path.join(HERE, '..', 'current-event', 'event.json')))
OTHER = ['November 7, 2026', 'AA Championships', 'October 24', 'Invitational']   # another event's words leaking in
OTHER = [w for w in OTHER if w not in (EV['name'] + EV['dateLong'])]
def chk(c, m): print(('OK   ' if c else 'FAIL ') + m)
os.makedirs(SHOTS, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    def visit(pg, base, route, name, errs, want_event=True):
        pg.goto(base + route); pg.wait_for_timeout(900)
        body = pg.inner_text('body'); pg.screenshot(path=f"{SHOTS}/smoke_{name}.png", full_page=True)
        chk(not errs, f'{name}: no page errors' + (f' ({errs[0][:120]})' if errs else ''))
        chk(len(body.strip()) > 40, f'{name}: page has content')
        if want_event: chk(EV['dateShort'] in body or EV['dateLong'] in body or EV['brandTop'] in body, f"{name}: shows this event ({EV['short']})")
        leak = [w for w in OTHER if w in body]; chk(not leak, f'{name}: no other event\'s words' + (f' ({leak})' if leak else ''))
        errs.clear()
    # public site
    ctx = b.new_context(viewport={'width': 400, 'height': 860}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    for r in ['#/', '#/schools', '#/info', '#/volunteer', '#/finals']:
        visit(pg, P, r, 'pub_' + (re.sub(r'\W+', '', r) or 'home'), errs)
    chk(EV['html'].get('title', EV['name']) in pg.title() or EV['name'] in pg.title(), f'public <title> is the event ({pg.title()})')
    # internal site, signed in as Control (sees every screen)
    ctx = b.new_context(viewport={'width': 1200, 'height': 900}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(U + '?t=CONTROL'); pg.wait_for_timeout(1500)
    for r in ['#/control', '#/staff', '#/guide', '#/setup', '#/setup/teardown', '#/crew', '#/hello', '#/']:
        visit(pg, U, r, 'int_' + (re.sub(r'\W+', '', r) or 'home'), errs, want_event=r in ('#/', '#/hello', '#/setup'))
    # a volunteer with the day code
    ctx = b.new_context(viewport={'width': 400, 'height': 860}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(U + '?t=DAY'); pg.wait_for_timeout(1500)
    visit(pg, U, '#/hello', 'vol_hello', errs)
    key = pg.evaluate("Object.keys(localStorage).join(' ')")
    chk(EV['storage'] + '.' in key, f"browser storage uses this event's prefix ({EV['storage']}.)")
    b.close()
