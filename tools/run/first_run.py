#!/usr/bin/env python3
"""first_run.py [seconds] [seconds before the first press]: the first look at the running game (port 4387), any game.
Waits, then presses START and CROSS in turn; a picture every five seconds in logs/shots. To be replaced by a route that waits on the memory.
Fails when the game stands still, when the pictures do not change, or when code was called that nobody translated."""
import glob, hashlib, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LIMIT, QUIET = (float(x) for x in (sys.argv[1:] + ['180', '60'][len(sys.argv) - 1:])[:2])
for old in glob.glob(f'{W}/logs/shots/first-*.png'): os.remove(old)
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
print('video:', call('vblank_rate')); t0 = time.time(); f0 = call('frame')['frame']; n = 0
while time.time() - t0 < LIMIT:
    before = call('frame')['frame']
    if time.time() - t0 > QUIET:
        call('set_input', port=1, buttons=hex([0xFFF7, 0xBFFF][n % 2])); frames(6); call('clear_input')       # active low
    frames(100); time.sleep(3); n += 1; now = call('frame')['frame']; picture(f'{W}/logs/shots/first-{n:03d}.png')
    print(f'{time.time() - t0:6.1f}s frame {now}', flush=True)
    if now == before: sys.exit(f'FAILED: the game stands still at frame {now}')
time.sleep(1); d = time.time() - t0; pictures = {hashlib.md5(open(p, 'rb').read()).hexdigest() for p in glob.glob(f'{W}/logs/shots/first-*.png')}
stats = call('dispatch_stats')
print(f'{(call("frame")["frame"] - f0) / d:.1f} VBlanks a second, {n} pictures, {len(pictures)} different')
print('unknown dispatches:', stats); print('code run by the interpreter:', call('dirty_ram_stats'))
if len(pictures) < 3: sys.exit('FAILED: the pictures do not change')
if stats.get('miss_total') != 0: sys.exit('FAILED: code was called that nobody translated')
print('FIRST RUN OK: now look at logs/shots')
