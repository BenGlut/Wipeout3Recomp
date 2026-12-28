#!/usr/bin/env python3
"""state.py [<address>:<length> ...]: one line about the running game (while pad.py holds it): frame, protection value (COP0 r3), CD sound counted,
drive, unknown code; then the memory asked for. Reads only."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
a = call('audio_stats'); cd = next(t for t in a['taps'] if t['name'] == 'cd_in'); out = next(t for t in a['taps'] if t['name'] == 'spu_out')
print(json.dumps(dict(frame=call('frame')['frame'], r3=call('cop0').get('bpc'), cd_nonzero=cd['nonzero'], cd_audible=cd['audible'], cd_peak=cd['peak'],
                      spu_audible=out['audible'], miss=call('dispatch_stats').get('miss_total'), interp=call('dirty_ram_stats').get('insns_run'))))
print('drive:', json.dumps(call('cdrom_state'))[:700])
for r in sys.argv[1:]:
    p, n = r.split(':'); print(r, call('read_ram', addr=p, len=int(n, 0)).get('hex'))
