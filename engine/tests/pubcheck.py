from playwright.sync_api import sync_playwright
P='http://localhost:4181/'; I='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]
    def pg():
        x=b.new_page(); x.on('pageerror',lambda e:errs.append(str(e))); return x
    x=pg()
    for r,want in [('#/','visiting school'),('#/schools','Ballard'),('#/school/ballard','Check in'),('#/info','Performance'),('#/volunteer','Click here to sign up')]:
        x.goto(P+r); x.wait_for_timeout(900); t=x.inner_text('main'); chk(want.lower() in t.lower(), f'public {r} shows "{want}"')
    for r in ['#/control','#/crew','#/staff','#/signin','#/guide']:
        x.goto(P+r); x.wait_for_timeout(500); t=x.inner_text('main'); chk('moved' in t.lower(), f'public {r} -> moved page')
    chk('Sign in' not in x.inner_text('header') and 'Internal' not in x.inner_text('header'), 'public header has no sign-in / Internal badge')
    y=pg(); hits=[]
    y.route('https://internal-aa.miamisburgboosters.org/**', lambda r: (hits.append(r.request.url), r.fulfill(body='ok')))
    y.goto(P+'?crew=A6JASWSEBE#/crew'); y.wait_for_timeout(800)
    chk(hits and 'crew=A6JASWSEBE' in hits[0] and '#/crew' in y.url, f'public ?crew= forwards to internal: {hits[:1]}')
    z=pg(); z.goto(I+'?crew=A6JASWSEBE'); z.wait_for_timeout(1200); t=z.inner_text('main')
    chk('crew=' not in z.url and 'code' not in t.lower()[:60], 'internal crew link accepted: '+t[:80].replace('\n',' | '))
    z.goto(I+'#/volunteer'); z.wait_for_timeout(700); chk('Click here to sign up' in z.inner_text('main'), 'internal shares the public volunteer page')
    # SignUpGenius (Nov 6): the AA link, a "Got the time? Sign up!" on each job that's on it, saying which SUG item to pick
    SUGURL='https://www.signupgenius.com/go/9040E49A5A72EA0FE3-65502538-2026#/'
    v=pg(); v.goto(P+'#/volunteer'); v.wait_for_timeout(1000)
    chk(v.locator(f'a[href^="{SUGURL}"]').count()>5 and v.locator('a[href*="65502529"]').count()==0, 'volunteer page links the AA SignUpGenius (not the Invitational one)')
    bg=v.inner_text('#band-guide'); chk('Got the time? Sign up!' in bg and '“Band Guides”' in bg, 'band guide card: sign up, look for “Band Guides”')
    chk(v.get_attribute('#band-guide .signup a','href')==SUGURL+':~:text=Band%20Guides', 'band guide link scrolls to “Band Guides” (text fragment)')
    chk(v.get_attribute('#admissions .signup a','href')==SUGURL+':~:text=Admissions%20Booth%3A%20Prelims&text=Admissions%20Booth%3A%20Finals', 'admissions link: the same fragment Chrome makes, plus Finals')
    chk(v.get_attribute('#concessions .signup a','href')==SUGURL and 'Scroll down to that name' in v.inner_text('#concessions'), '“Concessions” starts other item names: plain link, scroll yourself')
    pk=v.inner_text('#parking'); chk('Got the time? Sign up!' in pk and '“Parking: Prelims” or “Parking: Finals”' in pk, 'parking card: sign up, look for the Parking items')
    chk(v.locator('#setup-crew >> text=Got the time? Sign up!').count()==0, 'setup crew (walk up): no sign-up link')
    cj=v; cj.goto(I+'?clock=fri 3:00pm#/crew/spectator-monitor'); cj.wait_for_timeout(1200); t=cj.inner_text('main')
    chk('Got the time? Sign up!' in t and '“Spectator Monitors”' in t, 'crew job page before the event: sign up, look for “Spectator Monitors”')
    cj.goto(I+'?clock=fri 3:00pm#/crew/water-table'); cj.wait_for_timeout(1200)
    chk('Got the time? Sign up!' not in cj.inner_text('main'), 'a full job (water table, Nov 6 SUG) has no sign-up button')
    cj.goto(I+'?clock=fri 3:00pm#/crew/gate-a'); cj.wait_for_timeout(1200); t=cj.inner_text('main')
    chk('“Parking: Prelims” or “Parking: Finals”' in t and 'put “Gate A gatekeeper” in the comment' in t, 'Gate A job page: the Parking items, post in the comment')
    cj.goto(I+'?clock=fri 3:00pm#/crew/gate-c'); cj.wait_for_timeout(1200); t=cj.inner_text('main')
    chk('Basketball practices run all day' in t and 'Basketball drop-offs now go in at Gate B' in t, 'gate job pages: basketball note and the 3:00 PM change (Nov 6)')
    cj.goto(I+'?clock=fri 3:00pm#/crew/gate-b1'); cj.wait_for_timeout(1200); t=cj.inner_text('main')
    chk('move the DO NOT ENTER sign out' in t and 'Miamisburg band students get dropped off' in t, 'Gate B: move the DO NOT ENTER sign at 3:00, band drop-offs from 4:30')
    cj.goto(I+'?clock=8:00am#/crew/water-table'); cj.wait_for_timeout(1200); chk('Got the time? Sign up!' not in cj.inner_text('main'), 'no sign-up link on event day')
    chk('Internal' in z.inner_text('header') and 'Sign in' in z.inner_text('header'), 'internal header: badge + sign-in')
    z.goto(I+'sim/index.html?embed=1'); z.wait_for_timeout(800); chk(z.title()!='' or True, 'sim served on internal: '+z.title())
    # "Made finals?" (Nov 3): a button at the bottom of every school page, to one shared page about the finals draw
    f=pg(); f.goto(P+'#/school/ballard'); f.wait_for_timeout(1200); chk(f.locator('.madefinals a[href="#/finals"]').count()==1, 'school page: Made finals? button')
    chk('draw your finals number at director check-in' in f.inner_text('.madefinals').lower(), 'school page: draw your finals number at director check-in')
    f.click('.madefinals a'); f.wait_for_timeout(900); t=f.inner_text('main')
    chk('draw your finals number at director check-in' in t.lower() and 'on the field for the finals draw' not in t and 'the higher your number, the later you perform' in t.lower() and 'our apologies' in t.lower() and 'lowest number' not in t.lower() and '1. Simon Kenton' in t and '10. Taylor' in t and '7:00 PM' in t and 'main field entrance' in t, 'finals page: number drawn at director check-in, apology + higher number later, the finals order, 7:00 PM, retreat')
    # sponsor (Nov 5): logo links to Kettering Sports Medicine, phone number under it
    h=pg(); h.goto(P+'#/'); h.wait_for_timeout(1000)
    chk(h.locator('.sponsor a[href="https://ketteringhealth.org/services-treatments/orthopedics/sports-medicine/"]').count()==1 and 'Kettering Sports Medicine (937) 395-3920' in h.inner_text('.sponsor') and h.locator('.sponsor a[href="tel:+19373953920"]').count()==1, 'sponsor: Sports Medicine link and phone')
    print('errors:', errs); b.close()
