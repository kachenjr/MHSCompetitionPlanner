import sys,asyncio
from playwright.sync_api import sync_playwright
src,out,w=sys.argv[1],sys.argv[2],int(sys.argv[3]); bgc=sys.argv[4] if len(sys.argv)>4 else 'transparent'
svg=open(src).read()
import re
vb=list(map(float,re.search(r'viewBox="([^"]+)"',svg).group(1).split()))
h=round(w*vb[3]/vb[2])
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':w,'height':h})
    pg.set_content(f'<html><body style="margin:0;background:{bgc}"><img src="file://{__import__("os").path.abspath(src)}" style="width:{w}px;height:{h}px;display:block"></body></html>')
    pg.goto('file://'+__import__("os").path.abspath(src)) if False else None
    pg.set_content(f'<html><body style="margin:0;background:{bgc}">'+re.sub(r'<\?xml[^>]*>','',svg).replace('<svg ',f'<svg style="width:{w}px;height:{h}px;display:block" ',1)+'</body></html>')
    pg.screenshot(path=out,omit_background=(bgc=='transparent'),full_page=False)
    b.close()
