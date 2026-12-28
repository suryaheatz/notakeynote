#!/usr/bin/env python3
"""Build self-contained PowerPoint-style presentation files.
usage: python3 -I build.py <project dir> <out dir>

<project dir> holds deck.json, theme.css, the slide HTML files and any fonts/images they reference.
See references/authoring.md for the format."""
import base64, functools, html as H, io, json, mimetypes, os, re, sys
from html.parser import HTMLParser
proj, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
rd = lambda p: open(p, encoding='utf-8').read()
mimetypes.add_type('font/woff2', '.woff2')

@functools.lru_cache(None)
def uri(path):
    full = os.path.join(proj, path)
    if not os.path.isfile(full): sys.exit(f'missing asset: {path}')
    return 'data:%s;base64,%s' % (mimetypes.guess_type(full)[0] or 'application/octet-stream', base64.b64encode(open(full, 'rb').read()).decode())
keep = ('data:', '#')
remote = re.compile(r'''^\s*(https?:)?//''', re.I)

class Slides(HTMLParser):
    """Top-level <section class="s"> blocks, sliced from the source as written. Also collects visible text and remote assets."""
    def __init__(self, src, name):
        super().__init__()
        self.src, self.name, self.out, self.depth, self.start, self.text, self.remote, self.skip = src, name, [], 0, None, [], [], 0
        self.lines = [0] + [m.end() for m in re.finditer('\n', src)]
        self.feed(src); self.close()
        if self.depth: sys.exit(f'{name}: a <section> is never closed')
    def at(self):
        l, c = self.getpos(); return self.lines[l - 1] + c
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('img', 'source', 'video', 'audio', 'iframe', 'script', 'link', 'embed'):
            for k in ('src', 'srcset', 'poster') + (('href',) if tag == 'link' else ()):
                if a.get(k) and remote.match(a[k]): self.remote.append(a[k])
        if tag in ('style', 'script'): self.skip += 1
        if tag != 'section': return
        if self.depth == 0:
            if 's' not in (a.get('class') or '').split(): sys.exit(f'{self.name} line {self.getpos()[0]}: top-level <section> without class "s"; it would not become a slide')
            self.start = self.at()
        self.depth += 1
    def handle_endtag(self, tag):
        if tag in ('style', 'script'): self.skip = max(0, self.skip - 1)
        if tag != 'section' or not self.depth: return
        self.depth -= 1
        if self.depth == 0: self.out.append(self.src[self.start:self.src.index('>', self.at()) + 1])
    def handle_data(self, d):
        if not self.skip: self.text.append(d)

def no_remote(found, where):
    if found: sys.exit(f'internet link in {where}: {found[0]}\nDownload the file into the project folder and reference it locally; the deck must work with Wi-Fi off.')
def css_remote(text):
    return [m[1] or m[2] for m in re.finditer(r'''url\(\s*['"]?\s*((?:https?:)?//[^'")\s]+)|@import\s+['"]((?:https?:)?//[^'"]+)''', text, re.I)]

def check_glyphs(theme, text, where):
    chars = {c for c in text if ord(c) > 127 and c.isprintable() and not c.isspace()}
    if not chars: return
    fonts = [m[2] for m in re.finditer(r'''url\((['"]?)([^'")]+\.(?:woff2?|ttf|otf))\1\)''', theme, re.I)]
    try:
        from fontTools.ttLib import TTFont
        have = set()
        for f in fonts: have |= set(TTFont(os.path.join(proj, f)).getBestCmap())
    except Exception as e:
        print(f'WARNING {where}: has non-English characters and font coverage could not be checked ({type(e).__name__}). pip install fonttools brotli, or check these slides by eye.'); return
    missing = sorted(c for c in chars if ord(c) not in have)
    if missing:
        print(f'WARNING {where}: the embedded fonts have no glyph for {len(missing)} character(s), e.g. {" ".join(missing[:8])}. They will render in whatever font the laptop has. Add a font that covers this script (e.g. @fontsource/noto-sans-devanagari, @fontsource/noto-sans-telugu).')

def inline(text):
    text = re.sub(r'''url\((['"]?)([^'")]+)\1\)''', lambda m: m[0] if m[2].startswith(keep) else 'url(%s)' % uri(m[2]), text)
    return re.sub(r'''(<img\b[^>]*?\bsrc=)(["'])([^"']+)\2''', lambda m: m[0] if m[3].startswith(keep) else m[1] + m[2] + uri(m[3]) + m[2], text)

cfg = json.loads(rd(os.path.join(proj, 'deck.json')))

# ---- photo layouts: <figure data-photo="img/x.jpg"></figure> on a slide is replaced by a layout chosen from the photo ----
MAN = {}
_mp = os.path.join(proj, 'img', 'photos.json')
if os.path.isfile(_mp): MAN = json.load(open(_mp, encoding='utf-8'))
FIG = re.compile(r'<figure\b([^>]*\bdata-photo=(["\'])(.+?)\2[^>]*)>\s*</figure>', re.S)
USED = set()

def choose(metas):
    if len(metas) > 1: return 'grid'
    m = metas[0][1]; w, h = m['w'], m['h']
    if m.get('kind') == 'graphic': return 'whole'
    if w < 1000: return 'framed'
    if w / h >= 1.5 and w >= 1920: return 'full'
    if w / h <= 0.9: return 'split'
    return 'split' if w >= 1400 else 'framed'

