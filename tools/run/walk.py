#!/usr/bin/env python3
"""walk.py "<steps>": press what the steps say and take a picture after each; for finding the way through a menu whose memory is not known.
Steps: a number = wait that many frames; START, CROSS, DOWN, UP, LEFT, RIGHT, TRIANGLE, SQUARE, CIRCLE = press on pad 1 (START@2: on pad 2);
ram:<name> = keep the 2 MB of memory in logs/ram/<name>.bin (stays on this computer, never in a commit). Pictures in logs/walk."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BIT = dict(START=3, UP=4, RIGHT=5, DOWN=6, LEFT=7, TRIANGLE=12, CIRCLE=13, CROSS=14, SQUARE=15)
for d in ('walk', 'ram'): os.makedirs(f'{W}/logs/{d}', exist_ok=True)
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
def put(port, b): call('set_input', port=port, buttons=hex(b), connected=1)
for p in range(1, 5): put(p, 0xFFFF)
for i, s in enumerate(sys.argv[1].split()):
    if s.isdigit(): frames(int(s))
    elif s.startswith('ram:'):
        with open(f'{W}/logs/ram/{s[4:]}.bin', 'wb') as f:
            for a in range(0, 0x200000, 0x1000): f.write(bytes.fromhex(call('read_ram', addr=hex(0x80000000 + a), len=0x1000)['hex']))
    else:
        b, _, p = s.partition('@'); put(int(p or 1), 0xFFFF & ~(1 << BIT[b])); frames(6); put(int(p or 1), 0xFFFF); frames(20)
    if not s.startswith('ram:'): picture(f'{W}/logs/walk/{i:02d}-{s.replace("@", "-")}.png')
    print(i, s, 'frame', call('frame')['frame'], flush=True)
print('unknown dispatches:', call('dispatch_stats'))
d = call('dirty_ram_stats'); print('interpreter:', d.get('insns_run'), 'instructions,', d.get('text_exact_mismatches'), 'blocked text calls')
