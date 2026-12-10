"""Control fills in for a job (Jarrett, Nov 6): from the dashboard, "Work a job" -> name -> job -> the job's screen, still signed
in as Control (no second code word); the header's "Control" link goes back; the dashboard can open or switch the job."""
from playwright.sync_api import sync_playwright
from flow import control
U='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
def pick(pg, typ, job=None):
    pg.click(f'.jobpick button:has-text("{typ}")'); pg.wait_for_timeout(250)
    if job: pg.click(f'.jobpick button:has-text("{job}")'); pg.wait_for_timeout(250)
    pg.click('text=Yes, go!'); pg.wait_for_timeout(1500)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':1280,'height':900}); ctx.set_default_timeout(8000); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    control(pg,U,clock='8:30am')
    chk(pg.is_visible('.workjob >> text=Work a job'),'Control dashboard: "Work a job"')
    pg.click('.workjob >> text=Work a job'); pg.wait_for_timeout(800)
    chk(pg.input_value('input[placeholder="First name"]')=='Jarrett','name filled in from the Control sign-in')
    pg.click('text=Next'); pg.wait_for_timeout(300); pick(pg,'Parking & traffic','Gate C attendant')
    chk('#/staff' in pg.url and 'Gate C' in pg.inner_text('main'),'parking job opens the parking app at Gate C: '+pg.url)
    chk('Control' in pg.inner_text('.who') and pg.is_visible('.who a:text-is("Control")'),'still signed in as Control, with a link back')
    pg.click('nav.tabs >> text=Lot map'); pg.wait_for_timeout(600); chk(pg.locator('main svg text:text-is("A1 Batesville")').count()==1,'lot map works for Control at a post')
    chk(pg.is_visible('.volbar >> text=Back to Control'),'check-in bar has "Back to Control" (the header link is cut off on phones)')
    pg.click('.volbar >> text=Back to Control'); pg.wait_for_timeout(1200)
    chk('#/control' in pg.url and 'Gate C attendant' in pg.inner_text('.workjob'),'back on the dashboard: "checked in as Gate C attendant"')
    pg.click('.workjob >> text=Open my job'); pg.wait_for_timeout(1200); chk('#/staff' in pg.url,'"Open my job" goes back to the parking app')
    pg.goto(U+'#/control'); pg.wait_for_timeout(1000); pg.click('.workjob >> text=Switch job'); pg.wait_for_timeout(600)
    pick(pg,'Band guides'); chk('#/guide' in pg.url,'switch to band guide opens the guide screen: '+pg.url)
    pg.click('.who >> text=work a job'); pg.wait_for_timeout(600); pick(pg,'Setup & teardown'); chk('#/setup' in pg.url and pg.is_visible('h1:has-text("Setup checklist")'),'setup crew opens the checklist')
    pg.click('.who >> text=work a job'); pg.wait_for_timeout(600); pick(pg,'On the field','Water table'); chk('#/crew/water-table' in pg.url,'water table opens its job page: '+pg.url)
    pg.click('.who a:text-is("Control")'); pg.wait_for_timeout(1200); chk(pg.is_visible('nav.tabs >> text=Live map'),'Control dashboard still works (no new code word)')
    print('errors',errs[:3]); b.close()