def photo_slide(sec, name, idx):
    figs = list(FIG.finditer(sec))
    if not figs: return sec
    where = f'{name} slide {idx}'
    if len(figs) > 4: sys.exit(f'{where}: {len(figs)} photos on one slide (max 4). Split them over two slides.')
    metas = []
    for m in figs:
        p = m[3]
        if p not in MAN: sys.exit(f'{where}: {p} is not in img/photos.json. Run scripts/photos.py prepare first and use the names it prints.')
        if not os.path.isfile(os.path.join(proj, p)): sys.exit(f'{where}: missing asset: {p}')
        USED.add(p); metas.append((p, MAN[p], m))
        if not MAN[p].get('alt'): print(f'WARNING {where}: {p} has no alt text in photos.json')
        if MAN[p]['bytes'] > 1_500_000: print(f'WARNING {where}: {p} is {MAN[p]["bytes"] // 1024} KB; run photos.py prepare to compress it')
    a0 = figs[0][1]
    ov = re.search(r'data-layout=(["\'])(\w+)\1', a0)
    layout = ov[2] if ov else choose(metas)
    if layout not in ('full', 'split', 'framed', 'whole', 'grid'): sys.exit(f'{where}: unknown data-layout "{layout}"')
    if layout == 'grid' and len(metas) == 1: pass
    if layout in ('full', 'split') and metas[0][1]['w'] < 1400: print(f'WARNING {where}: {metas[0][0]} is only {metas[0][1]["w"]}px wide; it will look soft at {layout} size')
    mo = re.match(r'(<section\b[^>]*>)(.*)</section>\s*$', sec, re.S)
    open_tag, inner = mo.groups()
    inner = FIG.sub('', inner)
    cls = ['ph-' + layout]
    if layout == 'grid': cls.append(f'ph-n{len(metas)}')
    if re.search(r'data-side=(["\'])left\1', a0): cls.append('ph-left')
    if not re.sub(r'<[^>]+>|\s', '', inner): cls.append('ph-solo')
    open_tag = re.sub(r'class=(["\'])(.*?)\1', lambda m: f'class={m[1]}{m[2]} {" ".join(cls)}{m[1]}', open_tag, count=1)
    figs_html = ''
    for p, m, _ in metas:
        fx, fy = m.get('focus', [50, 50]); style = f'object-position:{fx}% {fy}%'
        if layout == 'full':
            need = 0.2; a = 0 if m['lum95'] <= need else 1 - (need / m['lum95']) ** (1 / 2.2)
            style_f = f' style="--ov:{min(0.85, max(0.25, a)):.2f}"'
        else: style_f = ''
        c = ' contain' if m.get('kind') == 'graphic' and layout == 'grid' else ''
        figs_html += f'<figure class="ph{c}"{style_f}><img data-pic="{p}" src="{p}" alt="{H.escape(m.get("alt", ""), quote=True)}" style="{style}"></figure>'
    return open_tag + figs_html + '<div class="ph-text">' + inner + '</div></section>'

theme = rd(os.path.join(proj, 'theme.css'))
no_remote(css_remote(theme), 'theme.css')
css = rd(f'{assets}/app.css') + rd(f'{assets}/activities.css') + rd(f'{assets}/photos.css') + rd(f'{assets}/layouts.css') + inline(theme)
for f in cfg['files']:
    raw = rd(os.path.join(proj, f['slides']))
    parsed = Slides(raw, f['slides'])
    no_remote(parsed.remote + css_remote(raw), f['slides'])
    check_glyphs(theme, ''.join(parsed.text), f['slides'])
    secs = [inline(photo_slide(s, f['slides'], i + 1)) for i, s in enumerate(parsed.out)]
    if not secs: sys.exit(f"no <section class=\"s\"> slides in {f['slides']}")
    slides = []
    for s in secs:
        nm = re.search(r'<aside\b[^>]*class=(["\'])notes\1[^>]*>(.*?)</aside>', s, re.S)
        note = H.unescape(re.sub(r'<[^>]+>', '', nm[2])).strip() if nm else ''
        if nm:
            s = s[:nm.start()] + s[nm.end():]
        slides.append({'html': s, 'notes': note})
    data = {'title': f['title'], 'file': f['name'] + '.html', 'header': f.get('header', ''), 'language': cfg.get('language', ''),
            'slides': slides}
    j = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    html = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>' + H.escape(f['title']) + '</title>\n<style>' + css +
            '</style></head><body><script type="application/json" id="data">' + j + '</script><script id="appjs">' + rd(f'{assets}/app.js') + '</script></body></html>')
    p = os.path.join(out, f['name'] + '.html')
    open(p, 'w', encoding='utf-8').write(html)
    print(p, len(secs), 'slides', len(html) // 1024, 'KB')
if MAN:
    unused = [k for k in MAN if k not in USED]
    if unused: print(f'WARNING: {len(unused)} photo(s) in photos.json are not used on any slide: ' + ', '.join(unused))
    dups = [(k, e['dup_of']) for k, e in MAN.items() if 'dup_of' in e and (k in USED or e['dup_of'] in USED)]
    for a, b_ in dups: print(f'NOTE: {a} is a near-duplicate of {b_}')
