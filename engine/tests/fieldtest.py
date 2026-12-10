from playwright.sync_api import sync_playwright
U='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    for clock,expect,shot in [('09:18','Monrovia','fl1.png'),('13:03','Taylor','fl2.png'),('08:30','none','fl6.png'),('16:20','West Carrollton','fl3.png'),('16:40','none','fl4.png'),('20:33','none','fl5.png')]:   # AA: no logo yet = name only
        ctx=b.new_context(viewport={'width':1280,'height':1000}); c=ctx.new_page(); c.on('pageerror',lambda e:errs.append(str(e)))
        c.goto(U+f'?t=CONTROL&clock={clock}'); c.wait_for_timeout(1500)
        if c.is_visible('input[aria-label="Your name"]'): c.fill('input[aria-label="Your name"]','Jarrett'); c.click('text=Continue'); c.wait_for_timeout(400)
        c.wait_for_timeout(800)
        n=c.locator('.fieldlogo').count(); txt=c.text_content('.fieldlogo') if n else ''
        ok = (n==0) if expect=='none' else (expect in txt)
        chk(ok, f'{clock}: {txt or "no logo"}')
        if n and c.locator('.fieldlogo image').count():
            href=c.get_attribute('.fieldlogo image','href'); st=c.evaluate(f"fetch('{href}').then(r=>r.status)"); chk(st==200, f'   image {href} loads')
        c.locator('.map').first.screenshot(path=shot); ctx.close()
    print('errors:',errs[:3]); b.close()
