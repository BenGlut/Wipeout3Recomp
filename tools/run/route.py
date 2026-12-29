#!/usr/bin/env python3
"""route.py <save|load|manual|race|play|soak|music|controls|capture|hd|hdmiss|boot|lang-en|lang-fr|lang-de|lang-it|lang-es>: the routes of Wipeout 3, waiting on the screen number in the memory. Pictures in logs/shots.
save: change one thing in the game, audio and video setups, then LOAD / SAVE.  load: after a restart, look at the three screens.
race: single race, first league, class, track and team, then the pilot (pilot.py) until the race is over.
soak: races one after the other for SOAK_MIN (30) minutes.
hd: with GAME_HD=<pack> IR=4x (run.sh): menus, then a race; on each screen the engine's count of the draws made with a picture of the pack.
hdmiss: as hd, on build-measure/: which uploads the textured draws of one picture read that have no picture in the pack.
oldstate, after: the two halves of an update's test. oldstate: save, then a race kept in save state 3. after: settings and card, then that state.
boot: from a fresh card, START and CROSS in turn, with a picture and the screen number before each press.
lang-xx: from a fresh card, choose a language on the first start, then count as hd does on the menus in that language; with RACE=1
also one single race on Porto Kora.
play <game> <track>: game 0 single race, 1 time trial, 2 challenge, 3 tournament; track 0 to 3 = Porto Kora, Mega Mall, Sampa Run,
Stanza Inter. Cross screen by screen until a ship is on a track, then the pilot for LAPS (2) laps, then the result screens.
A tournament goes on to the next grid, RACES (4) races in all.
manual: ask for the load by hand.  capture: copies of the memory during a race, in logs/ram."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *
from pilot import SHIP, drive, next_grid, position, restart

SCREEN = 0x801757B0                     # the menu's screen number, found by comparing memory copies of five screens
MAIN, CLASS, TRACK, OPTIONS, GAME, AUDIO, VIDEO = 3, 4, 5, 11, 12, 16, 17
AUTOLOAD = 42                           # the first screen of the menus: the game reads the card, then asks for the language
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


def hd(): return call('hd_textures')


def count(name, span=100):
    """How many of the draws of this screen are made with a picture of the pack, and a picture of it."""
    frames(100); a = hd(); frames(span); b = hd()
    tell(name, a, b)


def tell(name, a, b):
    q, m, ap = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
    say(f'hd {name}: applied {ap} matched {m} of {q} draws', f'({100 * ap / q:.1f} %)' if q else '', b.get('diagnostic') or '')
    if not call('screenshot_hires', path=f'{OUT}/hd-{name}.png').get('ok'): fail('no picture')


def settings(tag):
    for what, name in ((GAME, 'game'), (AUDIO, 'audio'), (VIDEO, 'video')):
        open_item(what, f'{tag}-{name}'); back_to_options()


def dump(name):
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        for a in range(0, 0x200000, 0x1000): f.write(ram(0x80000000 + a, 0x1000))


def loaded(): return 0x80010000 <= u32(SHIP) < 0x80200000       # the ship's record is empty until a track is loaded


def race_to_results(label, tag, wait=900, results=True):
    """From a track just loaded: the grid, the race with the pilot, the result screens. A ship left on the grid runs out of
    checkpoint time, so `wait` is counted from where the caller stands."""
    look(f'{tag}-grid', wait); grid = position(); racing = screen(); a = hd(); f0, t0 = frame(), time.time(); put(1, 'CROSS')
    sections = drive(racing, screen, laps=int(os.environ.get('LAPS', 2)), stall=30)
    say(f'{label}: {sections} sections, {(frame() - f0) / (time.time() - t0):.1f} VBlanks a second')
    tell(tag, a, hd())
    for i in range(5 if results else 0):
        look(f'{tag}-result{i}', 300)
        if screen() == MAIN: break
        press('CROSS')
    return grid


def snapshot(op, slot=3):
    """One of the engine's save states, as the player's keys make them."""
    r = call('savestate', slot=slot, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    frames(60); end = time.time() + 30
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.1)
    say('state', op, 'slot', slot, call('savestate_status'))


mode = sys.argv[1]
if mode in ('save', 'oldstate'):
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
    if mode == 'oldstate':                                           # then a race under way, kept in a save state
        if screen() != MAIN: back_to_options(); press('TRIANGLE'); main_menu()      # a save goes back to the main menu by itself
        for _ in range(4): press('UP', after=40)                     # from [OPTIONS] to [SINGLE RACE]
        to_grid(); racing = screen(); put(1, 'CROSS'); drive(racing, screen, limit=12)
        look('before-state', 5); snapshot('save'); say('ship at', position())
elif mode == 'after':                                                # after an update: settings, card, then the old save state
    look('boot', 1500); options(); settings('after'); print('card:', card(), flush=True)
    press('TRIANGLE'); main_menu(); snapshot('load'); racing = screen(); look('state-loaded', 5); say('ship at', position())
    a = hd(); put(1, 'CROSS'); drive(racing, screen, limit=10); tell('state', a, hd()); say('pack', hd().get('replacement_count'), 'pictures')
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
elif mode == 'play':                                                 # any of the four games on any of the open tracks
    game, track = int(sys.argv[2]), int(sys.argv[3]); main_menu(); down(game); press('CROSS'); picked = False
    for i in range(12):
        for _ in range(25):                                          # 250 frames, watching for the track to be loaded
            if loaded(): break
            frames(10)
        if loaded(): break
        look(f'menu{i}', 0)
        if screen() == TRACK and not picked:
            for _ in range(track): press('RIGHT', after=60)
            look('picked', 60); picked = True
        press('CROSS')
    else: fail('no track was loaded')
    wait = int(os.environ.get('GRID', 300))
    if game != 3: race_to_results(f'play {game} {track}', 'race', wait)
    else:                                                            # a tournament: Cross through the points to the next grid
        grid = race_to_results('tournament race 1', 'race1', wait, results=False)
        for r in range(2, int(os.environ.get('RACES', 4)) + 1):
            shot(f'points{r - 1}'); next_grid(grid)
            grid = race_to_results(f'tournament race {r}', f'race{r}', 0, results=False)
        for i in range(8):
            look(f'end{i}', 300)
            if screen() == MAIN: break
            press('CROSS')
elif mode == 'two':                                                  # split screen: the menu shows it once a second pad is plugged in
    put(2); main_menu(); down(4); press('CROSS')
    for i in range(16):
        for _ in range(25):
            if loaded(): break
            frames(10)
        if loaded(): break
        at = screen(); look(f'menu{i}', 0); press('CROSS', after=60)
        if screen() == at and not loaded(): look(f'menu{i}-second', 0); press('CROSS', port=2, after=60)      # player two's own choice
    else: fail('no track was loaded')
    look('two-grid', 300); racing = screen(); a = hd(); f0, t0 = frame(), time.time(); put(2, 'CROSS'); put(1, 'CROSS')
    sections = drive(racing, screen, stall=60); put(2)                # the pilot steers player one; player two only holds the thrust
    say(f'two players: {sections} sections, {(frame() - f0) / (time.time() - t0):.1f} VBlanks a second'); tell('two', a, hd())
    for i in range(8):
        look(f'two-result{i}', 300)
        if screen() == MAIN: break
        press('CROSS')
elif mode == 'soak':                                                 # race after race, for SOAK_MIN minutes of the clock
    to_grid(); grid = position(); racing = screen(); minutes = float(os.environ.get('SOAK_MIN', 30))
    def sound():                                                     # rule C46: the seconds of sound the device took, and what was in it
        a = call('audio_stats'); taps = {x['name']: x for x in a['taps']}; h = taps['host']
        return a['out'], h['frames'] / h['rate'], h['audible'], taps['spu_out']['audible']
    out, s0, _, _ = sound(); u0 = out.get('underruns'); say('sound device', out.get('mode'), 'active', out.get('active'), out.get('host_rate'), 'Hz, underruns', u0)
    f0, t0 = frame(), time.time(); races = 0; driven = 0.0
    while True:
        a = hd(); t1 = time.time(); put(1, 'CROSS'); sections = drive(racing, screen, stall=30); races += 1; driven += time.time() - t1
        out, s, _, _ = sound()
        if races == 1 and (s - s0) < 0.9 * (time.time() - t0): fail(f'the sound device took {s - s0:.1f} s of sound in {time.time() - t0:.1f} s')
        say(f'race {races}: {sections} sections in {time.time() - t1:.0f} s')
        tell(f'soak{races}', a, hd())
        out, s, audible, made = sound(); m = call('dispatch_stats').get('miss_total')
        say(f'race {races} done', f'{(frame() - f0) / (time.time() - t0):.2f} VBlanks a second since the start, underruns', out.get('underruns'),
            f'unknown {m}, sound taken {(s - s0) / (time.time() - t0):.3f} of the time, audible made {made} heard {audible}')
        look(f'soak{races}', 300)
        if time.time() - t0 >= minutes * 60: break
        if restart(grid, still=3) == 'new': grid = position()          # a race won: the next track was taken
    say(f'soak: {(time.time() - t0) / 60:.1f} minutes, {driven / 60:.1f} of them driving, {races} races, underruns {out.get("underruns") - u0}, mode {out.get("mode")}',
        'interpreted', call('dirty_ram_stats').get('insns_run'))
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
elif mode == 'hd':                                                   # how much of what is drawn comes from the pack, screen after screen
    main_menu(); say('pack', {k: hd().get(k) for k in ('active', 'replacements', 'replacement_count', 'backend', 'diagnostic')}); count('main')
    for name in ('league', 'class', 'track', 'team'):
        press('CROSS'); frames(100); count(name)
    press('CROSS'); frames(900); count('grid'); racing = screen(); put(1, 'CROSS')
    for i in range(1, 7):
        drive(racing, screen, limit=12); put(1, 'CROSS'); count(f'race{i}', 25)
    drive(racing, screen, laps=1); frames(200); count("results")
elif mode == 'hdmiss':                                               # the draws that are not in HD: what do they read?
    seen = {}
    def upload(x, y):
        if (x, y) not in seen: u = call('hd_uploads', x=x, y=y).get('uploads', []); seen[x, y] = u[0] if u else None
        return seen[x, y]
    def textured(entries):
        """(vram x, y, depth) of a texel inside every textured shape of a picture's drawing commands."""
        mode = 0
        for e in entries:
            op = int(e['op'], 16); w = [int(v, 16) for v in e['w']]
            if op == 0xE1: mode = w[0]; continue
            if 0x20 <= op < 0x40 and op & 4:
                step = 3 if op & 0x10 else 2; n = 4 if op & 8 else 3
                if len(w) < 2 + step * (n - 1) + 1: continue
                uv = [w[2 + step * i] for i in range(n)]; tp = uv[1] >> 16
                u = sum(t & 255 for t in uv[:3]) // 3; v = sum(t >> 8 & 255 for t in uv[:3]) // 3
            elif 0x60 <= op < 0x80 and op & 4 and len(w) > 2:
                tp = mode; u = (w[2] & 255) + 2; v = (w[2] >> 8 & 255) + 2
            else: continue
            depth = min(tp >> 7 & 3, 2)
            yield (tp & 15) * 64 + u // (4, 2, 1)[depth], (tp >> 4 & 1) * 256 + v, depth
    def miss(name):
        seen.clear(); f = frame(); found = {}; total = bad = 0
        for k in (3, 2):
            r = call('gpu_frame_dump', frame=f - k, count=20000)
            if not r.get('ok'): fail(f'no frame dump: {r}')
            for x, y, depth in textured(r['entries']):
                total += 1; u = upload(x, y)
                if u and u['in_pack']: continue
                bad += 1
                key = ('nothing uploaded there', depth, x // 64 * 64, y // 256 * 256) if not u else (u['hash'], depth, u['w'], u['h'])
                found.setdefault(key, [0, (x, y), u and u['rect']]); found[key][0] += 1
        say(f'hdmiss {name}: {bad} of {total} textured shapes without a picture, {len(found)} blocks')
        for key, (n, at_, rect) in sorted(found.items(), key=lambda t: -t[1][0])[:14]:
            print('   ', n, 'x', key, 'e.g. at', at_, 'rect', rect, flush=True)
        for key, (n, at_, rect) in found.items():                    # the words of the block itself, to find where it comes from
            if not rect or key[0] == 'nothing uploaded there': continue
            x0, y0 = rect[0], rect[1]; w, h = key[2], key[3]; data = bytearray()
            for row in range(0, h, 64):
                words = bytes.fromhex(call('vram_peek', x=x0, y=y0 + row, w=w, h=min(64, h - row))['hex'])
                data += bytes(b for i in range(0, len(words), 2) for b in (words[i + 1], words[i]))      # little-endian, as sent
            d = os.path.join(W, 'logs', 'hdm'); os.makedirs(d, exist_ok=True)
            open(f'{d}/{key[0]}-{w}x{h}.bin', 'wb').write(data)
        shot(f'miss-{name}')
        keep(name, f)
    def keep(name, f):
        """The picture's drawing commands, the whole video memory and the upload under each sampled texel, to study them away from the game."""
        d = os.path.join(W, 'logs', 'hdm'); os.makedirs(d, exist_ok=True)
        entries = call('gpu_frame_dump', frame=f - 2, count=20000)['entries']
        texels = {f'{x},{y}': upload(x, y) for x, y, depth in textured(entries)}
        with open(f'{d}/{name}.json', 'w') as out: json.dump(dict(entries=entries, texels=texels), out)
        vram = bytearray(1024 * 512 * 2)
        for y in range(0, 512, 128):
            for x in range(0, 1024, 128):
                words = bytes.fromhex(call('vram_peek', x=x, y=y, w=128, h=128)['hex'])
                for row in range(128):                             # the words come most significant byte first
                    part = bytearray(words[row * 256:(row + 1) * 256]); part[0::2], part[1::2] = part[1::2], part[0::2]
                    at_ = (y + row) * 2048 + x * 2; vram[at_:at_ + 256] = part
        with open(f'{d}/{name}.vram', 'wb') as out: out.write(vram)
    main_menu(); miss('main'); press('CROSS'); frames(200); press('CROSS'); frames(200); miss('class')
    press('CROSS'); frames(200); press('CROSS'); frames(200); press('CROSS'); frames(900); put(1, 'CROSS'); racing = screen()
    drive(racing, screen, limit=15); put(1, 'CROSS'); miss('race')
elif mode.startswith('lang-'):
    lang = mode[5:]; moves = {'en': (), 'fr': ('UP',), 'de': ('UP', 'UP'), 'it': ('DOWN',), 'es': ('DOWN', 'DOWN')}[lang]
    first = hd()
    reach('autoload', lambda: screen() == AUTOLOAD, limit=240)
    reach('language', lambda: screen() == 1, keys='SELECT', limit=120); frames(200)     # SELECT does nothing: it only waits
    tell(f'{lang}-start', first, hd())
    for key in moves: press(key, after=40)
    count(f'{lang}-language'); press('CROSS'); main_menu(); count(f'{lang}-main')
    for name in ('league', 'class', 'track', 'team'):
        press('CROSS'); frames(100); count(f'{lang}-{name}')
    if os.environ.get('RACE'): press('CROSS'); look(f'{lang}-loading', 100); race_to_results(f'{lang} race', f'{lang}-race')
elif mode == 'boot':
    for i in range(14): frames(400); say('boot', i, 'screen', screen()); shot(f'boot{i:02d}'); press('CROSS' if i % 2 else 'START')
else:
    sys.exit(__doc__)
report()
