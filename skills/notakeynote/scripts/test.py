#!/usr/bin/env python3
"""Offline end-to-end check of a built presentation. usage: python3 -I test.py <file.html> [chrome path]
Exercises whichever activities the deck contains. Exits non-zero on any FAIL."""
import os, pathlib, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _browser import find_chrome
from playwright.sync_api import sync_playwright as sp
u = pathlib.Path(sys.argv[1]).resolve().as_uri(); bad = []
def ok(c, t):
    print('PASS' if c else 'FAIL', t); bad.extend([] if c else [t])
with sp() as p:
    b = p.chromium.launch(executable_path=find_chrome(sys.argv[2] if len(sys.argv) > 2 else None))
    c = b.new_context(viewport={'width': 1440, 'height': 860}, offline=True, accept_downloads=True)
    c.add_init_script('window.showSaveFilePicker=undefined; window.getScreenDetails=undefined')
    g = c.new_page(); errs = []; net = []
    g.on('pageerror', lambda e: errs.append(str(e)))
    g.on('request', lambda r: net.append(r.url) if r.url.startswith('http') else None)
    g.goto(u); g.wait_for_timeout(1500)
    n = g.locator('#thumbs .th').count(); ok(n > 0, f'{n} thumbnails')
    ok(g.evaluate("async()=>{await document.fonts.ready;return ![...document.fonts].some(f=>f.status=='error')}"), 'no font failed to load')
    ok(g.evaluate("[...document.querySelectorAll('img')].every(i=>i.naturalWidth>0)"), 'all images embedded')
    ov = g.evaluate("""()=>{const bad=[],clip=[],host=document.createElement('div');host.style.cssText='position:fixed;left:0;top:0;width:1920px;height:1080px;visibility:hidden';document.body.append(host);
      JSON.parse(document.getElementById('data').textContent).slides.forEach((m,j)=>{host.innerHTML=m.html;const s=host.firstElementChild;s.classList.add('on');const r=s.getBoundingClientRect();
        s.querySelectorAll('.myth').forEach(x=>x.classList.add('open'));
        for(const e of s.querySelectorAll('h1,h2,h3,p,b,button,li,img')){const q=e.getBoundingClientRect();if(q.width&&!e.closest('.fc')&&(q.bottom>r.bottom+2||q.right>r.right+2||q.top<r.top-2||q.left<r.left-2)){bad.push(j+1);break}}
        for(const e of s.querySelectorAll('.fa,.card,.ans,.rk>div,.sort')){if(e.clientHeight&&e.scrollHeight>e.clientHeight+3){clip.push(j+1);break}}});
      host.remove();return [bad,clip]}""")
    ok(not ov[0], f'no overflowing slides {ov[0]}')
    ok(not ov[1], f'no clipped cards/activities {ov[1]}')
    if g.locator('#frame [data-ed]').count():
        g.locator('#frame [data-ed]').first.click(); g.keyboard.press('Control+A'); g.keyboard.type('Edited line')
        ok('edited line' in g.locator('#frame').inner_text().lower(), 'text editing')
        g.keyboard.press('Escape'); g.click('[data-a=undo]')
        ok('Edited line' not in g.locator('#frame').inner_text(), 'undo')
    g.click('[data-a=dup]'); ok(g.locator('#thumbs .th').count() == n + 1, 'duplicate')
    g.click('[data-a=del]'); ok(g.locator('#thumbs .th').count() == n, 'delete')
    g.locator('#thumbs .th').nth(0).click()
    g.click('#notes'); g.keyboard.type('Private note 123')
    g.click('[data-a=sorter]'); ok(g.locator('#sorter .th').count() == n, 'slide sorter'); g.click('[data-a=normal]')
    saved = os.path.join(tempfile.mkdtemp(), 'saved.html')
    with g.expect_download() as d: g.keyboard.press('Control+s')
    d.value.save_as(saved)
    g.click('#top [data-a=start]'); g.wait_for_timeout(900)
    ok(g.evaluate("document.getElementById('show').className") == 'full', 'slide show starts')
    cur = "[...document.querySelectorAll('#stage .s')].findIndex(x=>x.classList.contains('on'))"
    def jump(sel):
        j = g.evaluate("s=>[...document.querySelectorAll('#stage .s')].findIndex(x=>x.querySelector(s))", sel)
        if j < 0: print('n/a ', sel); return False
        for ch in str(j + 1): g.keyboard.press(ch)
        g.keyboard.press('Enter'); g.wait_for_timeout(600)
        ok(g.evaluate(cur) == j, f'jump to {sel}'); return True
    on = '#stage .s.on '
    if jump('.myth .vote'):
        g.locator(on + '.vote button').first.click(); g.locator(on + '.rv').click(); g.wait_for_timeout(400)
        ok(g.locator(on + '.myth.open').count() == 1, 'vote and reveal')
    if jump('.fc'):
        g.locator(on + '.fc').first.click(); ok(g.locator(on + '.fc.f').count() == 1, 'flashcard flip')
    if jump('.sort'):
        g.locator(on + '.sort').first.click(); ok(g.locator(on + '.sort.f').count() == 1, 'sort tile')
    if jump('.rk [data-mv]'):
        a = g.locator(on + '.rk').first.inner_text(); g.locator(on + '.rk [data-mv="1"]').first.click()
        ok(g.locator(on + '.rk').first.inner_text() != a, 'ranking')
    if jump('.timer'):
        t = g.locator(on + '.tb:not(.rs)'); t.click(); g.wait_for_timeout(2300); ok(':' in t.inner_text(), 'timer runs')
    if jump('.bl [data-s]'):
        k = g.locator(on + '.bl .h').count(); g.keyboard.press('ArrowRight'); g.wait_for_timeout(300)
        ok(g.locator(on + '.bl .h').count() < k, 'bullets reveal')
    g.keyboard.press('Escape'); g.wait_for_timeout(500)
    ok(g.evaluate("document.getElementById('show').className") == '', 'Esc ends show')
    g.locator('#thumbs .th').nth(0).click()
    with c.expect_page() as ap: g.click('#top [data-a=presenter]')
    a = ap.value; a.wait_for_timeout(1500)
    ok(a.locator('#stage .s').count() == n, 'audience window has the slides')
    ok('Private note 123' in g.inner_text('#pnotes'), 'notes show to presenter')
    ok('Private note 123' not in a.locator('body').inner_text(), 'notes hidden from audience')
    if n > 1:
        g.click('#pbar [data-a=nx]'); g.wait_for_timeout(700)
        ok(g.evaluate(cur) == a.evaluate(cur), 'audience follows presenter')
    g.click('#pbar [data-a=black]'); ok(a.locator('#blk.on').count() == 1, 'black screen reaches audience')
    g.click('#pbar [data-a=black]'); g.click('#pbar [data-a=end]'); g.wait_for_timeout(600)
    ok(a.is_closed(), 'ending closes audience window')
    s = c.new_page(); s.goto(pathlib.Path(saved).as_uri()); s.wait_for_timeout(1500)
    ok(s.locator('#thumbs .th').count() == n and s.input_value('#notes') == 'Private note 123', 'saved copy reopens with notes')
    ok(not errs, f'no script errors {errs}')
    ok(not net, f'no internet requests {net}')
    b.close()
sys.exit(1 if bad else 0)
