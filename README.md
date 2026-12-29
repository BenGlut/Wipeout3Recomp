<p align="center"><img src="docs/logo.svg" width="480" alt="Wipeout 3 Recompiled"></p>

<h1 align="center">Wipeout 3 Special Edition Recompiled</h1>

<p align="center">
  <b>The anti-gravity racing game of the PlayStation, running as a native program on your computer.</b><br>
  HD textures made from <i>your own</i> disc, full speed, the music of the disc, no BIOS to find.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/wipeout-3-special-edition/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/wipeout-3-special-edition/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/wipeout-3-special-edition/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/wipeout-3-special-edition/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/Wipeout3Recomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/Wipeout3Recomp?label=version&color=a874f0" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/Wipeout3Recomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/Wipeout3Recomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="A race on the first track, seen from behind the ship: the textures of the disc, then in DualPass HD" width="760">
</p>

<p align="center"><sub>Recorded from this port at four times the console's resolution: the textures of the disc on the left, DualPass HD on the right. A script held the controller.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/disc.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **Music from your disc** | **5 languages** |

</div>

**Languages in the game:** 🇬🇧 English · 🇫🇷 French · 🇩🇪 German · 🇪🇸 Spanish · 🇮🇹 Italian

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/wipeout-3-special-edition/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/wipeout-3-special-edition/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/wipeout-3-special-edition/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/wipeout-3-special-edition/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/wipeout-3-special-edition/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/wipeout-3-special-edition/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/wipeout-3-special-edition/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/wipeout-3-special-edition/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/wipeout-3-special-edition/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/wipeout-3-special-edition/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [HD textures](#hd-textures)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/menu.jpg" alt="The main menu: single race, time trial, challenge, tournament"> | <img src="docs/screenshots/team.jpg" alt="The choice of the team, with the ship of Feisar"> | <img src="docs/screenshots/race1.jpg" alt="A race: a freight train and a banner over the track"> |
| <img src="docs/screenshots/race2.jpg" alt="A race: palm trees at dusk"> | <img src="docs/screenshots/race3.jpg" alt="A race: past a lighthouse"> | <img src="docs/screenshots/race4.jpg" alt="A race: cranes and a billboard beside the track"> |

<p align="center"><sub>Pictures from this port, drawn at four times the console's resolution, with the HD textures on.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Races** | Single races on the four tracks open from the start (vector class), a time trial, the first race challenge and a tournament of four rounds, each run to its result; 13 single races in a row on the first track for 32 minutes. Venom, rapier and the locked tracks are not tested yet |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | The original speed of the European disc, measured during these 32 minutes |
| <img src="docs/readme/start.svg" width="24" height="24" alt=""> | **Sound** | Music from the disc's own tracks, and the sounds of the race; no gap in the 32 minutes |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **HD textures** | Made from your disc and turned on in the launcher; 94 % of the textured draws of a race on the first track are in HD, the lettering of the race included ([more](#hd-textures)) |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | Settings changed, saved, and found again after a restart |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | A race was finished in each of the five: English, French, German, Spanish and Italian |
| <img src="docs/readme/i-systems.svg" width="24" height="24" alt=""> | **Two players** | A split screen race was finished, the script holding both controllers; the game offers *two player game* once a second controller is plugged in. Not tried with two real controllers, nor the link cable for four |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

On Linux: installed from the kit on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed, sound and a graphics card were not
tested there. On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the 0.1.0 kit and drove the start of a race on Porto Kora; speed and sound were not measured there.

This is an **early version**. A script played it on macOS (Apple Silicon), steering by reading the ship's place in the memory; no
person has played it yet, and a real controller is not tested. Tell us how far you get: [open an issue](https://github.com/BenGlut/Wipeout3Recomp/issues) with your
system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | First minutes played by a script | Starts on Ubuntu 24.04, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/Wipeout3Recomp/releases/latest)**. Unzip yours into a folder of its own, for example
`Documents/Wipeout3`.

### 2. Have your disc image ready

You need the **European (PAL) disc of the Special Edition, SCES-02845**, as a `.cue` file with **all 14 `.bin` files** beside
it. Tracks 2 to 14 are the music: if one is missing, the disc is refused. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer, and the development files of zlib, OpenGL, X11, Wayland and the sound system. On Ubuntu 24.04: `sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev` |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Wipeout_3_Special_Edition`** (`Wipeout_3_Special_Edition.exe` on Windows).
2. If the window asks for the build tools first, click **Check tools**.
3. Click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
4. Click **Generate & rebuild…** and wait: under **2 minutes** on a Mac mini M6, longer on an older computer. The folder grows to
   about 1.2 GB.
5. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

The game starts with its language menu: **arrows**, then **Cross** (`X` on the keyboard).

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/Wipeout3
> ```

## Controls

The buttons of the original pad, on the keyboard, with the game's own setting:

| Pad | Key | In a race | In the menus |
|:---:|:---:|---|---|
| D-pad | Arrow keys | Steer | Move |
| Cross | `X` | Accelerate | Choose |
| Circle | `S` | Fire weapon | |
| Square | `Z` | Drop weapon | |
| Triangle | `A` | Change view | Return |
| L2, R2 | `E`, `R` | Left and right airbrake | |
| R1 | `W` | Hyperthrust | |
| L1 | `Q` | Rear view | |
| Start | `Enter` | | |

The game's own **Options → Controller setup** changes what a button does. Every key can be changed in the launcher's
**Controller** page.

## HD textures

The game can draw the pictures of its tracks, ships and menus 4 times larger. They are made on your computer, from your own disc:
none is in the kit.

1. In the launcher, open **MODS** and turn on **HD Textures (from your disc)**. It is off by default.
2. Click **▶ PLAY**. The first time, wait for the progress bar: about two minutes on a Mac mini M4 that already has the AI
   program, longer the first time on your computer. The pictures take about 230 MB of disk.

Two passes make them, our **DualPass HD** method. The first rounds the outlines. The second is an AI, [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN):
the launcher downloads it once from its own page (about 50 MB) and runs it on your computer. It needs a graphics card with
Vulkan or Metal; without one, the first pass is used alone. The AI program stays in the folder `mods/cache` of the game.

Good to know:

- In a race on the first track, 94 % of the textured draws are in HD.
- The shadows that the ships throw on the track are in HD too, with smooth outlines.
- With HD on, 13 races in a row, 32 minutes, kept the original speed with no sound gap (measured with version 0.1.0, on a Mac
  mini M4, at four times the console's resolution).
- The big lettering of the menus and of the race (time, position, laps, results) and the ship pictures of the menus are in HD.
- The small lettering (the help line of the menus, the ship's data sheet) and the small labels stay as on the disc: both passes made them
  harder to read. So do a few small gauges and marks of the race display, and the films.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European Special Edition, SCES-02845, is supported. Choose the `.cue` file, not a `.bin`, and keep all 14 `.bin` files in
the same folder, with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>"Native build tools are missing" although they are installed</b></summary>

The game does not see them from where it was opened. Open a Terminal window, drag **`Wipeout_3_Special_Edition`** into it and
press Enter.
</details>

<details>
<summary><b>A fine grain, or steps of colour in the sky</b></summary>

The console hides the steps between two shades with a grid of dots. By default this port uses a finer one that does not cover the HD
textures. In the launcher, open **Settings**, then **Display**: **Dithering** can be set to the console's own grid, or off (no grain,
but the steps of colour show).
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/Wipeout3Recomp/issues) with your system, the step where it stops and the last lines shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/Wipeout3Recomp
```

```bash
cd Wipeout3Recomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Wipeout_3_Special_Edition
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the game works and what was tested.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/`, `aot/` | Configuration of the game, its functions, and the parts it unpacks while it runs |
| `tools/` | Checks, the scripts that play the game, measures, the film; `tools/assets/` makes the HD pictures |
| `mods/` | The HD switch of the launcher |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md) | How the game works |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)** by Xintao Wang and others (BSD 3-Clause): the second pass of the HD textures.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by the owners of Wipeout. Names and pictures belong to their
owners. No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
