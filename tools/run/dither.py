#!/usr/bin/env python3
"""dither.py <folder>: the console's dithering against the engine's (rule C92), on three places of the first race with the HD textures:
each place is drawn three times from one save state, with dithering 1 (the console's grid), 0 (off) and 2 (fine): <folder>/fNNNN-M.png.
Start it with GAME_HD=<pack> IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure."""
import math, os, sys, time
from steps import *
from pilot import position, steer

SCREEN = 0x801757B0
AT = 300, 900, 1450                                                 # pictures of the film: sky, road under the board, city and tunnel
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)


def screen(): return u32(SCREEN)


def step(n):
    if not call('step', frames=n, wait=True).get('ok'): fail('no step')


def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    step(2); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)


reach('main', lambda: screen() == 3, limit=240); frames(150)
for want in (43, 4, 5):
    press('CROSS'); frames(200)
    if screen() != want: fail(f'not on screen {want}: {screen()}')
press('CROSS'); frames(200); press('CROSS'); frames(100)
put(1, 'CROSS'); end = time.time() + 120
last = position(); grid = None; calm = 0
while True:
    if time.time() > end: fail('the race never started')
    frames(5); here = position(); moved = math.dist(here, last); last = here
    if moved > 3000: grid = None; calm = 0
    elif moved < 30:
        calm += 1
        if calm >= 10 and any(here): grid = here
    else:
        calm = 0
        if grid and math.dist(here, grid) > 300: break
if not call('pause').get('ok'): fail('no pause (PSX_X_DEBUG_PAUSE=1 is missing)')
step(50)
for at in range(max(AT) + 1):
    now = steer()
    if now is None: fail('the ship is gone')
    b = NONE
    for k in now[0].split('+'): b &= ~(1 << BIT[k])
    call('set_input', port=1, buttons=hex(b), connected=1); step(1)
    if at in AT:
        state('save')
        for mode in (1, 0, 2):
            state('load'); r = call('dithering', mode=mode)
            if not r.get('ok'): fail(f'dithering {mode}: {r}')
            step(4)
            if not call('screenshot_hires', path=f'{OUT}/f{at:04d}-{mode}.png').get('ok'): fail('no picture')
        say('compared at', at)
        call('dithering', mode=1); state('load')
call('continue')
