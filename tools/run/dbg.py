import json, socket, sys
def call(cmd, tcp_port=4387, **kw):  # 'port' is a server field (pad port), not the TCP port
    kw['cmd'] = cmd
    import time
    for attempt in range(20):  # the server is pumped by the game loop: retry a refused connect
        try:
            s = socket.create_connection(('127.0.0.1', tcp_port), timeout=30); break
        except ConnectionRefusedError:
            if attempt == 19: raise
            time.sleep(0.25)
    s.sendall((json.dumps(kw) + '\n').encode()); buf = b''
    while not buf.endswith(b'\n'):
        c = s.recv(1 << 20)
        if not c: break
        buf += c
    s.close(); return json.loads(buf)
def frames(n):
    """Wait until the game made n more VBlanks: the same time for the game whether it is paced or runs as fast as it can."""
    import time
    end = call('frame')['frame'] + n; limit = time.time() + 5 + n / 5
    while call('frame')['frame'] < end:
        if time.time() > limit: raise SystemExit('FAILED: the game stands still')
        time.sleep(0.01)
def picture(path):
    """What the window shows, or without a window what the game's video memory holds."""
    if not call('present_shot', path=path).get('ok'):
        r = call('screenshot_file', path=path)
        if not r.get('ok'): raise SystemExit(f'FAILED: no picture: {r}')
if __name__ == '__main__':
    kw = {}
    for a in sys.argv[2:]:
        k, v = a.split('=', 1)
        try: v = int(v, 0)
        except ValueError: pass
        kw[k] = v
    print(json.dumps(call(sys.argv[1], **kw)))
