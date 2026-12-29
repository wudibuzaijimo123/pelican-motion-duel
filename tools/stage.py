"""Save an actual working snapshot before continuing the illustration."""
from pathlib import Path
import sys, shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
name=sys.argv[1]
html=root/'codex.html'
out=root/'previews'/name
if not name.startswith('_') and not out.with_suffix('.html').exists(): shutil.copyfile(html,out.with_suffix('.html'))
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--disable-background-networking'])
    page=browser.new_page(viewport={'width':1000,'height':800},offline=True)
    page.on('pageerror',lambda e:print(e))
    page.goto(html.as_uri()+'?still')
    for i,t in enumerate(sys.argv[2:] or [0]):
        page.evaluate('t=>rideClock.seek(+t)',t)
        page.screenshot(path=str(out)+('' if not i else '-%s'%i)+'.png')
    browser.close()
