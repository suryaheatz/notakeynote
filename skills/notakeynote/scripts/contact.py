#!/usr/bin/env python3
"""One picture of all slides (or only the slides with photos) for approval.
usage: python3 -I contact.py <built deck.html> <out.png> [--photos-only] [chrome path]"""
import math, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _browser import find_chrome
from playwright.sync_api import sync_playwright as sp
a = [x for x in sys.argv[1:] if x != '--photos-only']
only = '--photos-only' in sys.argv
src, out = a[0], a[1]
chrome = find_chrome(a[2] if len(a) > 2 else None)
with sp() as p:
    b = p.chromium.launch(executable_path=chrome)
    g = b.new_page(viewport={'width': 1920, 'height': 1000}); g.goto(pathlib.Path(src).resolve().as_uri()); g.wait_for_timeout(1200)
    g.click('[data-a=sorter]'); g.wait_for_timeout(300)
    if only:
        g.evaluate("document.querySelectorAll('#sorter .th').forEach(t=>{if(!t.querySelector('img'))t.remove()})")
    g.evaluate("""document.querySelectorAll('#sorter .th').forEach(t=>{const n=[...t.querySelectorAll('img[data-pic]')].map(i=>i.dataset.pic.replace('img/','')).join(', ');
      if(n){const c=document.createElement('div');c.textContent=n;c.style.cssText='font:600 15px sans-serif;color:#fff;margin-top:6px;max-width:260px;word-break:break-all';t.appendChild(c)}})""")
    n = g.locator('#sorter .th').count()
    if not n: sys.exit('no slides to show')
    g.set_viewport_size({'width': 1920, 'height': math.ceil(n / 7) * 230 + 160}); g.wait_for_timeout(600)
    g.locator('#sorter').screenshot(path=out)
    print(f'{n} slides -> {out}')
    b.close()
