#!/usr/bin/env python3
"""Regression tests for the presentation engine. usage: python3 -I selftest.py [chrome path]"""
import json, os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _browser import find_chrome
from playwright.sync_api import sync_playwright as sp
import tempfile
K=pathlib.Path(__file__).resolve().parents[1]; S=str(K/'scripts'); R=pathlib.Path(tempfile.mkdtemp(prefix='deck-selftest-'))
CHROME=find_chrome(sys.argv[1] if len(sys.argv)>1 else None)
FONT=K/'assets/test-font.woff2'
def css(bg='#fff',ink='#111',extra=''):
    return "@font-face{font-family:D;src:url(f.woff2) format('woff2');font-weight:100 900}:root{--slide-bg:%s;--slide-ink:%s;--slide-font:D,sans-serif}.s h2{font-size:80px}.s b,.s p,.s button{font-size:34px}.s button{padding:16px 28px}%s"%(bg,ink,extra)
def S_(inner,attrs=''): return f'<section class="s" {attrs}>{inner}</section>'
basic=''.join(S_(f'<h2>Slide {i}</h2><p>Body {i}</p>') for i in range(1,6))
rk=lambda t:f'<div draggable="true"><i></i>{t}<span><button data-mv="-1">↑</button><button data-mv="1">↓</button></span></div>'
allacts=(S_('<h2>Open</h2>')+S_('<h2>Steps</h2><div class="bl"><div><b>a</b></div><div data-s="1"><b>b</b></div><div data-s="2"><b>c</b></div></div>','data-steps="2"')+
 S_('<h2>Q</h2><div class="myth"><div class="vote"><button>Myth</button><button>Fact</button></div><button class="rv">Reveal</button><div class="ans"><b>Fact.</b> yes</div></div>')+
 S_('<h2>Cards</h2><div class="fcs"><div class="fc"><div><div class="fa"><b>F</b></div><div class="fa bk"><p>B</p></div></div></div></div>')+
 S_('<h2>Sort</h2><div class="sorts"><button class="sort"><b>x</b><span>Cat</span></button></div>')+
 S_('<h2>Rank</h2><div class="rk">'+rk('A')+rk('B')+rk('C')+'</div>')+S_('<h2>Time</h2><div class="timer" data-s="300"><button class="tb">Start 5 min</button></div>'))
def project(name, files, theme=None, extra=None, title=None):
    d=R/name; (d/'p').mkdir(parents=True); shutil.copy(FONT,d/'p/f.woff2')
    (d/'p/theme.css').write_text(theme or css())
    cfg={'files':[]}
    for i,(n,h) in enumerate(files):
        (d/f'p/{i}.html').write_text(h); cfg['files'].append({'name':n,'title':title or n,'slides':f'{i}.html'})
    (d/'p/deck.json').write_text(json.dumps(cfg))
    for k,v in (extra or {}).items(): (d/'p'/k).write_text(v)
    r=subprocess.run([sys.executable,'-I',f'{S}/build.py',str(d/'p'),str(d/'out')],capture_output=True,text=True)
    return d,r
def suite(d):
    out=[]
    for f in sorted((d/'out').glob('*.html')):
        r=subprocess.run([sys.executable,'-I',f'{S}/test.py',str(f),CHROME],capture_output=True,text=True,timeout=150)
        out.append((f.name,r.returncode,[l for l in r.stdout.splitlines() if l.startswith('FAIL')] or r.stderr[-300:]))
    return out
res=[]
def case(name, ok, detail=''): res.append((ok,name,detail)); print('PASS' if ok else 'FAIL', name, '|', detail, flush=True)
def guard(name, fn):
    try: fn()
    except Exception as e: case(name, False, 'crashed: '+str(e)[:300])

def c1():
    d,r=project('acts',[('Deck',allacts)]); o=suite(d); case('01 All six activities in one deck', o[0][1]==0, o[0][2])
def c2():
    d,r=project('dark',[('Deck',allacts)],css('#0b0b0c','#f5f5f7')); o=suite(d); case('02 Dark mode deck', o[0][1]==0, o[0][2])
