#!/usr/bin/env python3
"""wo3_archive.py <disc.cue or track01.bin>: read the .PB and .PBP files of Wipeout 3 Special Edition and count the pictures in them.

Three layers, all read on the disc:
  1. an archive: 0x50 bytes of zeros, u32 count, u32 0, then count x (offset, unpacked size, packed size); packed == unpacked means stored.
  2. LZSS, bits most significant first: flag 1 = a literal byte, flag 0 = 13 bits of window position (0 = end) and 4 bits of length (+3).
     Window of 8192 bytes, writing starts at position 1.
  3. some entries are a list of their own: u32 count, count x u32 size, then one LZSS stream holding the items one after the other.
Pictures are PlayStation TIM files inside those entries and items.
The program file holds lists of the third kind too (lists()): the fonts of the menus and of the race, and much of the small race art.
Writes nothing: what it reads is game data and stays in memory."""
import collections
import hashlib
import os
import struct
import sys

TABLE = 0x50


def unlzss(data, size):
    """(bytes, how much of data was read). Stops at `size` bytes or at the end mark."""
    window = bytearray(8192)
    pos, out, acc, have, i = 1, bytearray(), 0, 0, 0

    def bits(n):
        nonlocal acc, have, i
        while have < n:
            acc = (acc << 8) | data[i]
            i += 1
            have += 8
        have -= n
        value = acc >> have
        acc &= (1 << have) - 1
        return value

    try:
        while len(out) < size:
            if bits(1):
                c = bits(8)
                out.append(c)
                window[pos] = c
                pos = (pos + 1) & 8191
            else:
                at = bits(13)
                if not at:
                    break
                for k in range(bits(4) + 3):
                    c = window[(at + k) & 8191]
                    out.append(c)
                    window[pos] = c
                    pos = (pos + 1) & 8191
    except IndexError:
        pass
    return bytes(out), i


def entries(blob):
    """The unpacked entries of one archive. Raises ValueError when blob is not one."""
    if len(blob) < TABLE + 8 or any(blob[:TABLE]):
        raise ValueError('not an archive')
    count = struct.unpack_from('<I', blob, TABLE)[0]
    if not 0 < count <= 4000 or TABLE + 8 + 12 * count > len(blob):
        raise ValueError('not an archive')
    result = []
    for k in range(count):
        offset, size, packed = struct.unpack_from('<III', blob, TABLE + 8 + 12 * k)
        if offset + packed > len(blob):
            raise ValueError(f'entry {k} leaves the file')
        data = blob[offset:offset + packed]
        if packed != size:
            data = unlzss(data, size)[0]
            if len(data) != size:
                raise ValueError(f'entry {k}: {len(data)} bytes unpacked, {size} announced')
        result.append(data)
    return result


def items(entry):
    """The items of an entry that is a packed list, else None."""
    if len(entry) < 8:
        return None
    count = struct.unpack_from('<I', entry, 0)[0]
    head = 4 + 4 * count
    if not 0 < count <= 2000 or head >= len(entry):
        return None
    sizes = struct.unpack_from(f'<{count}I', entry, 4)
    total = sum(sizes)
    if not all(0 < s <= 1 << 20 for s in sizes) or not len(entry) - head <= total <= 8 << 20:
        return None
    out, used = unlzss(entry[head:], total)
    if len(out) != total or len(entry) - head - used > 4:
        return None
    result, at = [], 0
    for size in sizes:
        result.append(out[at:at + size])
        at += size
    return result


def lists(program):
    """The pictures of the packed lists that lie inside the program file, one by one. A list is layer 3 above; its place is not written
    anywhere the reader could look, so it is found by its shape: sizes that add up to what the stream unpacks to, a TIM first."""
    for at in range(0x800, len(program) - 16, 4):
        count = struct.unpack_from('<I', program, at)[0]
        head = at + 4 + 4 * count
        if not 0 < count <= 2000 or head >= len(program) or program[head] != 0x88:     # 0x88: a literal 0x10, the mark of a TIM
            continue
        sizes = struct.unpack_from(f'<{count}I', program, at + 4)
        if not all(32 <= s <= 1 << 19 for s in sizes) or sum(sizes) > 4 << 20:
            continue
        out = unlzss(program[head:], sum(sizes))[0]
        if len(out) != sum(sizes):
            continue
        pos = 0
        for size in sizes:
            yield out[pos:pos + size]
            pos += size


def tim(blob, at):
    """(length, flags, clut rectangle or None, image rectangle) of the TIM at blob[at:], else None. Widths are in 16-bit words."""
    if at + 20 > len(blob) or blob[at:at + 4] != b'\x10\0\0\0':
        return None
    flags = struct.unpack_from('<I', blob, at + 4)[0]
    if flags & 0x7FFFFFFF not in (0, 1, 2, 8, 9):                # one billboard of the disc has bit 31 set
        return None
    k, rects = at + 8, []
    for _ in range(2 if flags & 8 else 1):
        if k + 12 > len(blob):
            return None
        length, x, y, w, h = struct.unpack_from('<IHHHH', blob, k)
        if length != 12 + w * h * 2 or not w or not h or x + w > 1024 or y + h > 512 or k + length > len(blob):
            return None
        rects.append((x, y, w, h))
        k += length
    return k - at, flags, rects[0] if flags & 8 else None, rects[-1]


def tims(blob):
    """Every TIM in a blob as (offset, length, flags, clut, image)."""
    at = blob.find(b'\x10\0\0\0')
    while at >= 0:
        found = tim(blob, at)
        if found:
            yield (at,) + found
        at = blob.find(b'\x10\0\0\0', at + (found[0] if found else 1))


def main():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'study'))
    from psxfile import Disc
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    disc = Disc(sys.argv[1])
    archives = blocks = 0
    pictures, seen = {}, set()
    for path, lba, size, kind in disc.files():
        if not path.endswith(('.PB', '.PBP')):
            continue
        archives += 1
        for entry in entries(disc.read(lba, size)):
            key = hashlib.sha1(entry).digest()
            if key in seen:
                continue
            seen.add(key)
            blocks += 1
            for blob in items(entry) or [entry]:
                for at, length, flags, _, image in tims(blob):
                    pictures[hashlib.sha1(blob[at:at + length]).digest()] = (flags & 7, image)
    depth = collections.Counter({0: 4, 1: 8, 2: 16}[mode] for mode, _ in pictures.values())
    print(f'{archives} archives, {blocks} different entries, {len(pictures)} different pictures '
          f'({", ".join(f"{n} of {d} bits" for d, n in sorted(depth.items()))})')
    if not pictures:
        raise SystemExit('FAILED: no picture found')


if __name__ == '__main__':
    main()
