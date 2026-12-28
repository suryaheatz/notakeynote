#!/usr/bin/env python3
"""Add optional launchers (as .bat.txt so email does not block them), backup PDFs and a How to present sheet next to the built files.
usage: python3 -I handoff.py <out dir> [chrome path]"""
import glob, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _browser import find_chrome
from playwright.sync_api import sync_playwright as sp
out = sys.argv[1]; os.makedirs(f'{out}/PDF backup', exist_ok=True)
files = sorted(glob.glob(f'{out}/*.html'))
first = pathlib.Path(files[0]).stem
howto = '''<!DOCTYPE html><meta charset="utf-8"><style>
@page{size:A4;margin:10mm 16mm}body{font:10pt/1.35 Arial,sans-serif;color:#1D1D1F}
h1{font-size:21pt;margin:0 0 2mm}p.s{color:#6E6E73;margin:0 0 5mm}h2{font-size:11.5pt;color:#C43E1C;margin:3.5mm 0 1mm}
ol,ul{margin:0;padding-left:6mm}li{margin:1mm 0}table{border-collapse:collapse;width:100%}td{padding:1mm 0;border-bottom:1px solid #E3E3E8}td:first-child{width:52mm;font-weight:600}
</style><h1>How to present</h1><p class="s">No internet needed. Nothing to install.</p>
<h2>Open a presentation</h2><ol><li>Copy the whole folder to the laptop (if it came as a zip, right-click and choose Extract All first).</li><li>Double-click the <b>.html</b> file for the presentation you want. It opens in your browser. Nothing to install.</li><li>Click <b>From beginning</b> or press <b>F5</b>: the slides fill the screen and the audience sees no tabs.</li></ol>
<h2>Optional: a window with no tabs at all</h2><ul><li>Email often blocks .bat files, so the launcher comes as a .txt. Rename <b>Optional launcher - Start ... .bat.txt</b> to end in <b>.bat</b> (in File Explorer, View, Show, File name extensions, to see the ending). Double-click it to open the presentation in its own Edge window.</li></ul>
<h2>Present with a projector</h2><ol><li>Connect the projector.</li><li>Press <b>Windows key + P</b> and choose <b>Extend</b>.</li><li>Click the orange <b>Presenter view</b> button. If the browser asks about pop-ups or managing windows, click Allow.</li><li>Drag the Audience view window to the projector screen (or press <b>Windows + Shift + Right arrow</b>).</li><li>Click the orange <b>full screen</b> button in that window.</li><li>Present from your laptop screen. Notes stay with you.</li></ol>
<h2>Present on one screen</h2><ul><li>Click <b>From beginning</b>, or press <b>F5</b>. Press <b>Esc</b> to stop.</li></ul>
<h2>While presenting</h2><table>
<tr><td>Next</td><td>Right arrow, Space, or the clicker</td></tr><tr><td>Back</td><td>Left arrow</td></tr><tr><td>Go to slide 25</td><td>Type 25, press Enter</td></tr><tr><td>See all slides</td><td>G, or the grid button, in Presenter view</td></tr><tr><td>Black screen</td><td>B (press again to come back)</td></tr><tr><td>Pen or laser</td><td>Buttons under the current slide</td></tr><tr><td>Activities</td><td>Click them: cards flip, Reveal shows the answer, Start runs the timer</td></tr><tr><td>End</td><td>Esc</td></tr></table>
<h2>Change a slide</h2><ul><li>Click any text and type. Click below the slide to add notes.</li><li>Right-click a slide on the left to duplicate, move or delete it. Drag to reorder.</li><li>Press <b>Ctrl + S</b> to save over the same file. If it lands in Downloads instead, move it back into this folder.</li></ul>
<h2>If nothing works</h2><ul><li>Open the PDF in <b>PDF backup</b> and press Ctrl + L for full screen. Same slides, without the activities.</li></ul>'''
with sp() as p:
    b = p.chromium.launch(executable_path=find_chrome(sys.argv[2] if len(sys.argv) > 2 else None)); g = b.new_page(viewport={'width': 1920, 'height': 1080})
    for f in files:
        n = pathlib.Path(f).stem
        bat = '@echo off\r\nsetlocal\r\nset "F=%~dp0' + n + '.html"\r\nwhere msedge >nul 2>&1 && (start "" msedge --app="file:///%F%" --start-maximized & exit /b)\r\nwhere chrome >nul 2>&1 && (start "" chrome --app="file:///%F%" --start-maximized & exit /b)\r\nstart "" "%F%"\r\n'
        open(f'{out}/Optional launcher - Start {n}.bat.txt', 'w', newline='').write(bat)
        g.goto(pathlib.Path(f).resolve().as_uri()); g.wait_for_timeout(1500)
        g.evaluate('''()=>{const D=JSON.parse(document.getElementById('data').textContent);
          document.getElementById('app').remove();
          const st=document.createElement('style');st.textContent=`@page{size:1920px 1080px;margin:0}html,body{margin:0;overflow:visible!important;height:auto!important;background:#fff!important}
          *,*::before,*::after{transition:none!important}.pg{position:relative;width:1920px;height:1080px;overflow:hidden;break-after:page;color:var(--slide-ink);font-family:var(--slide-font)}.pg:last-child{break-after:auto}.pg .s{opacity:1;visibility:visible}.pg .ans{display:block}.pg .rv,.pg .timer{display:none}`;document.head.append(st);
          D.slides.forEach((m,j)=>{const d=document.createElement('div');d.className='pg';d.innerHTML=m.html;
            if(j&&D.header){const h=document.createElement('div');h.className='hd2';h.textContent=D.header;d.firstElementChild.append(h)}
            document.body.append(d)})}''')
        g.wait_for_timeout(500)
        g.pdf(path=f'{out}/PDF backup/{n}.pdf', print_background=True, prefer_css_page_size=True)
    g.set_content(howto); g.pdf(path=f'{out}/How to present.pdf', prefer_css_page_size=True, print_background=True)
    b.close()
print(sorted(os.listdir(out)))
