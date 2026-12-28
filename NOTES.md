# Wipeout 3 Special Edition (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 14 tracks, 13 of them CD audio.
- Track 1: 94,660,944 bytes, MD5 b9d48f139544051893f45eed62780e42, SHA-1 a7bb5cdafdf97ba1cd99cc832439f57ce0c39a8a, CRC-32 a0e9e5c2.
- Serial SCES-02845, volume WIPEOUT3. Program SCES_028.45: load 0x80010000, entry 0x80162474, size 0x16C000.

## Code

- The program `SCES_028.45` and one overlay: the front end (menus), member 5 of `WIPEOUT3/NFE.PB`, LZSS packed, 136,228 bytes, unpacked at
  0x800BF800 (read in the running game: byte for byte). `aot/overlays.json` has it translated ahead of time. The first study missed it because
  it is packed. With it translated ahead, a walk through the menus on a Mac mini (M4) ran 14 instructions in the interpreter, 0 unknown code
  (2026-12-28); before, 43 million in three minutes.
- Pads: only controller ports 1 and 2 are asked for (7 calls of 0x801203F0, with 0 or 4). Two players on a split screen; 2 to 4 with the
  link cable between consoles.
- Copy protection: no sign of LibCrypt. The program never moves anything to or from COP0 r3, where the first release (SCES-01909) builds
  its value and uses it on the track data.
- The track files exist in two sets, `WIPEOUT3/` and `WIPEOUTC/`, with the same names; what chooses between them is not known yet.

- The overlay loads inside the program, so `[runtime] overlay_region_floor` in `game.toml` is 0xBF800.

## Data

- Every `.PB` and `.PBP` file is an archive of LZSS entries; some entries are a second list of items behind one LZSS stream. Read by
  `tools/assets/wo3_archive.py <track 01>`: 89 archives, 678 different entries, 4,313 different TIM pictures, all of 4 bits (most are
  32x32 or 64x64). It reads files: what the game uploads and draws is not compared yet, so this is not the count of an HD pack.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4387. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh wipeout3-gen tools/run/generate.sh
tools/heavy_lock.sh wipeout3-build tools/run/build.sh
tools/heavy_lock.sh wipeout3-first tools/run/run.sh build-release tools/run/first_run.py
```
