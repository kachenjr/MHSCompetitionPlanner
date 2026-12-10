"""One day code + two-layer job picker (Oct 29). Rehearsal words: DAY (day code), CONTROL."""
from playwright.sync_api import sync_playwright
U='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':400,'height':860}); v=ctx.new_page(); errs=[]
    v.on('pageerror',lambda e:errs.append(str(e)))
    v.goto(U+'?t=DAY&clock=13:00'); v.wait_for_timeout(1500)
    chk('#/hello' in v.url,'day code lands on the welcome')
    v.fill('input[placeholder="First name"]','Sue'); v.click('text=Next'); v.wait_for_timeout(300)
    types=v.locator('.jobpick button b').all_inner_texts(); chk(len(types)==9 and types[0]=='Parking & traffic',f'top layer: 9 types ({len(types)})')
    v.click('.jobpick button:has-text("Parking & traffic")'); v.wait_for_timeout(300)
    jobs=v.locator('.jobpick button b').all_inner_texts(); chk('Gate C attendant' in jobs and 'Parking manager' not in jobs,f'parking jobs ({len(jobs)})')
    v.click('text=‹ Back'); v.wait_for_timeout(200); chk(v.locator('.jobpick button').count()==9,'back to the types')
    v.click('.jobpick button:has-text("Parking & traffic")'); v.click('.jobpick button:has-text("Gate C attendant")'); v.wait_for_timeout(200)
    chk(v.is_visible('text=Sue, working Gate C attendant. Is that right?'),'confirm step'); v.click('text=Yes, go!'); v.wait_for_timeout(1200)
    chk('#/staff' in v.url and 'Gate C attendant' in v.inner_text('.volbar'),'parking job opens the parking app at its post')
    # change job without a code
    v.click('header >> text=change job'); v.wait_for_timeout(500)
    chk('#/hello/change' in v.url and v.locator('.jobpick button').count()==9,'change job: back to the types, no code')
    v.click('.jobpick button:has-text("Band guides")'); v.wait_for_timeout(200)
    chk(v.is_visible('text=Switch to Band guide?'),'one-job type goes straight to confirm'); v.click('text=Yes, go!'); v.wait_for_timeout(1200)
    chk('#/guide' in v.url and 'This screen is for another' not in v.inner_text('main'),'band guide opens the guide screen')
    v.goto(U+'#/staff'); v.wait_for_timeout(800); chk('This screen is for another job' in v.inner_text('main'),'parking app now says another job')
    v.goto(U+'#/hello/change'); v.wait_for_timeout(500); v.click('.jobpick button:has-text("Stands & food")'); v.click('.jobpick button:has-text("Concessions grill")'); v.click('text=Yes, go!'); v.wait_for_timeout(1000)
    chk('#/crew/grill' in v.url,'stands job opens its job page')
    v.goto(U+'?t=DAY'); v.wait_for_timeout(1500); chk('Welcome back, Sue!' in v.inner_text('main'),'scanning again: welcome back, same job')
    chk(v.is_visible('text=Open my job page'),'welcome back offers the right screen')
    # control
    c=ctx.browser.new_context().new_page(); c.goto(U+'?t=CONTROL'); c.wait_for_timeout(1500)
    if c.is_visible('input[aria-label="Your name"]'): c.fill('input[aria-label="Your name"]','Jarrett'); c.click('text=Continue'); c.wait_for_timeout(300)
    chk('#/control' in c.url,'Control word opens Control')
    c.click('nav.tabs >> text=Volunteer sign'); c.fill('input[aria-label="Day code"]','downbeat'); c.wait_for_timeout(800)
    chk(c.is_visible('.volsign img') and '?t=DOWNBEAT' in c.inner_text('.cards'),'Control makes the one volunteer sign')
    bad=ctx.browser.new_context().new_page(); bad.goto(U+'#/signin'); bad.fill('input[aria-label="Code word"]','NOPE'); bad.click('form.signin button'); bad.wait_for_timeout(600)
    chk('only work at set times' in bad.inner_text('main'),'wrong code explains the day window')
    print('errors', errs[:3]); b.close()
