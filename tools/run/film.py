#!/usr/bin/env python3
"""film.py <folder>: 30 seconds of the first race from the start, among the other ships, twice from the same save state with the same buttons:
with the HD textures and no dithering (hd/f0000.png and up, sound.wav), and as on the console, without the textures and with its
dithering (original/f0000.png and up); four of the pictures again in stills/ and take.txt. The pilot steers the first play picture by
picture; the second repeats its buttons and must put the ship at the same place at every picture. Start it with
GAME_HD=<pack> IR=4x PSX_X_DEBUG_PAUSE=1 PSX_DITHERING=0 tools/run/run.sh build-measure (the step commands and the sound capture)."""
import math, os, shutil, struct, sys, time, wave
from steps import *
from pilot import position, steer

SCREEN = 0x801757B0
NEED = 30 * 50
STILLS = 100, 450, 900, 1300
OUT = os.path.abspath(sys.argv[1]); os.makedirs(f'{OUT}/hd', exist_ok=True); os.makedirs(f'{OUT}/original', exist_ok=True); os.makedirs(f'{OUT}/stills', exist_ok=True)
IR = os.environ.get('IR', ''); SHOT = 'screenshot_hires' if IR else 'screenshot_file'


def screen(): return u32(SCREEN)


reach('main', lambda: screen() == 3, limit=240); frames(150)
for name, want in (('league', 43), ('class', 4), ('track', 5)):
    press('CROSS'); frames(200)
    if screen() != want: fail(f'not on the {name} screen: {screen()}')
press('CROSS'); frames(200); press('CROSS'); frames(100)
put(1, 'CROSS'); end = time.time() + 120                           # the thrust from the loading on: the start beside the other ships
last = position(); grid = None; calm = 0
while True:                                                        # the ship stands still on the grid, then leaves it for good
    if time.time() > end: fail('the race never started')
    frames(5); here = position(); moved = math.dist(here, last); last = here
    if moved > 3000: grid = None; calm = 0                         # the track was just loaded
    elif moved < 30:
        calm += 1
        if calm >= 10 and any(here): grid = here
    else:
        calm = 0
        if grid and math.dist(here, grid) > 300: break
say('the start')


def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    call('step', frames=2, wait=True); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)


def buttons(keys):
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    return hex(b)


def tap():
    r = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)
    if not r.get('ok'): fail(f'no sound capture in this build: {r}')
    return r['tap_total']


def hold(b):
    if not call('set_input', port=1, buttons=b, connected=1).get('ok'): fail('pad')


def step(n):
    if not call('step', frames=n, wait=True).get('ok'): fail('no step')


def hd(**kw):
    r = call('hd_textures', **kw)
    if not r.get('ok'): fail(f'hd_textures: {r}')
    return r


def share(a, b):
    q = b['draw_queries'] - a['draw_queries']
    return (b['applied_draws'] - a['applied_draws']) / q if q else 0.0


def shot_to(folder, at):
    if not call(SHOT, path=f'{OUT}/{folder}/f{at:04d}.png').get('ok'): fail('no picture')


r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
if not hd().get('active'): fail('no HD pack is active')
a = hd(); step(50); live = share(a, hd())
state('save'); state('load'); step(100)                        # the first load in a run of the program does not replay the same
a = hd(); step(50); loaded = share(a, hd())
say(f'HD share of the draws: {live:.2f} while playing, {loaded:.2f} after a save state is loaded')
kept = loaded >= 0.9 * live                                    # else the HD play starts from here without loading
if kept: state('load')
else: state('save')

runs = []; where = []; first = tap(); a = hd()
for at in range(NEED):
    now = steer()
    if now is None: fail('the ship is gone')
    b = buttons(now[0]); runs.append(b)
    hold(b); step(1); where.append(position()); shot_to('hd', at)
    if at % 250 == 0: say('HD picture', at, 'screen', screen())
with_hd = share(a, hd()); last = tap()
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(first), count=str(last - first))
if not r.get('ok'): fail(f'no sound: {r}')

hd(replacements=0)                                             # the same race again with the original textures
if not call('dithering', mode=1).get('ok'): fail('no dithering command')
if not kept: state('load'); step(100)
state('load'); a = hd(); far = 0.0
for at, b in enumerate(runs):
    hold(b); step(1); far = max(far, math.dist(position(), where[at])); shot_to('original', at)
    if at % 250 == 0: say('original picture', at, 'ship', round(far), 'units from the HD play at most')
without = share(a, hd())
w_ = wave.open(f'{OUT}/sound.wav'); pcm = w_.readframes(w_.getnframes())
holes = sum(1 for i in range(0, len(pcm) - 1764, 1764) if not any(pcm[i:i + 1764]))     # hundredths of a second of pure silence
call('continue')
miss = call('dispatch_stats').get('miss_total')
w, h = struct.unpack('>II', open(f'{OUT}/hd/f0000.png', 'rb').read()[16:24])
os.remove(f'{OUT}/one.wav')
for n in STILLS:
    for side in ('hd', 'original'): shutil.copy(f'{OUT}/{side}/f{n:04d}.png', f'{OUT}/stills/{side}-f{n:04d}.png')
open(f'{OUT}/take.txt', 'w').write(f'''Wipeout 3 Special Edition (Europe) on macOS
pictures: {NEED} with the HD textures (hd/) and {NEED} with the original ones (original/), 50 a second, taken at {w}x{h}, internal resolution {IR or "native"}
the same race: same save state, same buttons; the ship is at most {far:.0f} units from its place in the other play at the same picture
HD share of the draws: {with_hd:.0%} in the HD play, {without:.0%} in the other
dithering: off in the HD play; the console's own ("on") in the other
sound: 44100 Hz stereo, {(last - first) / 44100:.2f} s, of the HD play; {holes} hundredths of a second are pure silence
stills/ holds pictures {", ".join(f"f{n:04d}" for n in STILLS)} of both plays
a single race on the first track, from the start, among the other ships; steered by a script that reads the ship's place in the memory, not by a person
unknown dispatches: {miss}
''')
print(open(f'{OUT}/take.txt').read())
if miss != 0: fail('code was called that nobody translated')
if not 29.8 < (last - first) / 44100 < 30.4 or holes > 20: fail('the sound is not the 30 seconds of this play')
if with_hd < 0.5 or without > 0: fail('the two plays are not one with HD and one without')
if far > 100: fail('the two plays are not the same race')
print('FILM OK')
