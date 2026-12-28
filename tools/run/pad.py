#!/usr/bin/env python3
"""pad.py [minutes]: the game stays on and obeys work/cmd.txt, one line "<number> <step>,<step>,...", until "<number> quit" or <minutes> (20).
Made to find a route by looking: send one line with shared/pad_send.sh, look at the picture, send the next. Any game.
Steps: up down left right cross circle square triangle start select l1 l2 r1 r2 (joined with +), each with :frames (20); wait:N; shot;
dump (the 2 MB of RAM); keep:<address>=<byte> and drop (a byte written again and again); until:<address>=<word> (at most 5 minutes);
turbo:1 and turbo:0; stats:<tag> (a line in stats.jsonl); wav:<name>. After each line: logs/pad/last.png and status.txt.
It holds the queue of the machine all the time it runs: keep it short, quit as soon as you have looked."""
import json, os, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, picture
OUT = f'{W}/logs/pad'; os.makedirs(OUT, exist_ok=True); CMD = f'{W}/work/cmd.txt'
B = dict(select=0x1, start=0x8, up=0x10, right=0x20, down=0x40, left=0x80, l2=0x100, r2=0x200, l1=0x400, r1=0x800,
         triangle=0x1000, circle=0x2000, cross=0x4000, square=0x8000)
KEEP = {}
def u32(a): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(a), len=4)['hex']), 'little')
def keep():
    for a, v in KEEP.items(): call('write_ram', addr=hex(a), val=hex(v))
def go(n):
    end = call('frame')['frame'] + n; limit = time.time() + 5 + n / 5
    while call('frame')['frame'] < end:
        keep(); time.sleep(0.04)
        if time.time() > limit: sys.exit('FAILED: the game stands still')
def stats(tag):
    p = call('pacer_stats'); p.pop('events', None)
    row = dict(tag=tag, frame=call('frame')['frame'], time=round(time.time(), 2), pacer=p, interp=call('dirty_ram_stats').get('insns_run'),
               miss=call('dispatch_stats').get('miss_total'), perf=call('perf', window_ms=5000), audio=call('audio_stats'))
    open(f'{OUT}/stats.jsonl', 'a').write(json.dumps(row) + '\n')
def status(n):
    picture(f'{OUT}/last.png'); s = f'{n} frame {call("frame")["frame"]}'
    open(f'{OUT}/status.txt', 'w').write(s + '\n'); print(s, flush=True)
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
if os.path.exists(CMD): os.remove(CMD)
LIMIT = 60 * float(sys.argv[1] if len(sys.argv) > 1 else 20); done = 0; t0 = time.time(); status(0)
while time.time() - t0 < LIMIT:
    try: line = open(CMD).read().split()
    except OSError: line = []
    if len(line) < 2 or int(line[0]) <= done: keep(); time.sleep(0.1); continue
    done = int(line[0]); k = 0
    if line[1] == 'quit': break
    for step in line[1].split(','):
        name, _, n = step.partition(':')
        if name == 'shot': picture(f'{OUT}/cmd{done}-{k}.png'); k += 1
        elif name == 'dump': open(f'{OUT}/ram-{done}.bin', 'wb').write(bytes.fromhex(call('read_ram', addr='0x80000000', len=0x200000)['hex']))
        elif name == 'keep': a, v = n.split('='); KEEP[int(a, 16)] = int(v, 16); keep()
        elif name == 'drop': KEEP.clear()
        elif name == 'until':
            a, v = n.split('='); end = time.time() + 300
            while u32(int(a, 16)) != int(v, 16) and time.time() < end: time.sleep(0.5)
        elif name == 'turbo': call('turbo', enabled=int(n))
        elif name == 'stats': stats(n)
        elif name == 'wav': print(call('audio_wav', path=f'{OUT}/{n}.wav'), flush=True)
        else:
            if name != 'wait': call('set_input', port=1, buttons=hex(0xFFFF ^ sum(B[x] for x in name.split('+'))))
            go(int(n or 20)); call('clear_input')
    status(done)
print('unknown dispatches:', call('dispatch_stats')); print('code run by the interpreter:', call('dirty_ram_stats'))
