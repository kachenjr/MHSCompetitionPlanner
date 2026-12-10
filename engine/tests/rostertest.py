"""Control -> Sign-ups: the encrypted SignUpGenius roster (locked until the control word, by hour, name search)."""
from playwright.sync_api import sync_playwright
U='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch()
    # control sign-ups
    ctx=b.new_context(viewport={'width':1280,'height':900}); c=ctx.new_page(); errs=[]; c.on('pageerror',lambda e:errs.append(str(e)))
    c.goto(U+'?t=CONTROL&clock=13:10'); c.wait_for_timeout(1500)
    if c.is_visible('input[aria-label="Your name"]'): c.fill('input[aria-label="Your name"]','Jarrett'); c.click('text=Continue'); c.wait_for_timeout(400)
    c.click('nav.tabs >> text=Sign-ups'); c.wait_for_timeout(800)
    chk(c.is_visible('text=The list of names is locked'),'locked until the control word')
    c.fill('input[aria-label="Control code word"]','wrong'); c.click('text=Unlock'); c.wait_for_timeout(2500); chk(c.is_visible('text=doesn’t unlock'),'wrong word refused')
    c.fill('input[aria-label="Control code word"]','valhalla'); c.click('text=Unlock'); c.wait_for_timeout(3000)
    # AA (Nov 3): the SignUpGenius spreadsheet export. No volunteer names in this file: the search uses a name read off the page.
    t=c.inner_text('.signups'); chk('As of Nov 6' in t and 'Starting 7:00 AM' in t and 'All day' in t,'roster shows by hour')
    chk('Parking: Prelims' in t and 'Band Guides' in t and 'Monrovia' in t,'jobs and band guide bands shown'); print('  hours:', [h for h in c.locator('.suhour h3').all_inner_texts()][:16])
    chk(c.locator('.nowhour').count()==1,'current hour highlighted')
    c.screenshot(path='signups1.png')
    who=c.locator('.sunames span:not(.muted)').first.inner_text().split('×')[0].strip(' ,'); last=who.split()[-1] if who else ''
    c.fill('.signups input.search',last); c.wait_for_timeout(400); n=c.locator('.sunames .hit').count(); chk(bool(last) and n>=1,f'name search finds a volunteer in {n} slot(s)'); c.screenshot(path='signups2.png')
    c.reload(); c.wait_for_timeout(1500); c.click('nav.tabs >> text=Sign-ups'); c.wait_for_timeout(2500); chk(c.locator('.suhour').count()>5,'stays unlocked after reload')
    print('errors',errs[:3]); b.close()