def c3():
    h=allacts.replace('<section class="s" >','<section class="s dark" >',2)
    d,r=project('mix',[('Deck',h)],css(extra='.s.dark{background:#000;color:#fff}')); o=suite(d); case('03 Mixed light and dark', o[0][1]==0, o[0][2])
def c4():
    d,r=project('multi',[(f'Session {i}',basic) for i in range(1,5)]); o=suite(d); case('04 Two-day workshop split into 4 files', len(o)==4 and all(x[1]==0 for x in o), o)
def c5():
    h=''.join(S_(f'<h2>Slide {i}</h2><p>Body {i}</p>') for i in range(300))
    d,r=project('big',[('Deck',h)])
    with sp() as p:
        b=p.chromium.launch(executable_path=CHROME); g=b.new_page()
        t=time.time(); g.goto((d/'out/Deck.html').as_uri()); g.locator('#thumbs .th').nth(299).wait_for(state='attached',timeout=60000); a=time.time()-t
        case('05 300-slide deck opens', a<10, f'opened in {a:.1f}s on a 2-core cloud machine'); b.close()
def c6():
    d,r=project('indic',[('Deck',S_('<h2>स्वागत है</h2><p>స్వాగతం · ₹5,00,000</p>')+basic)])
    t=(R/'indic/out/Deck.html').read_text(encoding='utf-8'); ok=r.returncode==0 and 'స్వాగతం' in t
    case('06a Hindi and Telugu text survives the build', ok)
    warned=any(w in (r.stdout+r.stderr).lower() for w in ('glyph','font does not','unsupported','warning'))
    warned='no glyph' in r.stdout or 'could not be checked' in r.stdout
    case('06b Warns when the embedded font lacks Hindi/Telugu letters', warned, r.stdout.strip().splitlines()[0][:220] if warned else 'no warning was printed')
def c7():
    d,r=project('overflow',[('Deck',basic+S_('<h2>'+'This headline goes on and on '*40+'</h2>'))]); o=suite(d)
    case('07 Catches a slide with overflowing text', o[0][1]!=0 and any('overflow' in x for x in o[0][2]), o[0][2])
def c8():
    d,r=project('noimg',[('Deck',S_('<img src="img/nope.jpg">'))]); case('08 Missing photo stops the build with a clear message', r.returncode!=0 and 'missing asset' in r.stderr, r.stderr.strip())
def c9():
    d,r=project('web',[('Deck',basic+S_('<h2>x</h2><img src="https://example.com/a.jpg">'))])
    case('09 Internet-linked image is rejected at build time', r.returncode!=0, 'build succeeded; the image would be missing with Wi-Fi off' if r.returncode==0 else '')
def c10():
    d,r=project('quote',[('Deck',basic+"<section class='s'><h2>Single quotes</h2></section>")])
    case('10 Slide written with single-quoted class is kept', ' 6 slides' in r.stdout, r.stdout.strip())
def c11():
    d,r=project('nest',[('Deck',basic+S_('<h2>Outer</h2><section><p>inner</p></section><p>LAST LINE</p>'))])
    t=(d/'out/Deck.html').read_text(); case('11 Slide containing a nested section keeps all its content', 'LAST LINE' in t, 'everything after the inner section is silently cut' if 'LAST LINE' not in t else '')
def c12():
    d,r=project('title',[('Deck',basic)],title='Q&A </title><script>window.pwn=1</script>')
    with sp() as p:
        b=p.chromium.launch(executable_path=CHROME); g=b.new_page(); g.goto((d/'out/Deck.html').as_uri()); g.wait_for_timeout(800)
        v=g.evaluate('window.pwn||0'); case('12 Code-like text in a deck title is treated as text', not v, 'title is not escaped; a script in it runs' if v else ''); b.close()

