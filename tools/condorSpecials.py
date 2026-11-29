#!/usr/bin/env python3
"""Private helper: re-adds the hand-made Condor special D-ASGE (black/white stripes, red emblem) after syncTails.py /
condorRegistrations.py have rewritten index.json and registrations.json. Own simple artwork derived from the stripe tail
(no names, no original emblem). Run from the adapter folder: python3 tools/condorSpecials.py"""
import json
from pathlib import Path

D = Path('admin/aircraft/tails')
svg = (D / 'condor-1.svg').read_text().replace('#0D70B1', '#151515')
svg = svg.replace('</g>\n</svg>', '</g>\n<circle cx="205" cy="268" r="80" fill="#E30613" stroke="white" stroke-width="9"/>\n'
                  '<circle cx="205" cy="268" r="54" fill="none" stroke="white" stroke-width="7"/>\n</svg>')
(D / 'condor-special-asge.svg').write_text(svg)
ix = json.loads((D / 'index.json').read_text())
ix['airlines']['CFG']['variantFiles']['black'] = 'condor-special-asge.svg'
(D / 'index.json').write_text(json.dumps(ix, ensure_ascii=False, separators=(',', ':')))
rg = json.loads((D / 'registrations.json').read_text())
rg['regs']['D-ASGE'] = {'v': 'black', 't': 'A320'}
(D / 'registrations.json').write_text(json.dumps(rg, ensure_ascii=False, separators=(',', ':')))
print('D-ASGE added')
