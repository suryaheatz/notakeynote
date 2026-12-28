#!/usr/bin/env python3
"""Build a self-contained offline HTML presentation directly from a Markdown file (no AI required).
usage: python3 -I md2deck.py <slides.md> <out dir> [--style clean|dot-matrix|year-in-review|survey] [--dark]"""
import argparse, html as H, json, os, pathlib, re, shutil, subprocess, sys, tempfile

K = pathlib.Path(__file__).resolve().parents[1]


def inline_md(text):
    text = H.escape(text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', text)
    return text


def md_to_section(block, dark=False):
    lines = block.strip('\n').splitlines()
    notes_lines, body_lines = [], []
    in_notes = False
    for ln in lines:
        if re.match(r'^Note:\s*', ln, re.I):
            in_notes = True
            rest = re.sub(r'^Note:\s*', '', ln, flags=re.I)
            if rest:
                notes_lines.append(rest)
        elif in_notes:
            notes_lines.append(ln)
        else:
            body_lines.append(ln)

    out, bullets, code = [], [], None
    def flush_bullets():
        if bullets:
            out.append('<ul>' + ''.join(f'<li>{inline_md(b)}</li>' for b in bullets) + '</ul>')
            bullets.clear()

    for ln in body_lines:
        if code is not None:
            if ln.strip().startswith('```'):
                out.append('<pre><code>' + H.escape('\n'.join(code)) + '</code></pre>')
                code = None
            else:
                code.append(ln)
            continue
        if ln.strip().startswith('```'):
            flush_bullets()
            code = []
            continue
        if not ln.strip():
            flush_bullets()
            continue
        m = re.match(r'^(#{1,3})\s+(.*)$', ln)
        if m:
            flush_bullets()
            lvl = len(m[1])
            tag = 'h1' if lvl == 1 else 'h2'
            out.append(f'<{tag}>{inline_md(m[2])}</{tag}>')
        elif re.match(r'^[-*]\s+', ln):
            bullets.append(re.sub(r'^[-*]\s+', '', ln))
        else:
            flush_bullets()
            out.append(f'<p>{inline_md(ln)}</p>')
    flush_bullets()
    if code is not None:
        out.append('<pre><code>' + H.escape('\n'.join(code)) + '</code></pre>')
    if notes_lines:
        out.append('<aside class="notes">' + H.escape('\n'.join(notes_lines).strip()) + '</aside>')
    cls = 's dark' if dark else 's'
    return f'<section class="{cls}">' + ''.join(out) + '</section>'


def main():
    ap = argparse.ArgumentParser(description='Convert a Markdown file to an offline notakeynote HTML deck.')
    ap.add_argument('markdown', help='Input .md file (slides separated by ---)')
    ap.add_argument('out_dir', help='Output directory for the built .html')
    ap.add_argument('--style', default='clean', choices=sorted(p.name for p in (K / 'styles').iterdir() if p.is_dir()))
    ap.add_argument('--dark', action='store_true', help='Use dark slide class')
    args = ap.parse_args()

    src = pathlib.Path(args.markdown)
    text = src.read_text(encoding='utf-8')
    chunks = [c for c in re.split(r'(?m)^---\s*$', text) if c.strip()]
    if not chunks:
        sys.exit('no slides found in ' + str(src))

    title = src.stem.replace('-', ' ').replace('_', ' ').title()
    first_h = re.search(r'(?m)^#\s+(.+)$', chunks[0])
    if first_h:
        title = first_h[1].strip()

    with tempfile.TemporaryDirectory(prefix='md2deck-') as tmp:
        proj = pathlib.Path(tmp)
        for f in (K / 'styles' / args.style).iterdir():
            if f.suffix in ('.css', '.woff2'):
                shutil.copy(f, proj / f.name)
        html_slides = '\n'.join(md_to_section(c, dark=args.dark) for c in chunks)
        (proj / 'slides.html').write_text(html_slides, encoding='utf-8')
        (proj / 'deck.json').write_text(json.dumps({
            'files': [{'name': src.stem, 'title': title, 'slides': 'slides.html'}]
        }), encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(K / 'scripts' / 'build.py'), str(proj), args.out_dir], check=False)
        sys.exit(r.returncode)


if __name__ == '__main__':
    main()
