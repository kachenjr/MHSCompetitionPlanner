"""Finals in the band guides app (Jarrett, Nov 7): from prelims awards the guide picks from the top ten, in finals order, each
with the finals check-in / warm-up / performance times; its own taps, separate from that school's prelims walk."""
from playwright.sync_api import sync_playwright
from flow import checkin
U='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    x=b.new_context(viewport={'width':390,'height':860}); pg=x.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
    checkin(pg,U,'Nicole','Band guides',clock='5:40pm',wait=1500)
    names=pg.evaluate("[...document.querySelectorAll('ul.schools li b')].map(b=>b.textContent)")
    chk(names==[f'{n} (finals)' for n in ['Simon Kenton','Monrovia','Mason County','Colerain','Batesville','Finneytown','Martha Layne Collins','Hart County','Highlands','Taylor']],'after prelims awards: the ten finalists in finals order: '+str(names[:3]))
    chk('performs 7:00 PM' in pg.inner_text('ul.schools li:first-child'),'Simon Kenton performs 7:00 PM')
    pg.click('ul.schools li:has-text("Monrovia (finals)") button'); pg.wait_for_timeout(800)
    t=pg.inner_text('main'); chk('Monrovia (finals)' in t and 'Meet Monrovia (finals) at its trucks' in t,'guide screen for Monrovia (finals)')
    sch=pg.inner_text('table.sched'); chk(all(s in sch for s in ['5:05 PM','6:00 PM','Warm-up B','6:05 PM','7:15 PM','9:45 PM']),'finals schedule: check-in 5:05, leave 6:00, Warm-up B 6:05, perform 7:15, awards 9:45: '+sch.replace('\n',' | ')[:200])
    pg.click('text=I’m with my band'); pg.wait_for_timeout(600); chk('Get the band moving to Warm-up B' in pg.inner_text('main'),'next: Warm-up B (finals area, not prelims A)')
    pg.screenshot(path='finals_guide.png')
    x.close()
    y=b.new_context(viewport={'width':390,'height':860}); q=y.new_page(); checkin(q,U,'Kim','Band guides',clock='9:00am',wait=1500)
    chk(q.locator('ul.schools li').count()==26 and 'Monrovia' in q.inner_text('ul.schools li:first-child'),'before prelims awards: all 26 prelims bands')
    y.close(); print('errors',errs[:3]); b.close()
