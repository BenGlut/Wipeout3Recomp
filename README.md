<p align="center"><img src="docs/logo.svg" width="480" alt="Wipeout 3 Recompiled"></p>

# Wipeout 3 Special Edition Recompiled

Wipeout 3 Special Edition for the PlayStation (Europe (PAL), disc SCES-02845), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). Built on your computer, from your own disc.

**Not released yet: there is nothing to download.** [NOTES.md](NOTES.md) says how the game works.

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no code, picture or sound from the disc.

## What works

A script played these on a Mac mini, from the macOS kit set up as a player does (unzip, **Generate & rebuild**). No person has played it yet.

| | |
|---|---|
| **Start** | The language menu, the title and the menus, with the free OpenBIOS: no BIOS file to find |
| **Race** | 13 single races on the first track, one after the other for 32 minutes, each finished (2 laps, 2nd to 8th of 12), at the speed of the European disc, with music and sounds and no gap. The script steers by reading the ship's place in the memory |
| **Memory card** | Settings changed, saved, and found again after a restart |
| **Two players on a split screen** | Not tested yet |
| **Languages** | The menu offers English, French, German, Spanish and Italian; only the menu to choose them was looked at |
| **Windows, Linux** | Not built yet |

## Your disc image

A `.cue` file with **all 14 `.bin` files** beside it: tracks 2 to 14 are the music. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

## Build from source

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer. On macOS: `xcode-select --install`, then
`brew install cmake ninja python`.

```bash
git clone --recursive <this repository>
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Wipeout_3_Special_Edition
```

## Keyboard

| Pad | Key |
|:---:|:---:|
| D-pad | Arrow keys |
| Cross, Circle, Square, Triangle | `X`, `S`, `Z`, `A` |
| L1, R1, L2, R2 | `Q`, `W`, `E`, `R` |
| Start, Select | `Enter`, right `Shift` |

The game's own **Controller setup** menu says what each button does in a race.

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.

## License and legal

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses. This is an unofficial fan
project, not affiliated with or endorsed by the owners of Wipeout. Names belong to their owners. No game data is distributed here.
