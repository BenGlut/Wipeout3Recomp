"""pilot.py: steer the player's ship along the track, from what the memory says, so that a route can end a race.
  from pilot import drive      drive(racing_screen) holds the thrust and steers until the menu's screen number changes
The game keeps the track as a looped list of 64-byte sections (next pointer at 12, centre x, y, z at 16) and the ship of the default
team in a fixed record: a pointer to its section, and before it its position and its forward and right axes (length 4096).
Found on SCES-02845 by comparing copies of the memory of a moving ship."""
import math, struct, time
from steps import call, fail, frame, frames, put, ram, say, shot, u32

SHIP = 0x801F5ED0                                   # the pointer to the section the player's ship is in
POS, FORWARD, RIGHT = -0xC4, -0xB4, -0xA4           # three int32 each, before that pointer
AHEAD, DEAD = 5, 0.06                               # sections looked ahead; angle (radians) left without a press


def position():
    """Where the player's ship is."""
    return struct.unpack('<3i', ram(SHIP + POS, 12))


def restart(grid, presses=24, still=None):
    """After a finished race: Cross through the results (a new record asks for a name, one letter of the default name a press) to
    [restart race], until the ship stands on the grid again. `grid` is position() taken there before the first start. Returns 'same'.
    still=n: also return 'new' when the ship did not move during n presses elsewhere: the grid of the next race, offered after a race won."""
    last = None; calm = 0
    for i in range(presses):
        put(1, 'CROSS'); frames(6); put(1); frames(200); shot(f'restart{i}')
        say('pilot', 'press', i + 1, 'from the grid', round(math.dist(position(), grid)))
        p = position()
        if math.dist(p, grid) < 600: say('pilot', 'on the grid again after', i + 1, 'presses'); return 'same'
        calm = calm + 1 if last and math.dist(p, last) < 500 else 0; last = p     # on a grid it creeps; after a race it flies
        if still and calm >= still: say('pilot', 'the ship stands elsewhere after', i + 1, 'presses: another grid'); return 'new'
    fail(f'the race did not start again after {presses} presses of Cross')


def next_grid(grid, presses=60):
    """After a tournament race: Cross through the points to the grid of the next track, and return as soon as the ship is there, as its
    checkpoint clock runs. There the ship only creeps (the Cross presses are short taps of thrust). On the points screens the replay
    flies, or the ship is eliminated and, as while loading, does not move at all."""
    last = None; calm = 0
    for i in range(presses):
        put(1, 'CROSS'); frames(6); put(1); frames(90); shot(f'next{i}')
        p = position(); moved = math.dist(p, last) if last else 0; far = math.dist(p, grid); last = p
        say('pilot', 'press', i + 1, 'from the grid', round(far), 'moved', round(moved))
        calm = calm + 1 if 0 < moved < 2000 and far > 3000 else 0
        if calm >= 2: say('pilot', 'on the next grid after', i + 1, 'presses'); return
    fail(f'no next race after {presses} presses of Cross')


_seen = {}                                          # sections read once per race: they never move


def section(a):
    """(next section, centre) of the 64-byte section at `a`."""
    if a not in _seen:
        d = ram(a, 64)
        _seen[a] = struct.unpack('<I', d[12:16])[0], struct.unpack('<3i', d[16:28])
    return _seen[a]


def steer():
    """What to hold now: the thrust, and left or right towards a section ahead. Returns (keys, the ship's section, angle), or None when
    the ship's record points at no section (the race is gone)."""
    d = ram(SHIP + POS, 0xC8); here = struct.unpack('<I', d[0xC4:0xC8])[0]
    if not (0x80010000 <= here < 0x80200000): return None
    pos, fwd, right = (struct.unpack('<3i', d[o:o + 12]) for o in (0, FORWARD - POS, RIGHT - POS))
    target = here
    for _ in range(AHEAD): target = section(target)[0]
    to = [c - p for c, p in zip(section(target)[1], pos)]
    angle = math.atan2(sum(a * b for a, b in zip(to, right)), sum(a * b for a, b in zip(to, fwd)))
    return 'CROSS+RIGHT' if angle > DEAD else 'CROSS+LEFT' if angle < -DEAD else 'CROSS', here, angle


def drive(racing, screen, laps=2, limit=900, every=15, stall=None):
    """Hold the thrust and steer until the ship passed `laps` laps of sections, or screen() is no longer `racing`. Returns the sections
    passed. The first-league single race is 2 laps; the game then shows the results and waits for Cross.
    stall=s: also stop when the ship reached no new section for s seconds (stuck, out of time, or a menu)."""
    _seen.clear()                                   # another track may follow
    end = time.time() + limit; moved = time.time(); last_say = 0; away = 0; passed = 0; prev = None; held = None; n = 0; lap = None
    while time.time() < end:
        now = steer()
        if now is None:
            if screen() != racing: break
            fail(f'no section where the ship should say it: {u32(SHIP):#x}')
        keys, here, angle = now
        if lap is None:                             # the length of the loop, from the ship's first section
            p, lap = section(here)[0], 1
            while p != here and lap < 2000: p, lap = section(p)[0], lap + 1
        if keys != held: put(1, keys); held = keys
        if prev is not None and here != prev:       # how far along the list the ship went since the last look
            p = prev
            for k in range(1, 40):
                p = section(p)[0]
                if p == here: passed += k; moved = time.time(); break
        prev = here; n += 1
        if passed >= laps * lap + 30: break
        if stall and time.time() - moved > stall: say('pilot', 'no new section for', stall, 's'); break
        if time.time() - last_say > 10:
            last_say = time.time(); say('pilot', 'sections', passed, f'angle {angle:.2f}', 'screen', screen()); shot(f'drive{n:05d}')
        if n % 20 == 0:
            away = away + 1 if screen() != racing else 0
            if away >= 2: break
        time.sleep(every / 1000)
    put(1)
    say('pilot ends: sections', passed, 'of a track of', lap)
    return passed
