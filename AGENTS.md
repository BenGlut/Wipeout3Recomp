# Rules for this repository

Wipeout 3 Special Edition (Europe (PAL), SCES-02845) translated to native code with psxrecomp. [NOTES.md](NOTES.md) explains the game and holds the commands,
[CHANGELOG.md](CHANGELOG.md) what each version brought.

- **Tags, releases and the repository's visibility belong to the maintainer**, once the proof of the version is complete. No message to other people without the maintainer's yes.
- **No game data**, BIOS, disc image, `.sbi` file, memory capture or extracted texture in any commit, kit or issue. Pictures of the running game are fine.
- **Never edit generated code.** A correction goes in the configuration, then a mod, then the framework. Before a framework fix, look for an
  open pull request that already does it, and keep its author's name.
- **Say what was measured**, on which system, and what was not tested. "Played" means played; a kit that was only built and checked is "built".
- **One branch, one layout**: `main` has the kit layout (`CMakeLists.txt`, `codegen_setup.c`), and kits are made from it.
- Heavy jobs (generate, build, any run of the game) go through `tools/heavy_lock.sh`, one at a time. Debug port 4387. Runs are silent.
- Commits by BenGlut with the GitHub noreply address, no co-author line. Before a commit is shared: `python3 tools/checks.py`.
- Files whose first line says "shared from" are copies: ask for changes there. So are `tools/heavy_lock.sh` and `tools/study/`.

## The public site

`site/game.toml` holds this game's facts for the players' site. The game is not on the site before its first release. When a change alters
anything a player sees or does, update that file in the same commit, with what was measured and on which system. Never put game data, a place
to download games, a private address, or the name of a tool used to write this project in it.
