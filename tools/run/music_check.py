#!/usr/bin/env python3
"""music_check.py <folder of route.py music>: is the race's music as on the disc? The music is CD audio (tracks 2 to 14): what the game
received from the drive (tap1.wav) is looked for in the tracks by its shape, then sample by sample, and the levels are compared."""
import array, glob, math, os, sys, wave
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
def read(path): w = wave.open(path); return w.readframes(w.getnframes())
def level(b):
    a = array.array('h', b); return 10 * math.log10(max(sum(v * v for v in a) / len(a), 1e-9)) - 20 * math.log10(32768), max(map(abs, a))
cd = read(f'{sys.argv[1]}/tap1.wav')
print('received from the drive: %.2f dBFS, peak %d' % level(cd))
# Where about: the shape of the loudness, one value for a tenth of a second, then sample by sample around the best places.
mono = lambda b: [(l + r) / 2 for l, r in zip(*(lambda a: (a[0::2], a[1::2]))(array.array('h', b)))]
STEP = 4410
def shape(b):
    a = array.array('h', b); n = STEP * 2
    return [math.sqrt(sum(v * v for v in a[i:i + n:8]) / (n // 8)) for i in range(0, len(a) - n + 1, n)]
def like(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b); a = [v - ma for v in a]; b = [v - mb for v in b]
    return sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a) * sum(y * y for y in b)) or 1)
want = shape(cd); tracks = sorted(glob.glob(f'{W}/ISO/*.bin'))[1:]; places = []
for path in tracks:
    have = shape(open(path, 'rb').read())
    places += [(like(want, have[i:i + len(want)]), path, i) for i in range(len(have) - len(want) + 1)]
places.sort(reverse=True)
x = mono(cd); SIZE = 8192; mid = len(x) // 2; piece = x[mid:mid + SIZE]; norm = math.sqrt(sum(v * v for v in piece))
best = (0, None, 0)
for _, path, i in places[:4]:
    data = open(path, 'rb').read(); y = mono(data[max(0, i * STEP * 4 - STEP * 4):(i * STEP + len(x) + STEP) * 4])
    lead = min(i, 1) * STEP
    for lag in range(max(0, lead + mid - STEP), min(len(y) - SIZE, lead + mid + STEP)):
        d = sum(map(float.__mul__, piece[::8], y[lag:lag + SIZE:8]))
        if d > best[0] * norm:
            e = math.sqrt(sum(v * v for v in y[lag:lag + SIZE:8])) * math.sqrt(sum(v * v for v in piece[::8]))
            if e and d / e * norm > best[0] * norm: best = (d / e, path, i * STEP - lead + lag - mid + (lead - lead), lag - mid, y)
r, path, start, off, y = best
disc = y[off:off + len(x)]; n = min(len(disc), len(x))
gain = sum(a * b for a, b in zip(disc[:n], x[:n])) / sum(a * a for a in disc[:n])
corr = sum(a * b for a, b in zip(disc[:n], x[:n])) / math.sqrt(sum(a * a for a in disc[:n]) * sum(b * b for b in x[:n]))
db = lambda v: 10 * math.log10(max(sum(s * s for s in v) / len(v), 1e-9)) - 20 * math.log10(32768)
print('found in %s; likeness over %.1f s: %.4f' % (os.path.basename(path)[:-4].rsplit('(', 1)[-1].rstrip(')'), n / 44100, corr))
print('on the disc there: %.2f dBFS; received / disc: %.4f (%+.2f dB)' % (db(disc[:n]), gain, 20 * math.log10(max(gain, 1e-9))))
print('at the output (music and effects): %.2f dBFS, peak %d' % level(read(f'{sys.argv[1]}/tap0.wav')))
