#!/bin/bash
# shared from the notes folder (shared/heavy_lock.sh), v7: a queue inside the same queue does not block, a priority is a head start, three hours for 1, every job is logged, a stuck job is stopped, a job that ends leaves no program open
# Every build AND every run of a game goes through it: one at a time for all projects.
# HEAVY_PRIO: 1 = a release the owner asked for (head start of three hours: it passes everything that is not one), 5 = the rest (default).
#   2 to 4: ten minutes a level. Nobody waits for ever.
#   Typed by hand for one command, never written in a script.
# HEAVY_MAX_S: the job and all it started are stopped after that many seconds (default 2700). Aim at 15 minutes; cut long work into parts.
# One line per job goes to ~/.cache/psx-heavy.log: end time, tag, priority, seconds waited, seconds run, largest memory in MB, exit code.
# heavy_lock.sh <tag> <cmd...>: one heavy job at a time on the shared Mac. Works with macOS /bin/bash 3.2.
# The lock is a symbolic link whose text is "pid|start time|tag": creating it is atomic and fails if it
# exists, and the owner is known from the first instant. The lock of a dead owner is removed by one
# waiter at a time (the .steal link). Exit codes: the job's own, 9 = still busy, 2 = usage, 124 = stopped at the time limit.
# the whole file is read before it starts: a change made during a job cannot break that job (2026-12-27)
{
LOCK="${HEAVY_LOCK:-$HOME/.cache/psx-heavy.lock}"; STEAL="$LOCK.steal"
WAIT_S="${HEAVY_WAIT_S:-28800}"; POLL_S="${HEAVY_POLL_S:-4}"; MAXP="${HEAVY_MAX_PRESSURE:-1}"
LOG="${HEAVY_LOG:-${LOCK%.lock}.log}"; NOTE="$LOCK.note"; MAX_S="${HEAVY_MAX_S:-2700}"; PRIO="${HEAVY_PRIO:-5}"; T0=$(date +%s)
case "$PRIO" in [1-9]) ;; *) PRIO=5 ;; esac
[ $# -ge 2 ] || { echo "usage: heavy_lock.sh <tag> <cmd...>" >&2; exit 2; }
TAG="$(printf %s "$1" | tr -c 'A-Za-z0-9._-' '_')"; shift
command -v -- "$1" >/dev/null 2>&1 || { echo "heavy_lock: '$1' cannot be started (missing, or no chmod +x): not queued" >&2; exit 2; }   # said now, not after the wait
QUEUE="$LOCK.queue"; mkdir -p "$QUEUE"
started() { LC_ALL=C /bin/ps -o lstart= -p "$1" 2>/dev/null | tr -s ' ' '_' | sed 's/_$//'; }
alive() {                              # $1 = text of a lock: true while that process still runs
  local pid="${1%%|*}" rest="${1#*|}"; [ -n "$pid" ] || return 1
  kill -0 "$pid" 2>/dev/null && [ "$(started "$pid")" = "${rest%%|*}" ]
}
# A job that asks again for the queue it already holds would wait for itself until its time limit (45 minutes lost, 2026-12-27): it runs at once instead.
up=$PPID; own="$(readlink "$LOCK" 2>/dev/null)"
while [ -n "$own" ] && [ "${up:-0}" -gt 1 ]; do
  if [ "$up" = "${own%%|*}" ] && alive "$own"; then echo "heavy_lock: $TAG runs inside ${own##*|}, which holds this queue: no second wait" >&2; exec "$@"; fi
  up="$(/bin/ps -o ppid= -p "$up" 2>/dev/null | tr -d ' ')"
done
ME="$$|$(started $$)|$TAG"
TICKET="$QUEUE/$(printf '5-%010d-%06d' $((T0 - $([ "$PRIO" = 1 ] && echo 10800 || echo $(((5 - PRIO) * 600))))) $$)"   # 5- keeps the order right beside jobs that still wait with v3
my_turn() {                            # true when no living job waits before this one
  local t text
  for t in "$QUEUE"/*; do              # the names sort by arrival, less the head start
    [ "$t" = "$TICKET" ] && return 0
    text="$(cat "$t" 2>/dev/null)"; [ -n "$text" ] || continue
    if alive "$text"; then why="behind $text"; return 1; fi
    rm -f "$t"
  done
  printf '%s\n' "$ME" > "$TICKET"; return 1          # our ticket was lost: take it again
}
deadline=$(( $(date +%s) + WAIT_S ))
pressure_ok() { [ "$(${HEAVY_PRESSURE_CMD:-sysctl -n kern.memorystatus_vm_pressure_level} 2>/dev/null || echo 1)" -le "$MAXP" ]; }
release() { rm -f "$TICKET"; unlock; }
unlock() { [ "$(readlink "$LOCK" 2>/dev/null)" = "$ME" ] && rm -f "$LOCK"; }
trap release EXIT; trap 'exit 130' INT; trap 'exit 143' TERM
why="waiting"; printf '%s\n' "$ME" > "$TICKET.new" && mv "$TICKET.new" "$TICKET"
while :; do
  # Memory first, without the lock: a Mac short of memory (1 normal, 2 warning, 4 critical) must not
  # keep the other projects out. Checked again once the lock is ours; if it rose, give the lock back.
  if ! pressure_ok; then why="memory pressure did not fall"
  elif ! my_turn; then :
  elif ln -s "$ME" "$LOCK" 2>/dev/null; then
    pressure_ok && { rm -f "$TICKET"; break; }
    unlock; why="memory pressure did not fall"
  else
    owner="$(readlink "$LOCK" 2>/dev/null)"; why="still busy ($owner)"
    if [ -n "$owner" ] && ! alive "$owner"; then
      if ln -s "$ME" "$STEAL" 2>/dev/null; then                     # only one waiter may remove
        [ "$(readlink "$LOCK" 2>/dev/null)" = "$owner" ] && { echo "heavy_lock: removing the lock of a dead job ($owner)" >&2; rm -f "$LOCK"; }
        rm -f "$STEAL"; continue
      else
        s="$(readlink "$STEAL" 2>/dev/null)"; [ -n "$s" ] && ! alive "$s" && rm -f "$STEAL"   # that waiter died
      fi
    fi
  fi
  [ "$(date +%s)" -ge "$deadline" ] && { echo "heavy_lock: $why after ${WAIT_S}s" >&2; exit 9; }
  sleep "$POLL_S"
done
T1=$(date +%s); echo 0 > "$NOTE"                                     # one job at a time: one note, written again by each
note() {                               # $1 = exit code: write the line of the log
  local m c="$1"; m="$(cat "$NOTE" 2>/dev/null)"
  if [ "${m#late }" != "$m" ]; then c=124; m="${m#late }"; echo "heavy_lock: $TAG stopped after ${MAX_S}s (HEAVY_MAX_S)" >&2; fi
  printf '%s %s prio=%s wait=%s run=%s mem=%sMB exit=%s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$TAG" "$PRIO" $((T1 - T0)) $(($(date +%s) - T1)) "$m" "$c" >> "$LOG"
  return "$c"
}
set -m; "$@" </dev/null & CHILD=$!; set +m                           # a process group of its own: the limit stops all of it
( top=0
  while kill -0 "$CHILD" 2>/dev/null; do                             # the watcher: memory and time
    now=$(/bin/ps -axo pgid=,rss= | awk -v g="$CHILD" '$1==g{s+=$2} END{print int(s/1024)}')
    [ "$now" -gt "$top" ] && { top=$now; echo "$top" > "$NOTE"; }
    if [ $(($(date +%s) - T1)) -ge "$MAX_S" ]; then
      echo "late $top" > "$NOTE"; kill -TERM -"$CHILD"; sleep "${HEAVY_GRACE_S:-10}"; kill -KILL -"$CHILD"; exit
    fi
    sleep "${HEAVY_WATCH_S:-5}"
  done ) >/dev/null 2>&1 & WATCH=$!
leftovers() {                          # a job that ended leaves nothing open: a game whose script stopped too early held its port for the next job
  local n=0; kill -0 -"$CHILD" 2>/dev/null || return 0
  echo "heavy_lock: $TAG left programs open, closed: $(/bin/ps -axo pgid=,pid=,comm= | awk -v g="$CHILD" '$1==g{$1="";printf "%s;",$0}')" >&2
  kill -TERM -"$CHILD" 2>/dev/null
  while kill -0 -"$CHILD" 2>/dev/null; do n=$((n + 1)); [ $n -gt "${HEAVY_GRACE_S:-10}" ] && { kill -KILL -"$CHILD" 2>/dev/null; break; }; sleep 1; done
}
stop() { kill -"$1" -"$CHILD" 2>/dev/null; wait "$CHILD" 2>/dev/null; kill "$WATCH" 2>/dev/null; leftovers; note "$2"; exit "$2"; }
trap 'stop TERM 143' TERM; trap 'stop INT 130' INT
wait "$CHILD"; RC=$?
case "$(cat "$NOTE" 2>/dev/null)" in late*) wait "$WATCH" 2>/dev/null ;; *) kill "$WATCH" 2>/dev/null ;; esac   # late: let it finish off what is left
leftovers; note "$RC"; exit $?
exit
}
