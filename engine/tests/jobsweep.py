from playwright.sync_api import sync_playwright
import json
U='http://localhost:4179/'; P='http://localhost:4181/'
with sync_playwright() as p:
    b=p.chromium.launch()
    pub=b.new_page(); pub.goto(P+'#/volunteer'); pub.wait_for_timeout(1500)
    pubjobs=pub.locator('.vrole h3, .vrole h2, .vrole b.title').all_inner_texts()
    print('PUBLIC volunteer page cards:', len(pubjobs)); print(pubjobs)
    pub.goto(P+'#/crew'); pub.wait_for_timeout(1200); print('PUBLIC #/crew:', pub.url, pub.inner_text('main')[:300].replace('\n',' | '))
    ctx=b.new_context(); g=ctx.new_page(); g.goto(U+'?t=DAY'); g.wait_for_timeout(1500)
    print('after ?t=DAY ->', g.url)
    print('HELLO:', g.inner_text('main')[:200].replace('\n',' | '))
    if g.is_visible('input[placeholder="First name"]'):
        g.fill('input[placeholder="First name"]','Pat'); g.click('text=Next'); g.wait_for_timeout(400)
        print('HELLO jobs (staff):', g.locator('.jobpick button b').all_inner_texts())
    g.goto(U+'#/'); g.wait_for_timeout(1000); print('INTERNAL HOME:', g.inner_text('main')[:600].replace('\n',' | '))
    g.goto(U+'#/crew'); g.wait_for_timeout(1000); print('INTERNAL #/crew links:', g.locator('main a').all_inner_texts()[:80])
    g.goto(U+'#/volunteer'); g.wait_for_timeout(1000); print('INTERNAL #/volunteer cards:', len(g.locator('.vrole').all()))
    g.goto(U+'#/staff'); g.wait_for_timeout(1500)
    if g.is_visible('input[aria-label="Your name"]'): g.fill('input[aria-label="Your name"]','Pat'); g.click('text=Continue'); g.wait_for_timeout(400)
    print('STAFF post picker:', g.locator('.postopt b').all_inner_texts())
    b.close()
