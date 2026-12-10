"""Print the QR sign sheet to PDF with Chromium: python3 tools/qr_signs/to_pdf.py [signs.html] [out.pdf]"""
import os, sys
from playwright.sync_api import sync_playwright

here = os.path.dirname(os.path.abspath(__file__))
src = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'signs.html'))
out = sys.argv[2] if len(sys.argv) > 2 else 'Volunteer_check-in_QR_signs.pdf'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto('file://' + src); pg.wait_for_timeout(500)
    pg.pdf(path=out, format='Letter', print_background=True, prefer_css_page_size=True)
    b.close()
print('wrote', out)
