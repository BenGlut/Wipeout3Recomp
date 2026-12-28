# Wipeout 3 Special Edition (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## HD textures

- Kit built from `acf800b`, set up from its zip on a Mac mini M6 (2026-12-28): 98 s to the game's window; a race through PLAY,
  2nd in 1:48.80, 49.7 VBlanks a second, 0 sound gaps, 0 unknown code; then HD on: 6879 pictures, 225 MB, race 69 to 92 % of the
  draws in HD. Not exercised: the launcher's own download of Real-ESRGAN (the program was copied into `mods/cache` first).

- `mods/plugins/wo3_hd_textures.cpp` runs `tools/assets/wo3_hdpack.py` from the launcher; the pack goes to
  `mods/texture-packs/SCES-02845-dualpass`. Counts: `docs/hd-coverage.json` (route.py `hd` and `lang-xx`).
- Pictures 11 dots high or less stay as on the disc: both passes break the menu labels (`docs/hd/passes.jpg`).
- The menu fonts are not on the disc as pictures; the game builds them while it starts, and no load to video memory was seen.
- A pack without the index pictures gives the same counts in a race: the pictures with the AI's pass are the ones drawn.
- route.py `soak` (a gold medal makes the game offer the next race, not [restart race]): a new grid is seen by the ship standing
  still, and a race without progress for 30 s ends. Do not make the script start late to lose: the checkpoint clock runs out
  ("game over"), and the screen then stays for the whole test.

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
- The track files exist in two sets with the same names. The code at 0x80111CC0 picks the folder (`c:\wipeoutc` or `c:\wipeout3`) and the prefix:
  `trackm` when the word at 0x8018AE94 is not zero, else `tracks`. The folder is `c:\wipeoutc` when the byte at 0x8018AE42 is not zero (read in
  the code; 0 in a first-league single race). Guess, not checked: `WIPEOUTC/` is a second set of leagues or tracks, `TRACKM` the split screen.
- In a race the track is a looped list of 64-byte sections (289 on the first track, from 0x800713DC): previous at 8, next at 12, centre x, y, z
  at 16. The player's ship (default team) keeps a pointer to its section at 0x801F5ED0; before it, its position (-0xC4), forward axis (-0xB4)
  and right axis (-0xA4). Ship records are 0x16C bytes apart. `tools/run/pilot.py` steers with this.

- The overlay loads inside the program, so `[runtime] overlay_region_floor` in `game.toml` is 0xBF800.

## Data

- Every `.PB` and `.PBP` file is an archive of LZSS entries; some entries are a second list of items behind one LZSS stream. Read by
  `tools/assets/wo3_archive.py <track 01>`: 89 archives, 678 different entries, 4,313 different TIM pictures, all of 4 bits (most are
  32x32 or 64x64). It reads files: what the game uploads and draws is not compared yet, so this is not the count of an HD pack.

## Routes

- `tools/run/route.py <save|load|race>` waits on the menu screen number at 0x801757B0: main 3, race class 4, track 5, options 11, video setup 17,
  league 43. Also options 11, game setup 12, audio setup 16, load/save 20, memory card select 22. `tools/run/ensure.sh` builds on the machine the job landed on only when the sources are newer.

## Memory card

- One save, `BESCES-02845Game`, two blocks: the options, the names and the records. At start the game loads it by itself ("auto load"); with a
  save on the card it no longer asks for the language.
- In a setup screen, keep a change by choosing `[EXIT]` with Cross: Triangle (RETURN) puts the old values back.
- Seen on a Mac mini (2026-12-28): opponents, music volume, sound mode and widescreen correction changed, saved, and all four found again
  after a restart.

## The macOS kit, as a player (BB8, 2026-12-28, kit of 6b484aff, framework 042dc5e4)

- Set up from the zip (SHA-256 575eb08d…) in 133 s. HD on: PLAY made the pack; 6,895 files under `mods/`.
- 32 minutes with HD at 4x, 13 races of 2 laps: 49.75 VBlanks a second, 0 sound gaps on the computer's own sound device
  (CoreAudio, volume 0; it took all the sound, 1.000 of the time), 0 unknown code, 86 to 87 % of the draws in HD, 713 MB at most.
  The 13th race was won: the game offered Mega Mall, which loaded (not raced).
- The sky's fine grid of dots is the console's dithering; the launcher's Dithering setting turns it off.

## The macOS kit, first version (SKYNET, 2026-12-28, kit of d2f1516e)

- Unzip, Check tools, Generate & rebuild: 98 s, then the game's window opens by itself (`tools/run/player.sh`). The setup asks for CMake, Ninja
  and Python on the PATH of the session that opens it. The buttons' places depend on the window's size, 1100x880 or 1016x812 on the minis.
- Settings saved and found after a restart. 32.4 minutes, 13 races: 49.75 VBlanks a second (the engine's PAL pace), 0 sound gaps, 0 unknown code,
  357,381 instructions in the interpreter.
- Music (CD audio): 6 s of a race, received from the drive, are track 12 of the disc (likeness 1.0000) at 0.578 = 74/128, the drive volume the
  game sets: -14.2 dBFS on the disc, -18.9 received, -24.4 at the output with the effects (`route.py music` in `build-measure/`, then
  `music_check.py`).
- The film (`tools/run/film.py`): 30 s of a race at 4x, 2032x1024, its sound taken while the pictures are made (BB8, 2026-12-28: 49.75
  VBlanks/s at normal speed, 0 sound gaps, 0 unknown, 738 MB). The same buttons played again from the same save state do NOT end on the
  same picture in this game, so a second play cannot give the sound. Not looked into yet.
- The kit of 1e6a2ab (first-version texts), SKYNET, 2026-12-28: from the zip to the game's window in 118 s; one race with that build: 2nd of
  12 in 1:47.36, 49.7 VBlanks/s over the whole race, 0 sound gaps, 0 unknown, 898,568 interpreted instructions.
- After a race: results, then on a new record the name, one letter of the default name a press of Cross, then [restart race] / exit game / view replay.

## HD textures (plan, rule C73)

- `tools/assets/wo3_hdpack.py <disc.cue> --out <pack> [--ai]`, on the shared `dualpass.py`: 3,565 drawings in 2,957 upload blocks, all of 16
  colours (2026-12-28, count only; no pack made or seen yet).
- Next: dump what a running race and the menus upload, compare the CRC-32 with these blocks; then the sheet (original, pass 1, both), the pack,
  `applied_draws` in the game, `docs/hd-coverage.json`. Not read yet: the videos and any picture that is not a TIM (the sky may be one).

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4387. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh wipeout3-gen tools/run/generate.sh
tools/heavy_lock.sh wipeout3-build tools/run/build.sh
tools/heavy_lock.sh wipeout3-first tools/run/run.sh build-release tools/run/first_run.py
```
