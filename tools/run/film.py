#!/usr/bin/env python3
"""film.py <folder>: 30 seconds of the first race, one picture for every picture of the disc (frames/f0000.png and up), its sound
(sound.wav), stills of the menus and take.txt. The race is played from a save state picture by picture, the pilot steering; the sound is
the one the game made during these pictures. Start it through run.sh on build-measure/ with PSX_X_DEBUG_PAUSE=1 (the step commands);
IR=4x draws at four times the console's resolution, and then the same buttons at normal speed measure speed, sound gaps and memory."""
import os, struct, subprocess, sys, time, wave
from steps import *
from pilot import steer

SCREEN = 0x801757B0
NEED = 30 * 50
OUT = os.path.abspath(sys.argv[1]); os.makedirs(f'{OUT}/frames', exist_ok=True)
IR = os.environ.get('IR', ''); SHOT = 'screenshot_hires' if IR else 'screenshot_file'


def screen(): return u32(SCREEN)
def still(name):
    if not call(SHOT, path=f'{OUT}/{name}.png').get('ok'): fail(f'no picture {name}')


reach('main', lambda: screen() == 3, limit=240); frames(150); still('still-main')
for name, want in (('league', 43), ('class', 4), ('track', 5)):
    press('CROSS'); frames(200); still(f'still-{name}')
    if screen() != want: fail(f'not on the {name} screen: {screen()}')
press('CROSS'); frames(200); still('still-team'); press('CROSS'); frames(1000)
put(1, 'CROSS'); frames(120)                                    # the thrust through the countdown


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


r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
state('save'); state('load'); step(100)                        # the first load in a run of the program does not replay the same

# first play: the pilot steers, picture by picture; the buttons are kept as runs of [buttons, pictures]
state('load'); runs = []; first = tap()
for at in range(NEED):
    now = steer()
    if now is None: fail('the ship is gone')
    b = buttons(now[0])
    if runs and runs[-1][0] == b: runs[-1][1] += 1
    else: runs.append([b, 1])
    hold(b); step(1)
    if not call(SHOT, path=f'{OUT}/frames/f{at:04d}.png').get('ok'): fail('no picture')
    if at % 250 == 0: say('picture', at, 'screen', screen())

# the sound of the same play: the sound chip's output is made as the game runs, step by step (a second play of the same buttons does not
# end on the same picture in this game, so it cannot give the sound)
last = tap()
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(first), count=str(last - first))
if not r.get('ok'): fail(f'no sound: {r}')
w = wave.open(f'{OUT}/sound.wav'); pcm = w.readframes(w.getnframes())
holes = sum(1 for i in range(0, len(pcm) - 1764, 1764) if not any(pcm[i:i + 1764]))     # hundredths of a second of pure silence
speed = 'not measured here'
if IR:                                                          # the same at normal speed, the game running by itself
    def gaps(): return call('audio_stats').get('out', {}).get('underruns')
    pid = subprocess.run(['lsof', '-nP', '-iTCP:4387', '-sTCP:LISTEN', '-t'], capture_output=True, text=True).stdout.split()[0]
    def rss(): return int(subprocess.run(['ps', '-o', 'rss=', '-p', pid], capture_output=True, text=True).stdout or 0) // 1024
    state('load'); call('continue'); f0, t0, g0, most = frame(), time.time(), gaps(), rss(); at = f0
    for b, n in runs:
        hold(b); at += n
        while frame() < at: time.sleep(0.005)
        most = max(most, rss())
    f1, t1 = frame(), time.time()
    speed = f'at normal speed: {f1 - f0} VBlanks in {t1 - t0:.1f} s = {(f1 - f0) / (t1 - t0):.2f} a second, {gaps() - g0} sound gaps, memory {most} MB at most'
call('continue')
miss = call('dispatch_stats').get('miss_total')
w, h = struct.unpack('>II', open(f'{OUT}/frames/f0000.png', 'rb').read()[16:24])
os.remove(f'{OUT}/one.wav')
open(f'{OUT}/take.txt', 'w').write(f'''Wipeout 3 Special Edition (Europe) on macOS
pictures: {NEED}, one for every picture of the disc (50 a second), {w}x{h}, internal resolution {IR or "native"}
sound: 44100 Hz stereo, {(last - first) / 44100:.2f} s, taken while the pictures were made; {holes} hundredths of a second are pure silence
a single race on the first track, from the countdown; steered by a script that reads the ship's place in the memory, not by a person
speed: {speed}
unknown dispatches: {miss}
''')
print(open(f'{OUT}/take.txt').read())
if miss != 0: fail('code was called that nobody translated')
if not 29.8 < (last - first) / 44100 < 30.4 or holes > 20: fail('the sound is not the 30 seconds of this play')
print('FILM OK')
