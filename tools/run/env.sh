# env.sh: read by generate.sh, build.sh and run.sh. Goes to the project folder (W) and puts a Python of 3.11 or newer first as python3 (PY):
# the framework needs it, and macOS itself has 3.9. Number of compile jobs: 4, or what the caller set (shared/remote.sh does).
W="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$W" || exit 1; mkdir -p logs work/bin
new_enough() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; }
rm -f work/bin/python3; PY=""
for p in python3 python3.14 python3.13 python3.12 python3.11; do p="$(command -v $p)" && new_enough "$p" && { PY="$("$p" -c 'import sys; print(sys.executable)')"; break; }; done
[ -n "$PY" ] || { echo "Python 3.11 or newer is missing"; exit 1; }
ln -s "$PY" work/bin/python3; export PATH="$W/work/bin:$PATH" Python3_ROOT_DIR="$("$PY" -c 'import sys; print(sys.base_prefix)')"
export CMAKE_BUILD_PARALLEL_LEVEL="${CMAKE_BUILD_PARALLEL_LEVEL:-4}"
