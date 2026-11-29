#!/usr/bin/env python3
"""Livery wave 5: remaining Frankfurt airlines. Own tail artwork (tailBatch9.py) + fuselage zones from published livery descriptions.
usage: python3 tools/addWave5.py [dir=admin/aircraft/tails]   (run after addWave1.py)"""
import json, sys
from pathlib import Path
D = Path(sys.argv[1] if len(sys.argv) > 1 else 'admin/aircraft/tails')
idxP, livP = D / 'index.json', D / 'liveries.json'
idx, liv = json.loads(idxP.read_text()), json.loads(livP.read_text())
T = lambda c, **k: {**dict(mode='text', color=c, cx=0.68, w=0.2), **k}
LN = lambda c, y, w=0.02, o=0.0: dict(mode='line', color=c, pts=[[0, y], [0.5, y + 0.02], [1, y]], w=w, off=o)
LOW = lambda c, a=0.72, b=0.8: dict(mode='lower', color=c, pts=[[0, a], [0.3, b], [0.7, b], [1, a + 0.02]])
BEL = lambda c, v=0.8: dict(mode='belly', color=c, v=v)
W = [
 (['CTN'], 'Croatia Airlines', 'croatia-1', '#FFFFFF', [T('#0C2D6B', text='Croatia Airlines', weight=700, w=0.3, cx=0.64)], dict(stab='#FFFFFF')),
 (['MSR'], 'EgyptAir', 'egyptair-1', '#14377D', [dict(mode='winPoly', color='#14377D', pts=[[0.7, 0.05], [0.3, 0.05], [0.03, 0.0], [0.03, 0.2], [0.3, 0.12], [0.7, 0.08]]), T('#14377D', text='EGYPTAIR', weight=700, ls=0.06, w=0.2, cx=0.66)], dict(stab='#14377D')),
 (['ICE'], 'Icelandair', 'icelandair-1', '#0B1B3D', [T('#0B1B3D', text='ICELANDAIR', weight=700, ls=0.04, w=0.3, cx=0.62)], dict(engine='#0B1B3D', stab='#0B1B3D')),
 (['ASL'], 'Air Serbia', 'air-serbia-1', '#1B3F8F', [BEL('#1B3F8F', 0.84), T('#1B3F8F', text='Air Serbia', weight=700, w=0.2)], dict(stab='#1B3F8F')),
 (['GFA'], 'Gulf Air', 'gulf-air-1', '#FFFFFF', [T('#1F2A5C', text='GULF AIR', weight=800, ls=0.03, w=0.28, cx=0.71, fixed=True), T('#B58A3E', text='طيران الخليج', weight=700, w=0.12, cx=0.5, fixed=True)], dict(engine='#B58A3E')),
 (['MEA'], 'MEA', 'mea-1', '#FFFFFF', [dict(mode='upper', color='#1B3F8F', pts=[[0, 0.3], [0.3, 0.2], [0.5, 0.0], [1, 0.0]]), T('#1B3F8F', text='Middle East Airlines', weight=700, w=0.28, cx=0.62)], dict(stab='#FFFFFF')),
 (['OMA'], 'Oman Air', 'oman-air-1', '#0F6B73', [LN('#CBA24B', 0.64, 0.018), T('#0F6B73', text='OMAN AIR', weight=700, ls=0.05, w=0.18, cx=0.66)], dict(stab='#0F6B73')),
 (['RJA'], 'Royal Jordanian', 'royal-jordanian-1', '#3A3D42', [LOW('#4B4F55', 0.66, 0.72), LN('#B3262E', 0.6, 0.012), LN('#D8B35A', 0.6, 0.008, 0.02), T('#3A3D42', text='ROYAL JORDANIAN', weight=700, ls=0.03, w=0.28, cx=0.62)], dict(stab='#3A3D42')),
 (['AAR'], 'Asiana Airlines', 'asiana-1', '#B8A99A', [dict(mode='lower', color='#B9AB9B', pts=[[0, 0.45], [0.2, 0.55], [0.4, 0.75], [0.55, 1.0], [1, 1.0]]), dict(mode='lower', color='#D8344A', pts=[[0, 0.62], [0.2, 0.72], [0.35, 0.86], [0.45, 1.0], [1, 1.0]]), dict(mode='lower', color='#43408F', pts=[[0, 0.82], [0.15, 0.9], [0.3, 1.0], [1, 1.0]]), T('#4A4A4A', text='ASIANA AIRLINES', weight=600, w=0.19, cx=0.76)], dict(stab='#43408F')),
 (['CAL'], 'China Airlines', 'china-airlines-1', '#D5D0EC', [dict(mode='lower', color='#1A3FA0', pts=[[0, 0.72], [0.3, 0.74], [0.5, 0.6], [0.7, 0.56], [1, 0.55]]), T('#1A3A8A', text='CHINA AIRLINES', weight=700, ls=0.02, w=0.19, cx=0.66)], dict(stab='#D5D0EC')),
 (['LAN', 'TAM', 'LPE', 'LAP'], 'LATAM', 'latam-1', '#2B0E8C', [dict(mode='lower', color='#2B0E8C', pts=[[0, 0.5], [0.15, 0.62], [0.3, 0.85], [0.38, 1.0], [1, 1.0]]), T('#2B0E8C', text='LATAM', weight=800, ls=0.04, w=0.2, cx=0.75)], dict(stab='#2B0E8C')),
 (['ALK'], 'SriLankan Airlines', 'srilankan-1', '#1B2D6B', [BEL('#2A5CA8', 0.82), T('#1B2D6B', text='SriLankan', weight=700, w=0.2, cx=0.64)], dict(stab='#1B2D6B')),
 (['LZB'], 'Bulgaria Air', 'bulgaria-air-1', '#FFFFFF', [T('#12306B', text='BULGARIA AIR', weight=700, ls=0.03, w=0.24)], {}),
 (['DAH'], 'Air Algérie', 'air-algerie-1', '#FFFFFF', [T('#D21034', text='AIR ALGÉRIE', weight=700, ls=0.03, w=0.22)], {}),
 (['CCE', 'MSC'], 'Air Cairo', 'air-cairo-1', '#F4C20D', [T('#1B3F8F', text='air cairo', weight=700, w=0.18)], {}),
 (['ROT'], 'TAROM', 'tarom-1', '#1B3F8F', [T('#1B3F8F', text='TAROM', weight=800, ls=0.06, w=0.14)], dict(stab='#1B3F8F')),
 (['UZB'], 'Uzbekistan Airways', 'uzbekistan-1', '#1B4F9C', [T('#1B4F9C', text='UZBEKISTAN AIRWAYS', weight=700, ls=0.02, w=0.3, cx=0.62)], dict(stab='#1B4F9C')),
 (['TUA'], 'Turkmenistan Airlines', 'turkmenistan-1', '#0F5B46', [T('#0F5B46', text='TURKMENISTAN', weight=700, ls=0.03, w=0.24)], dict(stab='#0F5B46')),
 (['SQP'], 'SkyUp', 'skyup-1', '#F4C20D', [T('#1B3F8F', text='SkyUp', weight=800, w=0.12)], {}),
 (['SEH'], 'SKY express', 'sky-express-1', '#F36F21', [T('#1B3F8F', text='SKY express', weight=700, w=0.18)], {}),
 (['RZO'], 'SATA Azores Airlines', 'sata-1', '#1B3F8F', [T('#1B3F8F', text='AZORES AIRLINES', weight=700, ls=0.03, w=0.26)], {}),
 (['NIA'], 'Nile Air', 'nile-air-1', '#12508C', [T('#12508C', text='NILE AIR', weight=700, ls=0.05, w=0.16)], {}),
 (['FHY'], 'Freebird Airlines', 'freebird-1', '#E5112A', [T('#E5112A', text='FREEBIRD', weight=700, ls=0.05, w=0.16)], {}),
 (['CAI', 'CND'], 'Corendon', 'corendon-1', '#D81E28', [T('#D81E28', text='CORENDON', weight=700, ls=0.04, w=0.2)], {}),
 (['MGL'], 'MIAT Mongolian', 'miat-1', '#12508C', [T('#12508C', text='MIAT', weight=800, ls=0.1, w=0.1, cx=0.62)], {}),
 (['ANK', 'TAH'], 'Air Anka', 'plain-navy-1', '#12306B', [T('#12306B', text='AIR ANKA', weight=700, ls=0.05, w=0.16)], {}),
 (['NMA'], 'Nesma Airlines', 'plain-teal-1', '#0F7A8A', [T('#0F7A8A', text='NESMA', weight=700, ls=0.06, w=0.14)], {}),
 (['TRY'], 'Trinity Airways', 'plain-navy-1', '#12306B', [T('#12306B', text='TRINITY', weight=700, ls=0.06, w=0.14)], {}),
 (['SEA'], 'Star East', 'plain-red-1', '#C8102E', [T('#C8102E', text='STAR EAST', weight=700, ls=0.05, w=0.17)], {}),
 (['LEV', 'NGN'], 'LEAV Aviation', 'plain-teal-1', '#0F7A8A', [T('#0F7A8A', text='LEAV', weight=800, ls=0.1, w=0.1)], {}),
 (['AMN', 'MNE'], 'Air Montenegro', 'plain-red-1', '#C8102E', [T('#C8102E', text='AIR MONTENEGRO', weight=700, ls=0.03, w=0.26)], {}),
]
for codes, name, file, color, zones, extra in W:
    for c in codes:
        idx['airlines'][c] = dict(name=name, file=file + '.svg', color=color, variants=1)
        liv['liveries'][c] = dict(status='draft-wave5', zones=zones, **extra)
idxP.write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
livP.write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
print(len(idx['airlines']), 'tail codes,', len(liv['liveries']), 'liveries')
