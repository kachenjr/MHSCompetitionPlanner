import sys
from playwright.sync_api import sync_playwright
S=sys.argv[1]
pages=[('home','#/'),('schools','#/schools'),('carroll','#/school/carroll'),('info','#/info'),('signin','#/signin')]
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for scheme in ('light','dark'):
        for vw,tag,full in ((1280,'d',False),(390,'m',True)):
            ctx=b.new_context(viewport={'width':vw,'height':900},color_scheme=scheme,device_scale_factor=1)
            pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
            for n,h in pages:
                if tag=='m' and n in ('signin',): continue
                pg.goto('http://localhost:4179/'+h);pg.wait_for_timeout(700)
                pg.screenshot(path=f'{S}/{n}_{scheme}_{tag}.png',full_page=(tag=='m' and n=='home') or (n=='carroll' and tag=='d'))
            ctx.close()
    b.close()
print('errors',errs[:5])
