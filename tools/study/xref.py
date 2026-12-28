#!/usr/bin/env python3
"""xref.py <program> <address hex> [end hex] [--base 0x...]: who uses an address (or a range): lui pairs, jal and j, and pointers in the data.
<program> is a PS-X EXE, or an overlay with its load address in --base. gp-relative uses are not found."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxfile import Exe, take_base
base = take_base(sys.argv)
if len(sys.argv) < 3: raise SystemExit(__doc__)
e = Exe(sys.argv[1], base); lo = int(sys.argv[2], 16); hi = int(sys.argv[3], 16) if len(sys.argv) > 3 else lo + 4; up = {}
OPS = {8: 'addi', 9: 'addiu', 13: 'ori', 32: 'lb', 33: 'lh', 34: 'lwl', 35: 'lw', 36: 'lbu', 37: 'lhu', 38: 'lwr', 40: 'sb', 41: 'sh', 42: 'swl', 43: 'sw', 46: 'swr'}
for k, w in enumerate(e.words):
    pc = e.base + 4 * k; op = w >> 26; rs = w >> 21 & 31; rt = w >> 16 & 31; im = w & 0xffff
    if lo <= w < hi: print(f'{pc:08x} .word {w:08x}')
    if op in (2, 3):
        a = (pc + 4) & 0xf0000000 | (w & 0x3ffffff) << 2
        if lo <= a < hi: print(f'{pc:08x} {"j" if op == 2 else "jal":5s} {a:08x}')
    if op == 15: up[rt] = (im << 16, k); continue
    if op in OPS and rs in up and k - up[rs][1] < 40:
        a = (up[rs][0] + (im if op == 13 else im - 0x10000 if im & 0x8000 else im)) & 0xffffffff
        if lo <= a < hi: print(f'{pc:08x} {OPS[op]:5s} {a:08x}')
    if 8 <= op <= 14 or 32 <= op <= 38: up.pop(rt, None)
    elif op == 0: up.pop(w >> 11 & 31, None)
