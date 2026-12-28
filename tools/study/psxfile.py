"""psxfile.py: reading a raw PlayStation data track and a PS-X EXE. Used by the other scripts of this folder; reads only."""
import os, struct
SS = 2352
class Disc:
    """files(): (path, first sector, size, kind), kind = form1 (data), form2 (movies, XA sound) or audio (listed, but past this track)."""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            import re
            path = os.path.join(os.path.dirname(path), re.search(r'FILE\s+"([^"]+)"', open(path, encoding='utf-8', errors='replace').read())[1])
        self.f = open(path, 'rb'); self.n = os.path.getsize(path) // SS
        if self.sector(16)[1:6] != b'CD001': raise SystemExit(f'{path}: not a raw 2352-byte data track')
    def raw(self, lba): self.f.seek(lba * SS); return self.f.read(SS)
    def sector(self, lba): s = self.raw(lba); return s[16:2064] if s[15] == 1 else s[24:2072]
    def read(self, lba, size): return b''.join(self.sector(lba + i) for i in range((size + 2047) // 2048))[:size]
    def _walk(self, lba, size, path):
        buf = self.read(lba, (size + 2047) // 2048 * 2048); p = 0
        while p < len(buf):
            n = buf[p]
            if n == 0: p = (p // 2048 + 1) * 2048; continue
            r = buf[p:p + n]; p += n; lb, sz = struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0]; name = r[33:33 + r[32]]
            if name in (b'\0', b'\1'): continue
            name = name.decode('latin1').split(';')[0]
            if r[25] & 2: yield from self._walk(lb, sz, path + name + '/')
            else: yield path + name, lb, sz
    def files(self):
        r = self.sector(16)[156:190]
        for path, lb, sz in sorted(self._walk(struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0], ''), key=lambda x: x[1]):
            ns = (sz + 2047) // 2048
            if lb + ns > self.n: kind = 'audio'
            else:
                kind = 'form1'
                for i in range(min(ns, 64)):               # XA sound and movies show their first Form 2 sector early
                    s = self.raw(lb + i)
                    if s[15] == 2 and s[18] & 0x20: kind = 'form2'; break
            yield path, lb, sz, kind
class Exe:
    """A PS-X EXE: base = RAM address of data[0]. Any other file (an overlay) needs its load address."""
    def __init__(self, path, base=None):
        b = open(path, 'rb').read()
        if b[:8] == b'PS-X EXE': self.base, size = struct.unpack_from('<II', b, 0x18); self.data = b[2048:2048 + size]
        elif base is None: raise SystemExit(f'{path}: not a PS-X EXE, give its load address with --base 0x...')
        else: self.base, self.data = base, b
        self.data = self.data[:len(self.data) // 4 * 4]; self.words = struct.unpack('<%dI' % (len(self.data) // 4), self.data)
def take_base(argv):
    """Removes '--base 0x...' from the arguments and returns the address, or None."""
    if '--base' not in argv: return None
    i = argv.index('--base'); v = int(argv[i + 1], 16); del argv[i:i + 2]; return v
