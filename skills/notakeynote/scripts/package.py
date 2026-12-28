#!/usr/bin/env python3
"""Check a handoff folder for email problems, then zip it and write a cover note.
usage: python3 -I package.py <out dir> <zip name, no extension>
Refuses to zip if the folder holds a file type that mail systems block. Prints the size and the safest way to send."""
import os, pathlib, sys, zipfile
BLOCKED = {'.bat','.cmd','.exe','.msi','.com','.scr','.pif','.js','.jse','.vbs','.vbe','.wsf','.wsh','.ps1','.psm1','.hta','.jar','.lnk','.reg','.dll','.cpl','.app','.dmg','.command','.sh','.iso','.img','.docm','.xlsm','.pptm','.7z','.rar','.zip'}
LIMITS = [('Gmail', 25), ('Outlook / Microsoft 365', 20), ('a strict company filter', 10)]
out = pathlib.Path(sys.argv[1]); name = sys.argv[2]
files = [p for p in sorted(out.rglob('*')) if p.is_file() and p.suffix.lower() != '.zip']
bad = [p for p in files if p.suffix.lower() in BLOCKED]
if bad:
    print('BLOCKED: mail systems reject these. Remove them, or rename to .txt and explain the rename:')
    for p in bad: print('  ', p.relative_to(out))
    sys.exit(1)
note = out / 'Message to client.txt'
html = [p.name for p in files if p.suffix.lower() == '.html']
note.write_text(f'''Hello,

Your presentation is attached as "{name}.zip".

1. Save the zip, right-click it and choose Extract All.
2. Open the folder and double-click "{html[0] if html else 'the .html file'}". It opens in your browser. No internet and no install needed.
3. To present, click "From beginning" or press F5. For a projector, see "How to present.pdf".

If the .html file will not open or your mail blocks it, open the PDF in the "PDF backup" folder. It has the same slides without the interactive parts.
''', encoding='utf-8')
zp = out.parent / f'{name}.zip'
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(out.rglob('*')):
        if p.is_file(): z.write(p, f'{name}/{p.relative_to(out)}')
mb = zp.stat().st_size / 1048576
print(f'Zip: {zp}  ({mb:.1f} MB)  files: {len(files)+1}, no blocked types')
for who, lim in LIMITS:
    print(f'  {"fits" if mb <= lim * 0.7 else "TOO BIG"} for {who} ({lim} MB limit, mail adds about 35% to attachments)')
print('Safest route: send a share link (WeTransfer, Drive or OneDrive) and put the .html and PDF in the same folder.')
