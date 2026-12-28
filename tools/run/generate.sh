#!/bin/bash
# generate.sh: the game's C from the owner's disc (ISO/). Heavy: start it with tools/heavy_lock.sh wipeout3-gen tools/run/generate.sh
set -eo pipefail
source "$(dirname "$0")/env.sh"
CUE="$(ls ISO/*.cue | head -1)"
"$PY" psxrecomp/psxrecomp_cli.py verify-disc --config game.toml --project-root . --disc "$CUE" 2>&1 | tee logs/verify.log
"$PY" psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "$CUE" --no-toolchain-download 2>&1 | tee logs/generate.log
ls generated | head; echo "GENERATE done"
