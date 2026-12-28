#!/usr/bin/env python3
"""route.py <save|load|race>: the routes of Wipeout 3, waiting on the screen number in the memory. Pictures in logs/shots.
save: turn the game's widescreen correction on, then walk into LOAD / SAVE.  load: after a restart, look at the same option.
race: single race, first league, class, track and team, then hold the thrust and look at the race; the sound is recorded."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

SCREEN = 0x801757B0                     # the menu's screen number, found by comparing memory copies of five screens
MAIN, CLASS, TRACK, OPTIONS, VIDEO = 3, 4, 5, 11, 17


def screen(): return u32(SCREEN)
def look(name, wait=200): frames(wait); say(name, 'screen', screen()); shot(name)
def down(n):
    for _ in range(n): press('DOWN', after=40)
def card():
    """The files on the first memory card, as its directory names them."""
    d = open(os.path.join(W, 'saves-test', 'card1.mcd'), 'rb').read()
    return [d[128 * i + 10:128 * i + 30].split(b'\0')[0].decode() for i in range(1, 16) if d[128 * i] == 0x51]


def main_menu():
    reach('main', lambda: screen() == MAIN, limit=240)
    frames(150)


def video():
    main_menu(); down(4); press('CROSS'); look('options')
    if screen() != OPTIONS: fail(f'not in the options: {screen()}')
    down(3); press('CROSS'); look('video')
    if screen() != VIDEO: fail(f'not in the video setup: {screen()}')


def back_to_options():
    for _ in range(6):
        if screen() == OPTIONS: return
        press('TRIANGLE'); frames(100)
    fail(f'cannot get back to the options: screen {screen()}')


def dump(name):
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        for a in range(0, 0x200000, 0x1000): f.write(ram(0x80000000 + a, 0x1000))


mode = sys.argv[1]
if mode == 'save':
    video(); down(1); press('RIGHT'); look('widescreen')
    back_to_options(); down(3)
    # the dialog is not known yet: try the simplest ways in turn until the card holds a file
    for i, keys in enumerate(['CROSS CROSS CROSS CROSS', 'DOWN CROSS CROSS CROSS CROSS', 'RIGHT CROSS CROSS CROSS', 'DOWN DOWN CROSS CROSS CROSS']):
        press('CROSS'); look(f'loadsave{i}')
        for j, k in enumerate(keys.split()):
            press(k); look(f'save{i}-{j}-{k}', 300)
            if card(): break
        print('card:', card(), flush=True)
        if card(): look('saved', 500); break
        back_to_options()
    if not card(): fail('no file was written on the memory card')
elif mode == 'load':
    look('boot-1', 1500); press('CROSS'); look('boot-2', 300)
    video(); print('card:', card(), flush=True)
elif mode == 'race':
    main_menu(); press('CROSS'); look('league'); press('CROSS'); look('class')
    if screen() != CLASS: fail(f'not on the class screen: {screen()}')
    press('CROSS'); look('track')
    if screen() != TRACK: fail(f'not on the track screen: {screen()}')
    press('CROSS'); look('team'); press('CROSS'); look('loading', 100); look('grid', 900)
    racing = screen()
    put(1, 'CROSS')
    for i in range(3): frames(150); dump(f'race{i}')                 # for finding the ship in the memory
    print(call('audio_wav', path=f'{W}/logs/race.wav'), flush=True)
    away = 0
    for i in range(60):
        f0, t0 = frame(), time.time(); frames(500); rate = (frame() - f0) / (time.time() - t0)
        say(f'race{i:02d}', 'screen', screen(), f'{rate:.1f} VBlanks a second'); shot(f'race{i:02d}')
        away = away + 1 if screen() != racing else 0
        if away >= 2: break
        put(1, 'CROSS')
    put(1); look('after', 300); press('CROSS'); look('after-cross', 300)
else:
    sys.exit(__doc__)
report()
