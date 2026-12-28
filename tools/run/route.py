#!/usr/bin/env python3
"""route.py <save|load|manual|race|soak|music|controls|capture>: the routes of Wipeout 3, waiting on the screen number in the memory. Pictures in logs/shots.
save: change one thing in the game, audio and video setups, then LOAD / SAVE.  load: after a restart, look at the three screens.
race: single race, first league, class, track and team, then the pilot (pilot.py) until the race is over.
soak: races one after the other for SOAK_MIN (30) minutes.
manual: ask for the load by hand.  capture: copies of the memory during a race, in logs/ram."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
from pilot import drive, position, restart

SCREEN = 0x801757B0                     # the menu's screen number, found by comparing memory copies of five screens
MAIN, CLASS, TRACK, OPTIONS, GAME, AUDIO, VIDEO = 3, 4, 5, 11, 12, 16, 17
ITEM = {GAME: 0, 'controls': 1, AUDIO: 2, VIDEO: 3, 'loadsave': 6}      # lines of the options list; its cursor stays where it was


def screen(): return u32(SCREEN)
def look(name, wait=200): frames(wait); say(name, 'screen', screen()); shot(name)
def down(n):
    for _ in range(n): press('DOWN', after=40)
def card():
    """The files on the first memory card, as its directory names them."""
    d = open(os.path.join(os.environ.get('CARD_DIR') or os.path.join(W, 'saves-test'), 'card1.mcd'), 'rb').read()
    return [d[128 * i + 10:128 * i + 30].split(b'\0')[0].decode() for i in range(1, 16) if d[128 * i] == 0x51]


def main_menu():
    reach('main', lambda: screen() == MAIN, limit=240)
    frames(150)


def options():
    main_menu(); down(4); press('CROSS'); look('options')
    if screen() != OPTIONS: fail(f'not in the options: {screen()}')


at = 0
def open_item(what, name):
    global at
    move = ITEM[what] - at; at = ITEM[what]
    for _ in range(abs(move)): press('DOWN' if move > 0 else 'UP', after=40)
    press('CROSS'); look(name)
    if isinstance(what, int) and screen() != what: fail(f'not in {name}: screen {screen()}')


def back_to_options():
    for _ in range(4):
        if screen() == OPTIONS: return
        press('TRIANGLE'); frames(200)
    fail(f'cannot get back to the options: screen {screen()}')


def leave(lines):
    """Keep what was changed: go down to [EXIT] and choose it. TRIANGLE (RETURN) puts the old values back."""
    down(lines); press('CROSS'); frames(200)
    if screen() != OPTIONS: fail(f'[EXIT] did not come back to the options: screen {screen()}')


def to_grid():
    main_menu(); press('CROSS'); look('league'); press('CROSS'); look('class')
    if screen() != CLASS: fail(f'not on the class screen: {screen()}')
    press('CROSS'); look('track')
    if screen() != TRACK: fail(f'not on the track screen: {screen()}')
    press('CROSS'); look('team'); press('CROSS'); look('loading', 100); look('grid', 900)


def settings(tag):
    for what, name in ((GAME, 'game'), (AUDIO, 'audio'), (VIDEO, 'video')):
        open_item(what, f'{tag}-{name}'); back_to_options()


def dump(name):
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        for a in range(0, 0x200000, 0x1000): f.write(ram(0x80000000 + a, 0x1000))


mode = sys.argv[1]
if mode == 'save':
    options()
    open_item(GAME, 'game'); down(1); press('LEFT'); press('LEFT'); look('game-changed'); leave(4)           # fewer opponents
    open_item(AUDIO, 'audio')
    for _ in range(4): press('LEFT')                                                                          # less music
    down(2); press('RIGHT'); look('audio-changed'); leave(2)                                                 # sound mode
    open_item(VIDEO, 'video'); down(1); press('RIGHT'); look('video-changed'); leave(3)                      # widescreen
    settings('kept')
    open_item('loadsave', 'loadsave')
    down(1); press('CROSS'); look('slot', 300)                       # LOAD is the first line, SAVE the second
    for i in range(8):
        press('CROSS'); look(f'save{i}', 500)
        if card(): break
    print('card:', card(), flush=True)
    if not card(): fail('no file was written on the memory card')
    look('saved', 500)
elif mode == 'load':                                                 # the game loads the card by itself when it starts
    look('boot', 1500); options(); settings('after'); print('card:', card(), flush=True)
elif mode == 'manual':                                               # after the start, ask for the load by hand too
    look('boot', 1500); options(); open_item('loadsave', 'loadsave'); press('CROSS'); look('slot', 300)
    for i in range(3): press('CROSS'); look(f'load{i}', 500)
    print('screen after the load:', screen(), flush=True)
    if screen() == MAIN:
        press('CROSS'); frames(200)
        if screen() != OPTIONS: press('TRIANGLE'); frames(200); down(4); press('CROSS'); frames(200)
    for _ in range(3):
        if screen() != OPTIONS: press('TRIANGLE'); frames(200)
    if screen() != OPTIONS: fail(f'not in the options: {screen()}')
    at = ITEM['loadsave']; settings('after'); print('card:', card(), flush=True)
elif mode == 'capture':                                              # memory copies of a ship going straight, then turning
    to_grid(); dump('grid'); put(1, 'CROSS'); frames(250)
    for i in range(3): dump(f'go{i}'); shot(f'go{i}'); frames(40)
    put(1, 'CROSS+LEFT')
    for i in range(3): frames(20); dump(f'left{i}'); shot(f'left{i}')
    put(1)
elif mode == 'race':
    to_grid()
    racing = screen(); f0, t0 = frame(), time.time()
    put(1, 'CROSS')
    drive(racing, screen)
    say(f'{(frame() - f0) / (time.time() - t0):.1f} VBlanks a second over the whole race')
    look('finished', 300); press('CROSS'); look('record', 300)
    down(1); press('CROSS'); look('after-name', 300)                 # [exit] of the record's name entry
    for i in range(6):
        if screen() == MAIN: break
        press('CROSS'); look(f'after{i}', 250)
elif mode == 'soak':                                                 # race after race, for SOAK_MIN minutes of the clock
    to_grid(); grid = position(); racing = screen(); minutes = float(os.environ.get('SOAK_MIN', 30))
    f0, t0 = frame(), time.time(); races = 0
    while True:
        put(1, 'CROSS'); drive(racing, screen); races += 1
        o = call('audio_stats').get('out', {}); m = call('dispatch_stats').get('miss_total')
        say(f'race {races} done', f'{(frame() - f0) / (time.time() - t0):.2f} VBlanks a second since the start, underruns', o.get('underruns'), 'unknown', m)
        look(f'soak{races}', 300)
        if time.time() - t0 >= minutes * 60: break
        restart(grid)
    say(f'soak: {(time.time() - t0) / 60:.1f} minutes, {races} races')
elif mode == 'music':                                                # 6 s of a race's sound, for music_check.py. Needs build-measure.
    to_grid(); put(1, 'CROSS'); frames(900)
    d = os.path.join(W, 'logs', 'music'); os.makedirs(d, exist_ok=True); N = 6 * 44100
    def tap(t, start, n): return call('audio_wav', tap=t, path=f'{d}/tap{t}.wav', start=str(start), count=str(n))
    for t in (0, 1):
        r = tap(t, 0, 1)
        if not r.get('ok'): fail(f'no sound capture in this build: {r}')
        print('tap', t, tap(t, r['tap_total'] - N, N), flush=True)
    st = call('spu_status'); print('volumes', {k: st.get(k) for k in ('main_l', 'main_r', 'cd_l', 'cd_r')})
    put(1)
elif mode == 'controls':                                             # the pad's setup screen: which button does what
    options(); open_item('controls', 'controls'); press('CROSS'); look('controls-inside', 300)
else:
    sys.exit(__doc__)
report()