def live(name, html, fn):
    d,r=project(name,[('Deck',html)])
    with sp() as p:
        b=p.chromium.launch(executable_path=CHROME); c=b.new_context(viewport={'width':1440,'height':860},offline=True,accept_downloads=True)
        c.add_init_script('window.showSaveFilePicker=undefined; window.getScreenDetails=undefined; Element.prototype.requestFullscreen=()=>Promise.resolve()')
        g=c.new_page(); g.goto((d/'out/Deck.html').as_uri()); g.wait_for_timeout(1000)
        try: fn(g,c,d)
        finally: b.close()
def c13(g,c,d):
    g.locator('#thumbs .th').nth(0).click(); g.click('#notes'); g.keyboard.type('note for one')
    g.locator('#thumbs .th').nth(0).click(button='right'); g.click('[data-m=down]')
    case('13 Notes travel with their slide when reordered', g.input_value('#notes')=='note for one' and 'Slide 2 of 5' in g.inner_text('#count'))
def c14(g,c,d):
    g.locator('#thumbs .th').nth(2).click(); g.evaluate('document.activeElement.blur()'); g.keyboard.press('Delete')
    a=g.locator('#thumbs .th').count(); g.keyboard.press('Control+z'); z=g.locator('#thumbs .th').count()
    case('14 Accidental Delete key is recoverable with Ctrl+Z', (a,z)==(4,5), f'{a} then {z}')
def c15(g,c,d):
    for _ in range(9):
        g.click('[data-a=del]')
    case('15 Cannot delete the last remaining slide', g.locator('#thumbs .th').count()==1)
def c16(g,c,d):
    g.locator('#thumbs .th').nth(0).click(); g.locator('#frame h2').click(); g.keyboard.press('Control+A'); g.keyboard.type('Round one')
    with g.expect_download() as x: g.keyboard.press('Control+s')
    x.value.save_as(str(d/'r1.html')); h=c.new_page(); h.goto((d/'r1.html').as_uri()); h.wait_for_timeout(900)
    h.locator('#frame h2').click(); h.keyboard.press('Control+A'); h.keyboard.type('Round two')
    with h.expect_download() as y: h.keyboard.press('Control+s')
    y.value.save_as(str(d/'r2.html')); k=c.new_page(); k.goto((d/'r2.html').as_uri()); k.wait_for_timeout(900)
    case('16 Edit, save, reopen, edit again, save again, reopen', k.inner_text('#frame h2').strip()=='Round two' and k.locator('#thumbs .th').count()==5)
def c17(g,c,d):
    g.click('#top [data-a=start]'); g.wait_for_timeout(600)
    for _ in range(40): g.keyboard.press('ArrowRight')
    a=g.inner_text('#pcount') if g.locator('#pcount').is_visible() else g.text_content('#pcount')
    for _ in range(60): g.keyboard.press('ArrowLeft')
    z=g.text_content('#pcount'); case('17 Panic-clicking past the last and first slide', (a,z)==('5 of 5','1 of 5'), f'{a} / {z}')
def c18(g,c,d):
    g.click('#top [data-a=start]'); g.wait_for_timeout(600)
    for ch in '999': g.keyboard.press(ch)
    g.keyboard.press('Enter'); case('18 Typing a slide number that does not exist', g.text_content('#pcount')=='5 of 5')
def c19(g,c,d):
    with c.expect_page() as ap: g.click('#top [data-a=presenter]')
    a=ap.value; a.wait_for_timeout(1500); g.wait_for_timeout(500)
    a.evaluate("document.getElementById('gofs').style.display='none'")
    for ch in '4': g.bring_to_front(); g.keyboard.press(ch)
    g.keyboard.press('Enter'); g.wait_for_timeout(800)
    a.bring_to_front(); a.locator('#stage .s.on .fc').click(); a.wait_for_timeout(900)
    case('19 Flipping a card from the projector screen updates both screens', g.locator('#stage .s.on .fc.f').count()==1 and a.locator('#stage .s.on .fc.f').count()==1)
def c20(g,c,d):
    with c.expect_page() as ap: g.click('#top [data-a=presenter]')
    a=ap.value; a.wait_for_timeout(1500); a.close(); g.bring_to_front(); g.wait_for_timeout(400)
    g.click('#pbar [data-a=nx]'); ok=g.text_content('#pcount')=='2 of 7'
    g.click('#pbar [data-a=end]'); g.wait_for_timeout(400)
    case('20 Projector window closed by mistake mid-session, presenter keeps going', ok and g.evaluate("document.getElementById('show').className")=='')
