# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.3.0

- HD textures: the big lettering of the menus and of the race display (time, position, laps, results) is now in HD, with the ship pictures of
  the menus and more of the small race art. They lie compressed inside the game's program, which the pack now reads. The launcher makes the pack
  again at the first Play after the update.
- The small lettering (the help line of the menus, the ship's data sheet) stays as on the disc: HD made it harder to read.
- Video: a finer dithering by default. No grid of dots over the HD textures, no steps of colour in the sky and on the road. The choice stays in
  Settings, Display, Dithering.
- HD textures stay on after a restart and a loaded save state (newer version of the engine).

## 0.2.0

- HD textures: the shadows that the ships throw on the track are in HD, both passes, with smooth outlines. The launcher makes the pack again at
  the first Play after the update.
- Setup: a new version unzipped over an older folder asks for **Generate & rebuild**.
- More of the game was played by the script, with the same program code: every track open from the start, a time trial, the first race
  challenge, a tournament of four rounds, one race in French, German, Spanish and Italian, and a two-player race on a split screen.
- Still as on the disc: the lettering of the menus and of the race display, which the game builds itself while it starts.

## 0.1.0

First version.

- The game starts, shows its menus and runs races to the finish on macOS, with the music of the disc and the free OpenBIOS: no BIOS file to find.
- The menus of the game, which are unpacked from the disc while it runs, are translated ahead of time.
- HD textures (off by default): the launcher makes them from your disc, 4 times larger, with two passes (outlines, then Real-ESRGAN).
  About 9 draws in 10 of a race are in HD. The fonts and small labels of the menus stay as on the disc.
- A kit for macOS, Windows and Linux: the game is built on your computer from your own disc.
