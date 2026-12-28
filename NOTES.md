# Wipeout 3 Special Edition (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 14 tracks, 13 of them CD audio.
- Track 1: 94,660,944 bytes, MD5 b9d48f139544051893f45eed62780e42, SHA-1 a7bb5cdafdf97ba1cd99cc832439f57ce0c39a8a, CRC-32 a0e9e5c2.
- Serial SCES-02845, volume WIPEOUT3. Program SCES_028.45: load 0x80010000, entry 0x80162474, size 0x16C000.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x8017C000, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4387. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh wipeout3-gen tools/run/generate.sh
tools/heavy_lock.sh wipeout3-build tools/run/build.sh
tools/heavy_lock.sh wipeout3-first tools/run/run.sh build-release tools/run/first_run.py
```