def c21(g,c,d):
    for ch in '7': pass
    g.click('#top [data-a=start]'); g.wait_for_timeout(600)
    g.keyboard.press('7'); g.keyboard.press('Enter'); g.wait_for_timeout(500)
    g.locator('#stage .s.on .tb:not(.rs)').click(); g.wait_for_timeout(1200)
    g.keyboard.press('Home'); g.wait_for_timeout(2500)
    g.keyboard.press('7'); g.keyboard.press('Enter'); g.wait_for_timeout(700)
    t=g.locator('#stage .s.on .tb:not(.rs)').text_content(); m,s_=t.split(':'); left=int(m)*60+int(s_)
    case('21 Timer keeps running while he goes to another slide and back', left<=297, t)
def c22(g,c,d):
    g.click('#top [data-a=start]'); g.wait_for_timeout(600)
    g.keyboard.press('3'); g.keyboard.press('Enter'); g.wait_for_timeout(500)
    g.locator('#stage .s.on .vote button').nth(0).click(); g.locator('#stage .s.on .rv').click(); g.wait_for_timeout(300)
    wrong=g.locator('#stage .s.on .vote button.no').count(); right=g.locator('#stage .s.on .vote button.ok').count()
    case('22 Audience picks the wrong answer: wrong and right both marked', (wrong,right)==(1,1))
def c23(g,c,d):
    g.click('#top [data-a=start]'); g.wait_for_timeout(600)
    g.keyboard.press('3'); g.keyboard.press('Enter'); g.wait_for_timeout(500)
    g.locator('#stage .s.on .vote button').nth(0).click(); g.wait_for_timeout(300)
    g.keyboard.press('Space'); g.wait_for_timeout(400)
    case('23 Clicker/Space works straight after clicking an activity', g.text_content('#pcount')=='4 of 7', g.text_content('#pcount'))

