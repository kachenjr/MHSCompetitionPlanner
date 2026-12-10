from playwright.sync_api import sync_playwright
from flow import checkin
U='http://localhost:4179/'
def chk(c,m): print(('OK   ' if c else 'FAIL ')+m)
def name(pg,n):
    if pg.is_visible('input[aria-label="Your name"]'): pg.fill('input[aria-label="Your name"]',n); pg.click('text=Continue'); pg.wait_for_timeout(300)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(); errs=[]
    st=ctx.new_page(); st.set_viewport_size({'width':390,'height':844}); st.on('pageerror',lambda e:errs.append(str(e)))
    checkin(st,U,'Pat','Parking & traffic','Parking crew'); name(st,'Pat')
    if '#/staff' not in st.url: st.goto(U+'#/staff'); st.wait_for_timeout(1200); name(st,'Pat')
    if st.is_visible('.postpick'): st.click('.postpick button >> nth=0'); st.wait_for_timeout(300)
    chk(st.is_visible('.msgbtn'),'staff header has the message button'); chk(st.locator('.msgcount').count()==0,'no unread yet')
    c=ctx.new_page(); c.set_viewport_size({'width':1280,'height':900}); c.on('pageerror',lambda e:errs.append(str(e)))
    c.goto(U+'?t=CONTROL'); c.wait_for_timeout(1500); name(c,'Jarrett')
    chk(c.is_visible('.msgbtn'),'control header has it too')
    sel=c.locator('select').filter(has_text='Everyone').first
    opts=sel.locator('option').all_inner_texts(); print('   to options:',opts[:6])
    c.fill('textarea, input[placeholder*="essage"]','Gate B: send the next truck to lane 3'); c.keyboard.press('Enter') if False else None
    c.locator('form:has(textarea), form:has(input[placeholder*="essage"])').locator('button[type=submit], button:has-text("Send")').first.click(); c.wait_for_timeout(1500)
    st.wait_for_timeout(1000)
    n=st.locator('.msgcount').inner_text() if st.locator('.msgcount').count() else '0'; chk(n=='1',f'staff sees 1 unread ({n})')
    st.screenshot(path='msg1.png',clip={'x':0,'y':0,'width':390,'height':120})
    st.wait_for_timeout(7500)   # pop-up gone
    st.click('.msgbtn'); st.wait_for_timeout(400); t=st.inner_text('.sheet'); chk('send the next truck' in t,'sheet lists the message'); st.screenshot(path='msg2.png')
    st.click('.sheethead button'); st.wait_for_timeout(300); chk(st.locator('.msgcount').count()==0,'badge clears once read')
    st.reload(); st.wait_for_timeout(1500); chk(st.locator('.msgcount').count()==0,'still read after reload')
    print('errors:',errs[:3]); b.close()
