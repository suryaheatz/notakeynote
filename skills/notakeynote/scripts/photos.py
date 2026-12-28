#!/usr/bin/env python3
"""Prepare a folder of photos for a deck.

usage: python3 -I photos.py prepare <raw photo folder> <project folder>

Writes into the project:
  img/<name>.jpg|png     compressed copies (long edge <= 2400 px, JPEG quality 82)
  img/photos.json        per photo: size, orientation, kind (photo or graphic), brightness,
                         focus point (x%, y%), alt text slot, duplicate marker
  _sheets/photos-N.png   numbered contact sheets: look at these to write alt text and
                         to decide which photo belongs on which slide

Edit photos.json by hand to fix a focus point, kind or alt text. Add "manual": true to an
entry so a later re-run keeps your focus and kind."""
import json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

MAXSIDE, QUALITY = 2400, 82
EXTS = {'.jpg', '.jpeg', '.png', '.webp'}


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-') or 'photo'


def lin(a):
    a = a / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def lum95(im):
    """95th percentile of relative luminance (0 black, 1 white): how bright the bright parts are."""
    t = im.convert('RGB'); t.thumbnail((200, 200))
    a = np.asarray(t, dtype=np.float32)
    l = 0.2126 * lin(a[..., 0]) + 0.7152 * lin(a[..., 1]) + 0.0722 * lin(a[..., 2])
    return float(np.percentile(l, 95))


def dhash(im):
    a = np.asarray(im.convert('L').resize((9, 8), Image.LANCZOS), dtype=np.int16)
    return ''.join('1' if x else '0' for x in (a[:, 1:] > a[:, :-1]).flatten())


FACE_STATE = {'ok': None}


def _cascade():
    try:
        import cv2
    except Exception:
        return None, 'OpenCV is not installed'
    path = os.environ.get('FACE_CASCADE') or os.path.join(getattr(getattr(cv2, 'data', None), 'haarcascades', ''), 'haarcascade_frontalface_default.xml')
    if not os.path.isfile(path): return None, 'this OpenCV has no face model file (set FACE_CASCADE to a haarcascade_frontalface_default.xml path)'
    c = cv2.CascadeClassifier(path)
    return (c, '') if not c.empty() else (None, 'the face model file could not be loaded')


def face(im):
    """Centre of the largest frontal face as [x%, y%], or None."""
    if FACE_STATE['ok'] is None:
        FACE_STATE['c'], FACE_STATE['why'] = _cascade(); FACE_STATE['ok'] = FACE_STATE['c'] is not None
    if not FACE_STATE['ok']: return None
    import cv2
    g = np.asarray(im.convert('L')); h, w = g.shape
    if max(w, h) > 800:
        s = 800 / max(w, h); g = cv2.resize(g, (int(w * s), int(h * s)))
    f = FACE_STATE['c'].detectMultiScale(g, 1.2, 5, minSize=(40, 40))
    if len(f) == 0: return None
    x, y, fw, fh = max(f, key=lambda r: r[2] * r[3]); H, W = g.shape
    return [round((x + fw / 2) / W * 100), round((y + fh / 2) / H * 100)]


def kind_guess(im, is_png):
    """Screenshots, charts and logos have few distinct colours; photographs have thousands."""
    if not is_png: return 'photo'
    t = im.convert('RGB'); t.thumbnail((160, 160))
    return 'graphic' if len(set(map(tuple, np.asarray(t).reshape(-1, 3).tolist()))) < 1500 else 'photo'


def sheets(data, proj):
    d = os.path.join(proj, '_sheets'); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if re.fullmatch(r'photos-\d+\.png', f): os.remove(os.path.join(d, f))
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    except Exception: font = ImageFont.load_default()
    keys = list(data); per, cols, tw, th = 24, 6, 330, 230; out = []
    for s in range(0, len(keys), per):
        chunk = keys[s:s + per]; rows = math.ceil(len(chunk) / cols)
        sh = Image.new('RGB', (cols * (tw + 12) + 12, rows * (th + 40) + 12), '#ffffff'); dr = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 40)
            dr.rectangle([x, y, x + tw, y + th], fill='#e9e9ec')
            im = Image.open(os.path.join(proj, k)).convert('RGB'); im.thumbnail((tw, th))
            sh.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
            dr.text((x, y + th + 6), f'{s + i + 1}  {os.path.basename(k)}'[:40], fill='#111', font=font)
        p = os.path.join(d, f'photos-{s // per + 1}.png'); sh.save(p); out.append(p)
    return out


