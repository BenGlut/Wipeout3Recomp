#!/usr/bin/env python3
"""wo3_hdpack.py - make an HD texture pack for Wipeout 3 Special Edition (PS1, Europe) from your own disc. Python 3, standard library only.

  wo3_hdpack.py <disc.cue | track 01.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

Keep the pack on your machine: it is made from the game's artwork. This tool contains no game data. The two passes are explained in dualpass.py;
pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + wo3-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the texture that the game uploads.
  T-index.png     red = palette index: one picture follows every palette. Pass 1 only.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette). It wins over T-index.

What it reads: every TIM picture inside every .PB and .PBP archive of the disc and inside the game's program, loose or in the compressed lists
it holds (wo3_archive.py): the lettering of the menus and of the race is there. Pictures TINY dots high or less, and the SMALL lettering sheets, stay as on the disc.

The shadows the ships throw on the track (SHIPS) lie in the program without a picture header: one sheet of 128 x 224 dots, two pictures one above the
other, and four of each in the four bits of a dot; the palette of a team shows one bit. Both passes are made bit by bit, and the sheet's index picture
puts the four bits together again: it follows every palette."""
import hashlib, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d
import wo3_archive as wo3
from psxfile import Disc
TINY = 11        # pictures this low stay as on the disc
SMALL = {0x07eec3a1, 0xd20dee94, 0xe94bc61f, 0x6b411011, 0x9a1a04af, 0xafe440df, 0x861ad9f1}   # sheets of letters about 7 dots high: both passes give them a halo
VERSION = 4      # raise it when the pictures change: the launcher then makes the pack again
SHIPS = dict(at=0x2504c, w=32, h=224, crc=0x0690f0a8)        # in the program file: offset, 16 bit words a line, lines, CRC-32 of what the game uploads
SHOWN = 0, 0x7FFF                                             # the palette of one bit on its own: empty, drawn
MIXED = (0,) + tuple(i * 2 | (31 - i * 2) << 5 | (i * 7 % 32) << 10 for i in range(1, 16))      # sixteen colours that are easy to tell apart


def ships(program, arts, sheets):
    """the shadows of the ships: one art for each of the four bits, and one for all of them together, which ships_blend() fills"""
    block = program[SHIPS['at']:SHIPS['at'] + SHIPS['w'] * 2 * SHIPS['h']]
    if zlib.crc32(block) != SHIPS['crc']:
        raise ValueError('the program of this disc does not hold the ship shadows where expected')
    w, h = SHIPS['w'] * 4, SHIPS['h']
    px = tuple((byte >> shift) & 15 for byte in block for shift in (0, 4))
    for bit in range(4):
        arts.append(d.Art(w, h, tuple(v >> bit & 1 for v in px), SHOWN, follow=1, more=('ship bit', bit)))
    arts.append(d.Art(w, h, px, MIXED, follow=1, more=('ships',)))
    sheets[SHIPS['crc']] = dict(w=SHIPS['w'], h=h, data=block, put={}, index=(0, {(0, 0, w, h): len(arts) - 1}))


def ships_blend(arts, hd, say, pool, p0, p1):
    """put the four bits of the second pass together; if one of them came back damaged, the sheet keeps its first pass"""
    kind = lambda k, name: isinstance(arts[k].more, tuple) and arts[k].more[0] == name
    bits = {arts[k].more[1]: hd[k] for k in hd if kind(k, 'ship bit')}
    whole = next((k for k in hd if kind(k, 'ships')), None)
    if whole is None:
        return
    if len(bits) != 4 or not all(bits.values()):
        hd[whole] = None
        return
    planes = [bits[b].rows() for b in range(4)]
    hd[whole] = d.Kept(arts[whole], [bytes(a | b << 1 | c << 2 | e << 3 for a, b, c, e in zip(*lines)) for lines in zip(*planes)])


def track1(source):
    """The data track of the disc, from the .cue or the .bin itself."""
    if not source.lower().endswith('.cue'):
        return source
    for line in open(source, encoding='utf-8', errors='replace'):
        if line.strip().upper().startswith('FILE'):
            return os.path.join(os.path.dirname(os.path.abspath(source)), line.split('"')[1])
    raise ValueError(f'{source}: no track in this .cue')


def read(source, only, say):
    disc = Disc(track1(source))
    files = [f for f in disc.files() if f[0].endswith(('.PB', '.PBP', 'SCES_028.45')) and (not only or any(f[0].endswith(o) for o in only.split(',')))]
    if not files:
        raise ValueError('this disc has no Wipeout 3 archive')
    arts, known, sheets, seen, program = [], {}, {}, set(), None
    for path, lba, size, _ in files:
        data = disc.read(lba, size)                  # the program holds a few pictures of its own, the rest are archives
        if path.endswith('SCES_028.45'):
            program = data
        for entry in [data, *wo3.lists(data)] if path.endswith('SCES_028.45') else wo3.entries(data):
            key = hashlib.sha1(entry).digest()
            if key in seen:
                continue
            seen.add(key)
            for blob in wo3.items(entry) or [entry]:
                for at, length, flags, clut, image in wo3.tims(blob):
                    if flags & 7 or not clut:        # all pictures of this disc are 16 colours with their palette
                        continue
                    words, h = image[2], image[3]
                    w = words * 4
                    data = blob[at + length - words * h * 2:at + length]
                    palette = struct.unpack_from('<16H', blob, at + 20) if clut[2] >= 16 else None
                    if palette is None:
                        continue
                    px = tuple((byte >> shift) & 15 for byte in data for shift in (0, 4))
                    if not any(palette[v] for v in px):
                        continue
                    if h <= TINY or zlib.crc32(data) in SMALL:    # labels and small lettering: both passes break them (seen in the game)
                        continue
                    k = w, h, px, palette
                    if k not in known:
                        known[k] = len(arts)
                        arts.append(d.Art(*k))
                    sheet = sheets.setdefault(zlib.crc32(data), dict(w=words, h=h, data=data, put={}))
                    sheet['put'].setdefault((0, palette), {})[0, 0, w, h] = known[k]
    for sheet in sheets.values():
        (mode, _), put = next(iter(sheet['put'].items()))
        sheet['index'] = (mode, put)
    if program is not None:
        ships(program, arts, sheets)
    return arts, sheets


TOOL = d.Tool('Wipeout 3 Special Edition', 'wo3_hdpack.py', VERSION, 'wo3-texture-replacements', read, __doc__, blend=ships_blend,
              only=('--parts', 'only these archives, for a test: TRACKS01.PBP,NFE.PB'))
if __name__ == '__main__':
    d.run(TOOL)
