"""Shared steps for the browser tests: check in with the one day code (rehearsal word DAY) and pick a job in the two-layer picker."""
def checkin(pg, U, name, typ, job=None, clock=None, wait=1200):
    pg.goto(U + '?t=DAY' + (f'&clock={clock}' if clock else '')); pg.wait_for_timeout(1500)
    pg.fill('input[placeholder="First name"]', name); pg.click('text=Next'); pg.wait_for_timeout(250)
    pg.click(f'.jobpick button:has-text("{typ}")'); pg.wait_for_timeout(250)
    if job: pg.click(f'.jobpick button:has-text("{job}")'); pg.wait_for_timeout(250)
    pg.click('text=Yes, go!'); pg.wait_for_timeout(wait)
def control(pg, U, clock=None):
    pg.goto(U + '?t=CONTROL' + (f'&clock={clock}' if clock else '')); pg.wait_for_timeout(1500)
    if pg.is_visible('input[aria-label="Your name"]'): pg.fill('input[aria-label="Your name"]', 'Jarrett'); pg.click('text=Continue'); pg.wait_for_timeout(400)
