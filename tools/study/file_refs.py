#!/usr/bin/env python3
"""file_refs.py <disc.cue or track01.bin> <program> [--base 0x...] [--words N]: names of disc files inside the program, with the pointers to them and
the N words around each pointer (default 8). Rows at a regular distance = the game's file table: its words often are the load address, position, size.
Nothing found = the game reads by sector number or from an archive."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxfile import Disc, Exe, take_base
base = take_base(sys.argv); nw = 8
if '--words' in sys.argv: i = sys.argv.index('--words'); nw = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
if len(sys.argv) < 3: raise SystemExit(__doc__)
e = Exe(sys.argv[2], base); up = e.data.upper(); at = collections.defaultdict(list); names = {}
for k, w in enumerate(e.words): at[w].append(k)
for path, *_ in Disc(sys.argv[1]).files():
    n = path.split('/')[-1].upper().encode('latin1'); p = up.find(n)
    while p >= 0:
        s = p                                         # back to the start of the string: folders, "cdrom:"
        while s and 0x20 < e.data[s - 1] < 0x7f: s -= 1
        names[s] = e.data[s:s + 80].split(b'\0')[0].decode('latin1'); p = up.find(n, p + 1)
rows = sorted((k, s) for s in names for k in at.get(e.base + s, ()))
for k, s in rows: print(f'{e.base + 4 * k:08x} {names[s]:32s} ' + ' '.join(f'{w:08x}' for w in e.words[k + 1:k + 1 + nw]))
gaps = collections.Counter(4 * (b[0] - a[0]) for a, b in zip(rows, rows[1:])).most_common(3)
print(f'{len(names)} names, {len(rows)} pointers to them; commonest distances in bytes: {gaps}')
