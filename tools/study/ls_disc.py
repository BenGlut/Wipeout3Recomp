#!/usr/bin/env python3
"""ls_disc.py <disc.cue or track01.bin> [outdir]: list the files (sector, size, kind, path); with outdir, extract the Form 1 ones.
"audio" = listed in the file system but lying past the data track. Extracted files are game data: only in an ignored folder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxfile import Disc
if len(sys.argv) < 2: raise SystemExit(__doc__)
d = Disc(sys.argv[1]); out = os.path.realpath(sys.argv[2]) if len(sys.argv) > 2 else None
for path, lba, size, kind in d.files():
    print(f'{lba:7d} {size:10d} {kind:6s} {path}')
    if out and kind == 'form1':
        p = os.path.realpath(os.path.join(out, path))
        if not p.startswith(out + os.sep): raise SystemExit(f'refused: {path} leaves {out}')
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(d.read(lba, size))
