#!/bin/bash
# ensure.sh: a build-release/ that matches the sources, on whatever machine the job landed: generate and build only when one of them is newer than
# the program. Heavy when it builds: queue the job as a build.
set -eo pipefail
W="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$W"; X=build-release/Wipeout_3_Special_Edition; mkdir -p logs
if [ -x $X ] && [ -z "$(find game.toml seeds aot mods framework_pins.txt CMakeLists.txt codegen_setup.c -newer $X -type f 2>/dev/null | head -1)" ]; then echo "build-release is current"; exit 0; fi
tools/run/generate.sh > logs/gen.out 2>&1 || { tail -20 logs/gen.out; exit 1; }
tools/run/build.sh > logs/build.out 2>&1 || { tail -20 logs/build.out; exit 1; }
tail -1 logs/build.out
