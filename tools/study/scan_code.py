#!/usr/bin/env python3
"""scan_code.py <disc.cue, track01.bin or folder>: which files hold MIPS code, so which overlays exist.
Counts 'jr ra', 'addiu sp,sp,-n' and 'sw ra,n(sp)' at the best of the four alignments, and where the first and last 'jr ra' are.
CODE = 5 or more of each. LEAF? = 5 or more 'jr ra', 9 of 10 at one alignment, few stack frames: probably small functions inside data (the levels
of Crash 3); look at them with mipsdis.py. chance? = the rest. Compressed code is NOT seen: no CODE in a big archive proves nothing."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxfile import Disc
RA, SP, SW = re.compile(rb'\x08\x00\xe0\x03'), re.compile(rb'(?=[\x00-\xff][\x80-\xff]\xbd\x27)'), re.compile(rb'(?=[\x00-\xff][\x00-\x7f]\xbf\xaf)')
def at(rx, b):
    r = [[], [], [], []]
    for m in rx.finditer(b): r[m.start() & 3].append(m.start())
    return r
def files(src):
    if os.path.isdir(src):
        for d, _, fs in sorted(os.walk(src)):
            for n in sorted(fs): p = os.path.join(d, n); yield os.path.relpath(p, src), open(p, 'rb').read()
    else:
        d = Disc(src)
        for path, lba, size, kind in d.files():
            if kind == 'form1': yield path, d.read(lba, size)
if len(sys.argv) < 2: raise SystemExit(__doc__)
n = code = leaf = 0
for path, b in files(sys.argv[1]):
    n += 1; exe = b[:8] == b'PS-X EXE'; ra = at(RA, b)
    if not any(ra) and not exe: continue
    k = max(range(4), key=lambda i: len(ra[i])); sp, sw = len(at(SP, b)[k]), len(at(SW, b)[k]); r = ra[k]
    is_code = min(len(r), sp, sw) >= 5; is_leaf = not is_code and len(r) >= 5 and len(r) >= 0.9 * sum(map(len, ra)); code += is_code; leaf += is_leaf
    print(f'{"CODE   " if is_code else "LEAF?  " if is_leaf else "chance?"} {len(r):5d} jr ra {sp:5d} sp- {sw:5d} sw ra  align {k}  {r[0] if r else 0:#9x}..{r[-1] if r else 0:#9x} of {len(b):#9x}  {path}{"  PS-X EXE" if exe else ""}')
print(f'{n} data files read, {code} with code, {leaf} to look at (LEAF?)')
