#!/usr/bin/env python3
"""Livery wave 1: own tail artwork (tailBatch8.py) + schematic fuselage signatures for airlines the tail catalogue lacks.
usage: python3 tools/addWave1.py [dir=admin/aircraft/tails]"""
import json, sys
from pathlib import Path
D = Path(sys.argv[1] if len(sys.argv) > 1 else 'admin/aircraft/tails')
idxP, livP = D / 'index.json', D / 'liveries.json'
idx, liv = json.loads(idxP.read_text()), json.loads(livP.read_text())
T = lambda c, **k: {**dict(mode='text', color=c, cx=0.68, w=0.2), **k}
LN = lambda c, y, w=0.02, o=0.0: dict(mode='line', color=c, pts=[[0, y], [0.5, y + 0.02], [1, y]], w=w, off=o)
E = lambda o: [[0.87, o], [0.30, o], [0.03, o + 0.09]]      # stripe edge: level along the window row, rising straight at the tail cone
# code(s) -> (name, tail file, tail colour, zones, extras)
W = [
 (['UAE'], 'Emirates', 'emirates-1', '#FFFFFF', [T('#A8925B', text='Emirates', weight=800, w=0.27, cx=0.33), T('#A8925B', text='الإمارات', weight=700, w=0.09, cx=0.6)], dict(engine='#FFFFFF')),
 (['KAL'], 'Korean Air', 'korean-air-1', '#FFFFFF', [dict(mode='lower', color='#C9D4E0', pts=[[0, 0.7], [0.3, 0.78], [0.7, 0.78], [1, 0.72]]), T('#0B2A6F', text='KOREAN AIR', ls=0.03)], {}),
 (['SIA'], 'Singapore Airlines', 'singapore-airlines-1', '#1D1B5C', [dict(mode='winPoly', color='#1D1B5C', pts=E(-0.035) + E(0.035)[::-1]), dict(mode='winPoly', color='#C9A45E', pts=E(0.035) + E(0.057)[::-1]), dict(mode='winPoly', color='#1D1B5C', pts=E(0.057) + E(0.100)[::-1]), dict(mode='winPoly', color='#C9A45E', pts=[[0.87, 0.100], [0.30, 0.100], [0.03, 0.190], [0.03, 0.245], [0.16, 0.405], [0.55, 0.155], [0.87, 0.145]]), T('#1D1B5C', text='SINGAPORE AIRLINES', weight=600, ls=0.05, w=0.313, cx=0.713, fixed=True)], dict(stab='#1D1B5C')),
 (['ETD'], 'Etihad Airways', 'etihad-1', '#C8A869', [T('#8F6B2F', text='ETIHAD', weight=700, ls=0.05)], {}),
 (['SVA'], 'Saudia', 'saudia-1', '#FFFFFF', [LN('#0C8B4F', 0.62, 0.02), T('#0C8B4F', text='SAUDIA', weight=700, ls=0.05, w=0.14)], {}),
 (['VIR'], 'Virgin Atlantic', 'virgin-atlantic-1', '#DF0A15', [dict(mode='upper', color='#DF0A15', pts=[[0, 0.62], [0.5, 0.6], [1, 0.5]]), T('#FFFFFF', text='virgin atlantic', weight=700, w=0.2)], dict(engine='#DF0A15')),
 (['FDX'], 'FedEx', 'fedex-1', '#FFFFFF', [LN('#4D148C', 0.62, 0.025), LN('#FF6200', 0.62, 0.012, 0.03), T('#4D148C', text='FedEx', weight=800, w=0.12)], {}),
 (['UPS'], 'UPS', 'ups-1', '#351C15', [LN('#351C15', 0.66, 0.02), T('#351C15', text='UPS', weight=800, w=0.07, cx=0.3)], {}),
 (['BCS', 'DHK', 'DHX', 'BOX', 'GEC'], 'DHL', 'dhl-1', '#FFCC00', [dict(mode='fill', color='#FFCC00'), dict(mode='lower', color='#D40511', pts=[[0, 0.78], [0.3, 0.82], [0.7, 0.82], [1, 0.76]]), T('#D40511', text='DHL', weight=900, italic=True, w=0.13, cx=0.3)], dict(engine='#F2F2F2', stab='#FFCC00')),
 (['HVN'], 'Vietnam Airlines', 'vietnam-airlines-1', '#12508C', [T('#12508C', text='Vietnam Airlines', weight=700, w=0.24, cx=0.6)], dict(stab='#12508C')),
 (['TAR'], 'Tunisair', 'tunisair-1', '#D2232A', [LN('#D2232A', 0.7, 0.02), T('#D2232A', text='TUNISAIR', weight=800, ls=0.04, w=0.16)], dict(stab='#D2232A')),
 (['CSN'], 'China Southern', 'china-southern-1', '#1C4F9C', [dict(mode='lower', color='#C9D3E0', pts=[[0, 0.72], [0.3, 0.8], [0.7, 0.8], [1, 0.74]]), T('#1C4F9C', text='China Southern', weight=700, w=0.22)], dict(stab='#1C4F9C')),
 (['THA'], 'Thai Airways', 'thai-airways-1', '#5B2C83', [dict(mode='lower', color='#5B2C83', pts=[[0, 0.72], [0.3, 0.8], [0.7, 0.8], [1, 0.74]]), T('#5B2C83', text='THAI', weight=800, ls=0.1, w=0.1, cx=0.3)], dict(stab='#5B2C83')),
 (['AJA', 'TKJ'], 'AJet', 'ajet-1', '#D2232A', [T('#D2232A', text='AJet', weight=800, w=0.1, cx=0.3)], dict(engine='#D2232A', stab='#D2232A')),
 (['ABY'], 'Air Arabia', 'air-arabia-1', '#C8102E', [T('#C8102E', text='Air Arabia', weight=700, w=0.2)], dict(stab='#C8102E')),
 (['KZR'], 'Air Astana', 'air-astana-1', '#10265E', [T('#10265E', text='AIR ASTANA', weight=700, ls=0.04, w=0.2)], dict(stab='#10265E')),
 (['AEA'], 'Air Europa', 'air-europa-1', '#0A5BA8', [T('#0A5BA8', text='Air Europa', weight=700, w=0.2)], dict(stab='#0A5BA8')),
 (['KAC'], 'Kuwait Airways', 'kuwait-airways-1', '#12306B', [T('#12306B', text='KUWAIT AIRWAYS', weight=700, ls=0.03, w=0.24)], dict(stab='#12306B')),
]
W.append((['PGT'], 'Pegasus', 'pegasus-1', '#F7A71B', [dict(mode='lower', color='#B7BCC3', pts=[[0, 0.72], [0.3, 0.8], [0.7, 0.8], [1, 0.74]]), T('#E5112A', text='flypgs.com', weight=900, italic=True, w=0.3, cx=0.34)], dict(stab='#F7A71B')))
# Lufthansa Cargo: Lufthansa fin and livery, wordmark 'Lufthansa Cargo'
import copy
gec = copy.deepcopy(liv['liveries']['DLH'])
for z in gec['zones']:
    if z['mode'] == 'text': z['text'] = 'Lufthansa Cargo'; z['w'] = 0.27; z['cx'] = 0.33
