#!/usr/bin/env python3
"""Condor registration -> stripe colour, from the researched snapshot (CFG-colors-researched.json).
Only regular stripe colours that have a tail SVG are written; specials (FlyPink, Eintracht, Hans) are left out on
purpose, so those aircraft stay neutral until a proper asset exists. The aircraft type is kept so the browser can
refuse a livery when the live type does not match (e.g. D-ATCA is an A321, not an A321neo).

usage: python3 tools/condorRegistrations.py <CFG-colors-researched.json> [target=admin/aircraft/tails/registrations.json]
"""
import json, sys
from pathlib import Path

src = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2] if len(sys.argv) > 2 else 'admin/aircraft/tails/registrations.json')
ok = {'blue', 'green', 'yellow', 'red', 'gold'}
regs = {}
for reg, r in src['records'].items():
    if r.get('kind') == 'striped' and r.get('variant') in ok:
        regs[reg.upper()] = {'v': r['variant'], 't': r.get('aircraftType') or ''}
out.write_text(json.dumps({'source': src.get('snapshotDate'), 'regs': regs}, separators=(',', ':')))
print(len(regs), 'registrations')
