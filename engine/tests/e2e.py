from playwright.sync_api import sync_playwright
from flow import checkin
import os
S=os.environ.get('SHOTS','shots'); os.makedirs(S,exist_ok=True)
U='http://localhost:4179/'
errs=[]
def chk(c,msg):
    print(('OK   ' if c else 'FAIL ')+msg)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844})
    def page():
        pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); return pg
    A=page(); checkin(A,U,'Sue Tester','Parking & traffic','Parking crew',clock='13:00',wait=900)
    chk('#/staff' in A.url,'day code + Parking crew opens the parking app')
    chk(A.is_visible('text=Which job are you working?'),'post picker after name')
    A.screenshot(path=S+'/e2e_picker.png')
    A.click('.postopt:has-text("Gate C")'); A.wait_for_timeout(500)
    chk('Gate C' in A.inner_text('.postbar'),'post bar shows Gate C')
    names=[x.inner_text().split('\n')[0] for x in A.query_selector_all('.arrivals li .rowmain b')]
    print('   Gate C arrivals:',names)
    chk(len(names)==7 and 'Ballard' in names,'7 Lot C schools listed')
    A.click('.arrivals li:has(b:text-is("Ballard")) >> text=Trucks in'); A.wait_for_timeout(300)
    chk('Lot C · Bay C8 (planned)' in A.inner_text('.spotsug'),'trucks in asks where, planned bay suggested'); A.click('.spotsug'); A.wait_for_timeout(400)
    chk(A.is_visible('h2:has-text("Trucks in")') and 'director not checked in' in A.inner_text('.arrivals li:has(b:text-is("Ballard"))'),'Ballard trucks in, director not yet')
    A.click('.postbar >> text=Change'); A.wait_for_timeout(300); A.click('.postopt:has-text("Check-in C")'); A.wait_for_timeout(500)
    chk('trucks ✓' in A.inner_text('.arrivals li:has(b:text-is("Ballard"))'),'check-in table sees Ballard trucks in')
    A.click('.arrivals li:has(b:text-is("Ballard")) >> text=Director here'); A.wait_for_timeout(400)
    chk(A.is_visible('h2:has-text("Directors checked in")'),'Ballard director checked in')
    A.click('.postbar >> text=Change'); A.wait_for_timeout(300); A.click('.postopt:has-text("Gate C")'); A.wait_for_timeout(500)
    A.screenshot(path=S+'/e2e_arrivals.png')
    # change to Gate D, leaving
    A.click('.postbar >> text=Change'); A.wait_for_timeout(300); A.click('.postopt:has-text("Gate D")'); A.wait_for_timeout(500)
    A.click('nav.tabs >> text=Leaving'); A.wait_for_timeout(300)
    lv=[x.inner_text().split('\n')[0] for x in A.query_selector_all('.arrivals li .rowmain b')]; print('   Gate D leaving:',lv)
    chk(len(lv)==7 and 'Hart County' not in lv,"7 Lot C schools leave by Gate D (Hart County goes around the school to Gate B, Nov 5)")
    A.click('.arrivals li:has(b:text-is("Ballard")) >> text=Left site'); A.wait_for_timeout(400)
    chk(A.is_visible('h2:has-text("Gone")'),'Ballard in Gone list')
    A.screenshot(path=S+'/e2e_leaving.png')
    A.click('.arrivals li:has(b:text-is("Ballard")) >> text=Undo'); A.wait_for_timeout(400)
    chk(not A.is_visible('h2:has-text("Gone")'),'undo puts Ballard back')
    A.click('.arrivals li:has(b:text-is("Ballard")) >> text=Left site'); A.wait_for_timeout(300)
    # Lot B lanes
    A.click('.postbar >> text=Change'); A.wait_for_timeout(300); A.click('.postopt:has-text("Spectator lot")'); A.wait_for_timeout(500)
    chk(A.is_visible('h2:has-text("Spectator lot lanes")'),'Lot B post opens lanes tab')
    for lane,st in (('Lane 4','Open'),('Lane 6','Open'),('Lane 5','Filling'),('Lane 7','Full'),('Handicap','Open')):   # AA: Lot B lanes 1-3 are truck lanes
        A.click(f'.lanelist li:has-text("{lane}") >> .seg >> text={st}'); A.wait_for_timeout(250)
    A.screenshot(path=S+'/e2e_lanes.png',full_page=True)
    # public page
    P=page(); P.goto(U+'#/info'); P.wait_for_timeout(1200)
    t=P.inner_text('.lotnow') if P.is_visible('.lotnow') else ''
    print('   public:',t.replace('\n',' | '))
    chk('4, 6' in t and 'lane 2' not in t.lower() and 'FILLING' in t.upper() and 'Handicap parking' in t,'public: untapped lanes open, lane 5 filling')
    P.screenshot(path=S+'/e2e_public.png')
    # lot full
    chk(A.is_disabled('button:has-text("Send alert: spectator lot is FULL")'),'FULL alert greyed out until every lane is Full')
    for lane in ('Lane 4','Lane 5','Lane 6','Lane 7','Lane 9'):
        A.click(f'.lanelist li:has(b:text-is("{lane}")) >> .seg >> text=Full'); A.wait_for_timeout(200)
    A.click('button:has-text("Send alert: spectator lot is FULL")'); A.wait_for_timeout(200); A.click('text=Yes: alert everyone'); A.wait_for_timeout(400)
    chk(A.is_visible('text=Spectator lot is FULL · tap when space opens up'),'lot full switch on')
    P.reload(); P.wait_for_timeout(1200); t=P.inner_text('.lotnow'); chk('spectator lot is full' in t,'public says lot full')
    P.screenshot(path=S+'/e2e_public_full.png')
    # control
    C=ctx.new_page(); C.set_viewport_size({'width':1280,'height':900}); C.on('pageerror',lambda e:errs.append(str(e)))
    C.goto(U+'?t=CONTROL&clock=13:00'); C.wait_for_timeout(1200)
    if C.is_visible('input[aria-label="Your name"]'): C.fill('input[aria-label="Your name"]','Jarrett'); C.click('text=Continue'); C.wait_for_timeout(400)
    st=C.inner_text('.stats'); print('   stats:',st.replace('\n',' '))
    chk('FULL' in st and '1 left' in st,'control stats show Lot B FULL and 1 left')
    C.screenshot(path=S+'/e2e_control.png')
    C.click('nav.tabs >> text=Bands & people'); C.wait_for_timeout(400)
    pc=C.inner_text('.card:has(h3:has-text("Parking posts"))'); chk('Sue Tester' in pc and 'Spectator lot' in pc,'posts card shows Sue at Lot B')
    row=C.inner_text('table.grid tr:has(b:text-is("Ballard"))'); print('   Ballard row:',row.replace('\n',' | ')); chk('left' in row,'bands table shows Ballard left')
    C.screenshot(path=S+'/e2e_people.png',full_page=True)
    # unfull from control
    C.click('nav.tabs >> text=Live map'); C.wait_for_timeout(300)
    C.click('.colside >> text=Spectator lot is FULL · tap when space opens up'); C.wait_for_timeout(400)
    P.reload(); P.wait_for_timeout(1200); chk('SPACE' in P.inner_text('.lotnow').upper(),'public back to lanes after unfull')
    A.wait_for_timeout(300); chk(not A.is_visible('text=Spectator lot is FULL · tap'),'parking screen sees lot open again')
    b.close()
print('errors:',errs[:8])