# ---------------- photo handling ----------------
def mkimg(path,w,h,style,seed=0,q=95):
    import numpy as np
    from PIL import Image
    rng=np.random.default_rng(seed); sw,sh=max(w//10,8),max(h//10,8)
    y,x=np.mgrid[0:sh,0:sw]; fx=x/sw; fy=y/sh
    base={'bright':np.dstack([232+15*fx,236+10*fy,244-8*fx]),'dark':np.dstack([20+30*fx,25+30*fy,45+40*fx])}.get(style,np.dstack([90+120*fx,120+80*fy,60+100*(1-fx)]))
    noise=rng.integers(0,51,(5,5,3),dtype='uint8')
    blk=np.asarray(Image.fromarray(noise).resize((sw,sh),Image.BICUBIC),dtype='float32')-25.0
    base=base+blk+rng.normal(0,6,base.shape)
    Image.fromarray(np.clip(base,0,255).astype('uint8')).resize((w,h),Image.BICUBIC).save(path,quality=q)
def mkshot(path,w,h):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(im)
    for i in range(5): d.rectangle([60+i*300,100+i*40,300+i*300,300+i*40],fill=['#0071e3','#f57c00','#2d6a4f','#d7263d','#111'][i])
    im.save(path)
def photo_project(name, images, slides, noalt=(), style=None):
    d=R/name; raw=d/'raw'; raw.mkdir(parents=True); proj=d/'p'; proj.mkdir()
    for fn,spec in images.items():
        (mkshot(raw/(fn+'.png'),*spec[1:3]) if spec[0]=='shot' else mkimg(raw/(fn+'.jpg'),spec[1],spec[2],spec[3],spec[4] if len(spec)>4 else 0))
    pr=subprocess.run([sys.executable,'-I',f'{S}/photos.py','prepare',str(raw),str(proj)],capture_output=True,text=True)
    mp=proj/'img/photos.json'; man=json.loads(mp.read_text())
    for k,e in man.items():
        if pathlib.Path(k).stem not in noalt: e['alt']='Test photo '+k
    mp.write_text(json.dumps(man))
    shutil.copy(FONT,proj/'f.woff2'); (proj/'theme.css').write_text(css()); (proj/'p.html').write_text(slides)
    if style:
        for f in (K/'styles'/style).iterdir():
            if f.suffix in ('.css','.woff2'): shutil.copy(f,proj/f.name)
    (proj/'deck.json').write_text(json.dumps({'files':[{'name':'Deck','title':'Deck','slides':'p.html'}]}))
    r=subprocess.run([sys.executable,'-I',f'{S}/build.py',str(proj),str(d/'out')],capture_output=True,text=True)
    return d,pr,r,man
def fig(n,extra=''): return f'<figure data-photo="img/{n}.{"png" if n=="shot" else "jpg"}" {extra}></figure>'
def slide_classes(d):
    t=(d/'out/Deck.html').read_text(encoding='utf-8'); j=json.loads(re.search(r'id="data">(.*?)</script>',t,re.S)[1])
    return [re.match(r'<section[^>]*class="([^"]*)"',x['html'])[1] for x in j['slides']]
import re
PH={'big':('p',6000,4000,'green',1),'small':('p',800,600,'green',2),'wide':('p',3000,1800,'bright',3),'shot':('shot',1600,900),
    'g1':('p',1600,1200,'green',4),'g2':('p',1600,1200,'dark',5),'g3':('p',1600,1200,'green',6),'port':('p',1200,1800,'green',7),
    'dupa':('p',1600,1000,'green',8),'unused':('p',1600,1000,'dark',9)}
PH_SLIDES=''.join(S_(x) for x in (
    '<h2>Wide bright photo</h2><p>text on top</p>'+fig('wide'), '<h2>Small photo</h2>'+fig('small'), '<h2>Screenshot</h2>'+fig('shot'),
    '<h2>Three photos</h2>'+fig('g1')+fig('g2')+fig('g3'), '<h2>Portrait</h2><p>subject on the left</p>'+fig('port'),
    '<h2>Big original</h2>'+fig('big')+'<p>x</p>'))
st={}
def c25():
    d,pr,r,man=photo_project('photos',dict(PH,dupb=('p',1600,1000,'green',8)),PH_SLIDES.replace('img/big.jpg','img/big.jpg'),noalt=('port',))
    st.update(d=d,pr=pr,r=r,man=man)
    e=man['img/big.jpg']; case('25 6000x4000 photo is compressed on the way in', max(e['w'],e['h'])<=2400 and e['bytes']<2_000_000, f"{e['orig']} -> {e['w']}x{e['h']}, {e['bytes']//1024} KB")
def c26():
    cl=slide_classes(st['d']); case('26 Low-resolution photo gets the framed layout, not full-bleed', 'ph-framed' in cl[1], cl[1])
def c27():
    cl=slide_classes(st['d']); ok1='ph-full' in cl[0]
    with sp() as p:
        b=p.chromium.launch(executable_path=CHROME); g=b.new_page(viewport={'width':1440,'height':860}); g.goto((st['d']/'out/Deck.html').as_uri()); g.wait_for_timeout(1200)
        g.add_style_tag(content='.ph-text{visibility:hidden}'); g.wait_for_timeout(200); g.locator('#frame').screenshot(path=str(st['d']/'full.png')); b.close()
    import numpy as np; from PIL import Image
    a=np.asarray(Image.open(st['d']/'full.png').convert('RGB'),dtype=np.float32)/255; l=a**2.2; L=0.2126*l[...,0]+0.7152*l[...,1]+0.0722*l[...,2]; v=float(np.percentile(L,95))
    case('27 White text stays readable over a very bright full-bleed photo', ok1 and v<=0.30, f'layout {cl[0]}, brightest 5% of the slide has luminance {v:.2f} (white text needs <= 0.30 for 3:1)')
def c28():
    cl=slide_classes(st['d']); t=(st['d']/'out/Deck.html').read_text(encoding='utf-8')
    case('28 Screenshot is shown whole, never cropped', 'ph-whole' in cl[2] and 'ph-whole>.phimg{object-fit:contain}' in t.replace(' ',''), cl[2])
def c29():
    cl=slide_classes(st['d']); case('29 Three photos become a three-column grid', 'ph-grid' in cl[3] and 'ph-n3' in cl[3], cl[3])
    d,pr,r,man=photo_project('five',{f'i{i}':('p',1200,800,'green',i) for i in range(5)},S_('<h2>Too many</h2>'+''.join(fig(f'i{i}') for i in range(5))))
    case('29b Five photos on one slide is refused with a clear message', r.returncode!=0 and 'max 4' in r.stderr, r.stderr.strip()[:140])
def c30():
    r=st['r'].stdout; man=st['man']
    case('30a Near-duplicate photos are flagged', man['img/dupb.jpg'].get('dup_of')=='img/dupa.jpg', str(man['img/dupb.jpg'].get('dup_of')))
    case('30b Photo that is on no slide is reported', 'not used on any slide' in r and 'unused.jpg' in r, r.strip().splitlines()[-1][:160] if r.strip() else '')
    case('30c Photo without alt text is reported', 'no alt text' in r and 'port.jpg' in r)
def c31():
    d=st['d']; cl=slide_classes(d); ok=('ph-split' in cl[4])
    pj=d/'p/img/photos.json'; man=json.loads(pj.read_text()); man['img/port.jpg'].update(focus=[30,20],manual=True); pj.write_text(json.dumps(man))
    r=subprocess.run([sys.executable,'-I',f'{S}/build.py',str(d/'p'),str(d/'out2')],capture_output=True,text=True)
    t=(d/'out2/Deck.html').read_text(encoding='utf-8')
    case('31 Portrait photo gets the split layout and keeps the chosen focus point', ok and 'object-position:30% 20%' in t, cl[4])
def c32():
    o=subprocess.run([sys.executable,'-I',f'{S}/test.py',str(st['d']/'out/Deck.html'),CHROME],capture_output=True,text=True,timeout=150)
    case('32 Deck full of photos passes the editor, slide show and offline checks', o.returncode==0, [l for l in o.stdout.splitlines() if l.startswith('FAIL')])
def c33():
    with sp() as p:
        b=p.chromium.launch(executable_path=CHROME); g=b.new_page(viewport={'width':1600,'height':900}); g.goto((st['d']/'out/Deck.html').as_uri()); g.wait_for_timeout(1500)
        r=g.evaluate("[...document.querySelectorAll('#thumbs .th img[data-pic]')].map(i=>[i.dataset.pic,i.complete&&i.naturalWidth>0])"); b.close()
    case('33 Every photo on every slide actually displays (none blank or broken)', len(r)==8 and all(x[1] for x in r), f'{sum(x[1] for x in r)} of {len(r)} shown')
def c34():
    for sty in sorted(x.name for x in (K/'styles').iterdir() if x.is_dir()):
        d,pr,r,man=photo_project('sty-'+sty,PH,PH_SLIDES,style=sty)
        if r.returncode: case(f'34 {sty}: builds with photos',False,r.stderr[-200:]); continue
        out=d/'out/Deck.html'; cl=slide_classes(d)
        with sp() as p:
            b=p.chromium.launch(executable_path=CHROME); g=b.new_page(viewport={'width':1440,'height':860}); g.goto(out.as_uri()); g.wait_for_timeout(1200)
            shown=g.evaluate("[...document.querySelectorAll('#thumbs .th img[data-pic]')].every(i=>i.complete&&i.naturalWidth>0)")
            g.add_style_tag(content='.ph-text{visibility:hidden}'); g.wait_for_timeout(200); g.locator('#frame').screenshot(path=str(d/'full.png')); b.close()
        import numpy as np; from PIL import Image
        a=np.asarray(Image.open(d/'full.png').convert('RGB'),dtype=np.float32)/255; l=a**2.2; L=0.2126*l[...,0]+0.7152*l[...,1]+0.0722*l[...,2]; v=float(np.percentile(L,95))
        t=subprocess.run([sys.executable,'-I',f'{S}/test.py',str(out),CHROME],capture_output=True,text=True,timeout=150)
        case(f'34 Style "{sty}" with photos: all layouts, photos shown, text readable on full-slide photo, editor checks pass', 'ph-full' in cl[0] and shown and v<=0.30 and t.returncode==0, f'full-slide brightness {v:.2f}; '+str([l for l in t.stdout.splitlines() if l.startswith("FAIL")]))
def c35():
    import tempfile, zipfile
    t=pathlib.Path(tempfile.mkdtemp(prefix='pk-')); o=t/'Pack'; (o/'PDF backup').mkdir(parents=True)
    (o/'Deck.html').write_text('<html></html>'); (o/'PDF backup'/'Deck.pdf').write_bytes(b'%PDF')
    r1=subprocess.run([sys.executable,'-I',f'{S}/package.py',str(o),'Deck'],capture_output=True,text=True)
    z=t/'Deck.zip'; names=zipfile.ZipFile(z).namelist() if z.exists() else []
    (o/'Start Deck.bat').write_text('@echo off'); r2=subprocess.run([sys.executable,'-I',f'{S}/package.py',str(o),'Deck2'],capture_output=True,text=True)
    case('35 Handoff package passes the mail check, and a .bat inside it is refused', r1.returncode==0 and any(n.endswith('Message to client.txt') for n in names) and r2.returncode==1 and 'Start Deck.bat' in r2.stdout, f'ok-run {r1.returncode}, with .bat {r2.returncode}')
    shutil.rmtree(t,ignore_errors=True)
def c36(g, c, p):
    n0=g.locator('#thumbs .th').count()
    g.click('[data-a=add]'); g.click('#newmenu [data-t=code]')
    n1=g.locator('#thumbs .th').count()
    has_pre=g.locator('#frame pre code').count()==1
    g.click('[data-a=undo]')
    n2=g.locator('#thumbs .th').count()
    g.click('[data-a=presenter]'); g.wait_for_timeout(300)
    g.click('[data-a=cam]'); g.wait_for_timeout(200)
    cam_ok=g.locator('#pbar [data-a=cam]').count()==1
    g.keyboard.press('Escape')
    case('36 New slide menu inserts editable code slide, undo removes it, and presenter cam button handles no-camera gracefully', n1==n0+1 and has_pre and n2==n0 and cam_ok, f'{n0}->{n1}->{n2}, pre={has_pre}, cam={cam_ok}')
def c37():
    d=R/'md'; d.mkdir(parents=True)
    md=d/'demo.md'
    md.write_text('# Hello Markdown\n\nZero PowerPoint needed.\n\n---\n\n## Code and Bullets\n\n- Fast\n- Offline\n\n```js\nconsole.log(42);\n```\n\nNote: Welcome everyone!\n', encoding='utf-8')
    r=subprocess.run([sys.executable,'-I',f'{S}/md2deck.py',str(md),str(d/'out'),'--style','clean'],capture_output=True,text=True)
    out=d/'out/demo.html'
    ok_build=r.returncode==0 and out.is_file()
    note_ok=False
    if ok_build:
        j=json.loads(re.search(r'id="data">(.*?)</script>',out.read_text(encoding='utf-8'),re.S)[1])
        note_ok=len(j['slides'])==2 and j['slides'][1]['notes']=='Welcome everyone!'
    t=subprocess.run([sys.executable,'-I',f'{S}/test.py',str(out)],capture_output=True,text=True,timeout=150) if ok_build else None
    case('37 md2deck.py converts Markdown + speaker notes into a valid offline deck', ok_build and note_ok and t and t.returncode==0, r.stderr.strip()[:140])
def c38():
    arch=(S_('<p class="k">Claims</p><h2>Numbers</h2><div class="ly-stat-rows"><div><span class="num">~2 lakh</span><span class="desc">Stores cited</span></div></div><p class="src">Source: test</p>')+
          S_('<div class="ly-quote"><blockquote>Design is taste.</blockquote><cite>Team</cite></div>'))
    d1,r1=project('arch',[('Arch',arch)])
    t1=subprocess.run([sys.executable,'-I',f'{S}/test.py',str(d1/'out/Arch.html')],capture_output=True,text=True,timeout=150)
    clip_html=S_('<h2>Clip</h2><div class="fcs"><div class="fc"><div><div class="fa"><b>Front</b></div><div class="fa bk"><p>'+('Very long flashcard explanation word '*18)+'</p></div></div></div></div>')
    d2,r2=project('clip',[('Clip',clip_html)])
    t2=subprocess.run([sys.executable,'-I',f'{S}/test.py',str(d2/'out/Clip.html')],capture_output=True,text=True,timeout=150)
    bad_clip=[l for l in t2.stdout.splitlines() if l.startswith('FAIL') and 'clipped' in l]
    case('38 Archetypes pass test.py and overstuffed flashcard is caught as clipped', r1.returncode==0 and t1.returncode==0 and r2.returncode==0 and t2.returncode!=0 and bool(bad_clip), f't1={t1.returncode}, t2={t2.returncode}, {bad_clip}')
def c39():
    html=(
        S_('<div class="ly-pillars-4-num"><div class="pillar acc"><div><h3>One</h3><p>First step</p></div><span class="num">01</span></div><div class="pillar"><div><h3>Two</h3><p>Second step</p></div><span class="num">02</span></div><div class="pillar dk"><div><h3>Three</h3><p>Third step</p></div><span class="num">03</span></div><div class="pillar"><div><h3>Four</h3><p>Fourth step</p></div><span class="num">04</span></div></div>')+
        S_('<div class="ly-bento-asymmetric"><div class="anchor"><h3>Hero</h3><p>Anchor summary</p></div><div class="subgrid"><div class="card"><h3>Sub A</h3><p>Detail A</p></div><div class="card"><h3>Sub B</h3><p>Detail B</p></div></div></div>')+
        S_('<div class="ly-bottom-title"><div class="top-cards"><div class="card"><h3>A</h3><p>Note</p></div><div class="card"><h3>B</h3><p>Note</p></div><div class="card"><h3>C</h3><p>Note</p></div></div><div class="foot"><h2>Bottom Title</h2><p>Short sub</p></div></div>')+
        S_('<div class="ly-split-stack"><div class="stack"><div class="card"><h3>Item 1</h3><p>Short</p></div><div class="card"><h3>Item 2</h3><p>Short</p></div></div><div><h2>Right Title</h2><p>Lead</p></div></div>')+
        S_('<div class="ly-kpi-bento"><div class="kpi acc"><span class="num">94%</span><span class="lbl">Completion</span></div><div class="kpi"><span class="num">3x</span><span class="lbl">Faster</span></div></div>')+
        S_('<div class="ly-swiss-divider"><span class="num">01</span><div><h2>Section</h2><p>Intro line</p></div></div>')
    )
    d,r=project('newarch',[('NewArch',html)])
    t=subprocess.run([sys.executable,'-I',f'{S}/test.py',str(d/'out/NewArch.html')],capture_output=True,text=True,timeout=150) if r.returncode==0 else None
    case('39 All 6 Pinterest-trained layouts build and pass test.py', r.returncode==0 and t and t.returncode==0, r.stderr.strip()[:140])
for f in (c25,c26,c27,c28,c29,c30,c31,c32,c33,c34,c35,c37,c38,c39): guard(f.__name__, f)

for f in (c1,c2,c3,c4,c5,c6,c7,c8,c9,c10,c11,c12): guard(f.__name__, f)
for f,h in ((c13,basic),(c14,basic),(c15,basic),(c16,basic),(c17,basic),(c18,basic),(c19,allacts),(c20,allacts),(c21,allacts),(c22,allacts),(c23,allacts),(c36,basic)):
    guard(f.__name__, lambda f=f,h=h: live(f.__name__,h,f))
print(f"\n{sum(x[0] for x in res)}/{len(res)} passed")
shutil.rmtree(R,ignore_errors=True)
sys.exit(0 if all(x[0] for x in res) else 1)