gec['status'] = 'draft-wave1'
idx['airlines']['GEC'] = dict(idx['airlines']['DLH']); liv['liveries']['GEC'] = gec
for codes, name, file, color, zones, extra in W:
    for c in codes:
        if c == 'GEC': continue          # Lufthansa Cargo: own livery, not DHL
        idx['airlines'][c] = dict(name=name, file=file + '.svg', color=color, variants=1)
        liv['liveries'][c] = dict(status='draft-wave1', zones=zones, **extra)
# body upgrades for big airlines (text-only so far)
for k in ('AA', 'AAL'):                           # polished-metal look: light grey body
    liv['liveries'][k] = dict(status='draft-wave4', zones=[dict(mode='fill', color='#C4C8CD'), T('#1F2A44', text='American', weight=700, w=0.2)])
for k in ('QR', 'QTR'):
    liv['liveries'][k] = dict(status='draft-wave4', zones=[dict(mode='lower', color='#B9BCC2', pts=[[0, 0.72], [0.3, 0.8], [0.7, 0.8], [1, 0.74]]), T('#5C0632', text='QATAR AIRWAYS', weight=700, ls=0.03, w=0.24)])
for k in ('TK', 'THY'):
    liv['liveries'][k]['engine'] = '#C8102E'
# Lufthansa City Airlines flies in the Lufthansa livery
idx['airlines']['CIT'] = dict(idx['airlines']['DLH']); liv['liveries']['CIT'] = liv['liveries']['DLH']
idxP.write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
livP.write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
print(len(idx['airlines']), 'tail codes,', len(liv['liveries']), 'liveries')
