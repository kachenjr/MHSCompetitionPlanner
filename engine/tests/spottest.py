"""Parking bays (Jarrett, Nov 2): the gate attendant picks the school that pulled in, its bays are suggested (the plan's, or the
nearest open bays that fit), another bay can be tapped and is confirmed first; only the parking lead / manager, truck attendants
and Control can move a school that's in; an empty bay on the map asks who's parking there. Not an error (Oct 29): the map,
Control and the next school's suggestion follow the real bays."""
from playwright.sync_api import sync_playwright
from flow import checkin, control
U='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
def trucks_in(P, name): P.click(f'.arrivals li:has(b:text-is("{name}")) >> text=Trucks in'); P.wait_for_timeout(300)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':400,'height':900}); ctx.set_default_timeout(8000); errs=[]
    A=ctx.new_page(); A.on('pageerror',lambda e:errs.append(str(e)))
    checkin(A,U,'Sue','Parking & traffic','Gate C attendant',clock='08:30')
    if A.is_visible('.sheet.postpick'): A.click('.postopt:has-text("Gate C attendant")'); A.wait_for_timeout(400)
    trucks_in(A,'South Dearborn')
    chk('Lot C · Bay C12 (planned)' in A.inner_text('.spotsug'),'South Dearborn: planned bay suggested')
    A.screenshot(path='spot_picker.png')
    A.click('.baygrid button:has(b:text-is("C11"))'); A.wait_for_timeout(200)
    go=A.inner_text('.spotgo'); chk('Park in Bay C11 instead' in go,'another bay asks first ('+go.strip()+')')
    A.click('.spotgo button'); A.wait_for_timeout(300); A.screenshot(path='spot_confirm.png')
    t=A.inner_text('.sheet'); chk('held for Martha Layne Collins' in t and 'Bay C12 stays open' in t,'confirm says C11 is held and C12 stays open')
    A.click('text=Yes, Bay C11'); A.wait_for_timeout(500)
    t=A.inner_text('.arrivals li:has(b:text-is("South Dearborn"))'); print('   ',t.replace('\n',' | '))
    chk('Lot C · Bay C11 (planned Bay C12)' in t,'South Dearborn recorded in C11, planned shown')
    trucks_in(A,'Martha Layne Collins')
    s=A.inner_text('.spotsug'); print('   Martha Layne Collins suggestion:', s.replace('\n',' | '))
    chk('Bay C12' in s and 'planned Bay C11' in s,'Martha Layne Collins is offered the bay South Dearborn left open')
    A.click('.spotsug'); A.wait_for_timeout(500)
    # a gate attendant records where schools park; moving one that's in is for the parking lead, truck attendants and Control
    # the same phone, now on Gate A (the job bar's Change)
    G=A; G.click('.postbar button'); G.wait_for_timeout(300); G.click('.postopt:has-text("Gate A gatekeeper")'); G.wait_for_timeout(500)
    # Colerain (A6, the back half) pulling in before Indian Hill (A5, front) would box Indian Hill in: not suggested
    trucks_in(G,'Colerain'); s=G.inner_text('.spotsug'); print('   Colerain early:', s.replace('\n',' | '))
    chk('A6' not in s.split('(')[0],'Colerain (back bay) is not put in front of the empty, held A5')
    G.click('.baygrid button:has(b:text-is("A6"))'); G.click('.spotgo button'); G.wait_for_timeout(300)
    chk('boxes in A5' in G.inner_text('.sheet'),'choosing A6 anyway warns it boxes in A5')
    G.click('text=Back'); G.wait_for_timeout(200); G.click('.sheet .sheethead button, .sheet button[aria-label="Close"]') if G.is_visible('.sheet button[aria-label="Close"]') else None
    G.wait_for_timeout(300)
    G.set_viewport_size({'width':1280,'height':900}); G.click('nav.tabs >> text=Lot map'); G.wait_for_timeout(800)
    labels=G.evaluate("[...document.querySelectorAll('svg text')].map(t=>t.textContent)")
    chk('C11 South Dearborn' in labels and 'C12 Martha Layne Collins' in labels,'map shows both schools in their bays')
    chk(all(f'A{i}' in ' '.join(labels) for i in range(1,13)) and all(f'B{i}' in ' '.join(labels) for i in range(1,13)),'map shows the bay grid A1–A12, B1–B12')
    chk(G.locator('circle[fill="#ff4d5a"]').count()==0,'no issue dot on the map')
    G.locator('svg text:text-is("C11 South Dearborn")').first.dispatch_event('click'); G.wait_for_timeout(400)
    t=G.inner_text('.sheet'); chk('They moved to other bays' not in t and 'parking lead' in t,'a gatekeeper can\'t move a school that\'s in')
    G.click('.sheet button[aria-label="Close"]') if G.is_visible('.sheet button[aria-label="Close"]') else G.keyboard.press('Escape'); G.wait_for_timeout(300)
    G.locator('svg text:text-is("C3")').first.dispatch_event('click'); G.wait_for_timeout(400)
    t=G.inner_text('.sheet'); chk('Bay C3: who’s parking here?' in t and t.index('Shawe Memorial')<t.index('Ballard') if 'Ballard' in t else False,'empty bay: who\'s parking here, the school it\'s held for first')
    G.click('.sheet .arrivals li:has(b:text-is("Shawe Memorial")) .rowmain'); G.wait_for_timeout(300)
    chk('Park in Bays C1–C3' in G.inner_text('.spotgo'),'picking Shawe Memorial starts with its planned bays C1–C3')
    G.click('.spotgo button'); G.wait_for_timeout(500); G.screenshot(path='spot_map.png')
    G.click('nav.tabs >> text=Activity'); G.wait_for_timeout(300); feed=G.inner_text('main')
    chk('issue' not in feed.lower(),'no issue in the activity feed'); chk('Shawe Memorial: trucks in (Bays C1, C2, C3)' in feed,'Shawe Memorial in C1–C3 in the feed')
    # Control sees where they are and can move one
    C=ctx.new_page(); C.set_viewport_size({'width':1280,'height':900}); control(C,U,'08:30')
    C.click('nav.tabs >> text=Bands & people'); C.wait_for_timeout(500)
    row=C.inner_text('tr:has(b:text-is("South Dearborn"))'); chk('Lot C · Bay C11 (planned Bay C12)' in row,'Control shows the real bay')
    C.click('tr:has(b:text-is("South Dearborn")) button.link'); C.wait_for_timeout(400)
    C.click('text=They moved to other bays'); C.wait_for_timeout(300)
    C.click('.baygrid button:has(b:text-is("C8"))'); C.click('.spotgo button'); C.wait_for_timeout(300)
    chk('held for Ballard' in C.inner_text('.sheet'),'moving into C8 warns it is held for Ballard')
    C.click('text=Yes, Bay C8'); C.wait_for_timeout(600)
    C.click('nav.tabs >> text=Activity'); C.wait_for_timeout(400)
    chk('South Dearborn: moved to Bay C8' in C.inner_text('main'),'move shows in the activity feed')
    print('errors:', errs[:3]); b.close()
