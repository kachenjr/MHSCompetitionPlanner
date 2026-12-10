"""Preview code (Jarrett, Nov 4): before Friday 5:00 PM the sign-in page fills in PREVIEW; a preview session runs on this phone
only and never calls the server; at Friday 5:00 PM it is signed out and forgets its pretend check-in. Also: first names on the
job pages' shifts (from internal/src/data/shift_names.json, so no names are written in this file). © 2026 Short Guy Studios."""
import json, os
from playwright.sync_api import sync_playwright
U = 'http://localhost:4179/'
def chk(c, m): print(('OK   ' if c else 'FAIL ') + m)
NAMES = json.load(open(os.path.join(os.path.dirname(__file__), '../internal/src/data/shift_names.json')))
# a fake cloud config: if anything in a preview talks to "the server", the request shows up here
FAKE = {'version': '1', 'data': {'url': 'https://fake-appsync.example.com/graphql', 'aws_region': 'us-east-2', 'default_authorization_type': 'AWS_LAMBDA', 'authorization_types': [], 'model_introspection': {'version': 1, 'models': {}, 'enums': {}, 'nonModels': {}}}}
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []; hits = []
    ctx = b.new_context(viewport={'width': 390, 'height': 860}); ctx.set_default_timeout(8000)
    ctx.route('**/amplify_outputs.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(FAKE)))
    ctx.route('https://fake-appsync.example.com/**', lambda r: (hits.append(r.request.url), r.abort()))
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(U + '?clock=fri 3:00pm#/'); pg.wait_for_timeout(1500)
    chk(pg.is_visible('.previewnote >> text=Take a look'), 'home: "Take a look" before Friday 5:00 PM')
    pg.click('.previewnote >> text=Take a look'); pg.wait_for_timeout(600)
    chk(pg.input_value('input[aria-label="Code word"]') == 'PREVIEW', 'sign-in: the preview word is filled in')
    note = pg.inner_text('.previewnote'); chk('safe' in note and 'real code at volunteer check-in' in note, 'sign-in: safe to poke around; real code at check-in on the day')
    pg.click('button:has-text("Sign in")'); pg.wait_for_timeout(1500)
    chk(pg.is_visible('.previewbar'), 'preview bar on every screen')
    pg.fill('input[placeholder="First name"]', 'Pat'); pg.click('text=Next'); pg.wait_for_timeout(250)
    pg.click('.jobpick button:has-text("Parking & traffic")'); pg.click('.jobpick button:has-text("Gate C attendant")'); pg.wait_for_timeout(200)
    pg.click('text=Yes, go!'); pg.wait_for_timeout(2500)
    chk('#/staff' in pg.url, 'preview check-in opens the parking app: ' + pg.url)
    chk('Rehearsal mode' in pg.inner_text('.connbar'), 'parking app runs on this phone only: ' + pg.inner_text('.connbar')[:40])
    pg.screenshot(path=os.path.join(os.environ.get('SHOTS', '.'), 'preview1.png'))
    pg.goto(U + '#/setup'); pg.wait_for_timeout(1500)
    pg.click('li.task:has-text("TRUCKS & BUSES C") .rowmain'); pg.wait_for_timeout(300); pg.click('.sheet >> text=Done ✓'); pg.wait_for_timeout(500)
    chk(not hits and 'Rehearsal mode' in pg.inner_text('.connbar'), f'checklist in the preview: this phone only, no server calls ({len(hits)})')
    # control: this browser does have a (fake) server, and a real word goes to it, so the "this phone only" checks above mean something
    cx = b.new_context(); cx.route('**/amplify_outputs.json', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(FAKE)))
    c2 = cx.new_page(); c2.goto(U + '?clock=fri 3:00pm#/signin'); c2.wait_for_timeout(1000)
    c2.fill('input[aria-label="Code word"]', 'NOTAWORD'); c2.click('button:has-text("Sign in")'); c2.wait_for_timeout(2500)
    chk('reach the server' in (c2.inner_text('.err') if c2.is_visible('.err') else ''), 'control: a real word does try the server here')
    cx.close()
    # Friday 5:00 PM: the preview is over
    pg.goto(U + '?clock=fri 5:05pm#/signin'); pg.wait_for_timeout(1500)
    chk(not pg.is_visible('.previewbar') and pg.input_value('input[aria-label="Code word"]') == '', 'after Fri 5:00 PM: signed out, no preview word')
    chk(pg.evaluate("localStorage.getItem('invitational.vol')") is None and pg.evaluate("localStorage.getItem('invitational.log')") is None, 'the pretend check-in and taps are forgotten')
    pg.fill('input[aria-label="Code word"]', 'PREVIEW'); pg.click('button:has-text("Sign in")'); pg.wait_for_timeout(1500)
    chk(pg.is_visible('.err'), 'PREVIEW no longer works after Fri 5:00 PM')
    pg.goto(U + '?clock=8:00#/'); pg.wait_for_timeout(1000); chk(pg.locator('.previewnote').count() == 0, 'no "Take a look" on event day')
    # first names next to the shifts
    want = next(r for r in NAMES['roles']['concessions'] if r[3])
    pg.goto(U + '#/crew/concessions'); pg.wait_for_timeout(1200)
    li = pg.locator('.shiftnames li').all_inner_texts()
    chk(len(li) == len(NAMES['roles']['concessions']) and any(want[3][0] in x for x in li), f'concessions shifts with first names ({len(li)} shifts)')
    op = [r for r in NAMES['roles']['concessions'] if r[4] > 0]
    chk(pg.locator('.shiftnames .needed').count() == len(op), f'open spots marked ({len(op)})')
    chk('as of ' + NAMES['asOf'] in pg.inner_text('.card:has(h2:has-text("Your shifts"))'), 'says which sign-up it is from')
    pg.screenshot(path=os.path.join(os.environ.get('SHOTS', '.'), 'preview2.png'), full_page=True)
    pg.goto(U + '#/crew/band-guide'); pg.wait_for_timeout(1000); pg.click('summary:has-text("Who’s guiding which band")'); pg.wait_for_timeout(200)
    g = next(r for r in NAMES['roles']['band-guide'] if r[3])
    chk(pg.locator('.shiftnames li').count() == len(NAMES['roles']['band-guide']) and (g[2] + ': ' + g[3][0]) in pg.inner_text('.shiftnames'), 'band guides: who guides which band')
    print('errors', errs[:3]); b.close()
