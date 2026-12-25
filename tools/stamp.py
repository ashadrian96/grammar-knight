"""Run this after every change to a file in real/, shapes/ or lib/, or to music.js, voice1.js or voice.js:  python3 tools/stamp.py
It gives each big file a mark in index.html. A new mark tells every device to fetch the new file. (build.ps1 does the same on Windows.)"""
import glob, hashlib, re
# which set brings which new body and painted face
import os
SETOF = lambda c: c if c == 'princess' else 'c_' + c
also = {}
for f in sorted(glob.glob('real/*_body.js')):
    c = os.path.basename(f)[:-8]
    if c != 'leo': also[SETOF(c)] = [q for q in (f'real/{c}.js', f'real/{c}_body.js') if os.path.exists(q)]
L = open('load.js', encoding='utf8', newline='').read(); L, k = re.subn(r'/\*ALSO\*/.*?/\*END\*/', lambda m: '/*ALSO*/{' + ', '.join(f"{a}: [{', '.join(repr(q) for q in b)}]" for a, b in also.items()) + '}/*END*/', L, flags=re.S); assert k == 1; open('load.js', 'w', encoding='utf8', newline='').write(L)
files = sorted(glob.glob('lib/*.js') + glob.glob('real/*.js') + glob.glob('shapes/*.js') + ['music.js', 'voice1.js', 'voice.js']); files = [f.replace('\\', '/') for f in files]
ver = {f: hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8] for f in files}; h = open('index.html', encoding='utf8', newline='').read()
h, n = re.subn(r'/\*VER\*/.*?/\*END\*/', lambda m: '/*VER*/{' + ','.join(f"'{f}':'{v}'" for f, v in ver.items()) + '}/*END*/', h, flags=re.S); assert n == 1
h = re.sub(r'<script src="([\w/.-]+?)(?:\?v=\w+)?"', lambda m: f'<script src="{m[1]}' + (f'?v={ver[m[1]]}' if m[1] in ver else '') + '"', h)
open('index.html', 'w', encoding='utf8', newline='').write(h); print(len(ver), 'files marked')