def prepare(raw, proj):
    names = sorted(os.listdir(raw))
    files = [f for f in names if os.path.splitext(f)[1].lower() in EXTS and os.path.isfile(os.path.join(raw, f))]
    skipped = [f for f in names if f not in files and os.path.isfile(os.path.join(raw, f))]
    if not files: sys.exit(f'no .jpg, .png or .webp photos in {raw}')
    out = os.path.join(proj, 'img'); os.makedirs(out, exist_ok=True)
    mp = os.path.join(out, 'photos.json')
    old = json.load(open(mp, encoding='utf-8')) if os.path.isfile(mp) else {}
    data, used = {}, set()
    for f in files:
        im = ImageOps.exif_transpose(Image.open(os.path.join(raw, f))); im.load()
        ow, oh = im.size
        alpha = im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info
        kind = kind_guess(im, f.lower().endswith('.png'))
        png = alpha or kind == 'graphic'
        if max(im.size) > MAXSIDE: im.thumbnail((MAXSIDE, MAXSIDE), Image.LANCZOS)
        base, n = slug(os.path.splitext(f)[0]), 1
        while (base, png) in used: n += 1; base = f'{slug(os.path.splitext(f)[0])}-{n}'
        used.add((base, png))
        dst = os.path.join(out, base + ('.png' if png else '.jpg'))
        if png: im.save(dst, 'PNG')
        else: im.convert('RGB').save(dst, 'JPEG', quality=QUALITY, optimize=True, progressive=True)
        w, h = im.size
        e = {'w': w, 'h': h, 'orig': [ow, oh], 'bytes': os.path.getsize(dst),
             'orient': 'landscape' if w / h >= 1.15 else 'portrait' if w / h <= 0.87 else 'square',
             'kind': kind, 'lum95': round(lum95(im), 3), 'focus': [50, 50], 'focus_source': 'default',
             'alt': '', 'hash': dhash(im), 'source': f}
        fc = None if kind == 'graphic' else face(im)
        if fc: e['focus'], e['focus_source'] = fc, 'face'
        key = 'img/' + os.path.basename(dst)
        o = old.get(key)
        if o:
            e['alt'] = o.get('alt', '')
            if o.get('manual'):
                for k in ('kind', 'focus', 'focus_source'): e[k] = o[k]
                e['manual'] = True
        data[key] = e
    keys = list(data)
    for i, a in enumerate(keys):
        for b in keys[:i]:
            if sum(x != y for x, y in zip(data[a]['hash'], data[b]['hash'])) <= 5:
                data[a]['dup_of'] = b; break
    json.dump(data, open(mp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    sh = sheets(data, proj)
    tot = sum(e['bytes'] for e in data.values())
    print(f'{len(data)} photos, {tot // 1024} KB after compression -> {mp}')
    for k, e in data.items():
        flags = [x for x in (e['kind'] == 'graphic' and 'graphic (will not be cropped)', e['w'] < 1400 and 'low resolution', 'dup_of' in e and 'near-duplicate of ' + e['dup_of'],
                             e['focus_source'] == 'face' and 'face found') if x]
        print(f"  {k}  {e['w']}x{e['h']}  {e['bytes'] // 1024} KB  {', '.join(flags)}")
    if skipped: print('SKIPPED (unsupported type):', ', '.join(skipped))
    print('Face-aware cropping:', 'on' if FACE_STATE['ok'] else 'off (' + FACE_STATE.get('why', 'no photos checked') + '). Subjects default to the centre; set "focus" by hand where needed.')
    print('Contact sheets to look at:', *sh)
    print('Next: view the sheets, fill in "alt" (and "focus" where the subject is off-centre) in photos.json, then place <figure data-photo="img/NAME.jpg"></figure> on slides.')


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] != 'prepare': sys.exit(__doc__)
    prepare(sys.argv[2], sys.argv[3])
