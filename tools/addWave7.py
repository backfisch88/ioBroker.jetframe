#!/usr/bin/env python3
"""Livery wave 7: fuselage/tail corrections after comparing side-view references (own zones, no copied artwork).
usage: python3 tools/addWave7.py [dir=admin/aircraft/tails]   (run after addWave1.py and addWave5.py)"""
import json, sys
from pathlib import Path
D = Path(sys.argv[1] if len(sys.argv) > 1 else 'admin/aircraft/tails')
idxP, livP = D / 'index.json', D / 'liveries.json'
idx, liv = json.loads(idxP.read_text()), json.loads(livP.read_text())
T = lambda c, **k: {**dict(mode='text', color=c, cx=0.68, w=0.2), **k}
LN = lambda c, y, w=0.02, o=0.0: dict(mode='line', color=c, pts=[[0, y], [0.5, y + 0.02], [1, y]], w=w, off=o)
LOW = lambda c, pts: dict(mode='lower', color=c, pts=pts)
UP = lambda c, pts: dict(mode='upper', color=c, pts=pts)
FILL = lambda c: dict(mode='fill', color=c)
WP = lambda c, top, bot: dict(mode='winPoly', color=c, pts=top + bot)
# code(s) -> (zones, extras, tail file or None, tail colour or None)
N = None
W = [
 (['AEE'], [LOW('#1C2F8E', [[0, .42], [.14, .5], [.26, .72], [.38, 1], [1, 1]]), T('#1C2F8E', text='AEGEAN', weight=700, ls=.06, w=.2, cx=.74)], dict(engine='#1C2F8E', stab='#1C2F8E')),
 (['CCA'], [LN('#1F4A9C', .53, .028), LN('#9AA3AD', .6, .008), T('#12203F', text='AIR CHINA', weight=900, italic=True, w=.17, cx=.78)], {}),
 (['ANA'], [WP('#12308F', [[.95, .10], [.5, .08], [.2, .04], [.03, 0]], [[.03, .2], [.2, .17], [.5, .17], [.95, .17]]), T('#12308F', text='ANA', weight=900, italic=True, w=.06, cx=.87, fixed=True), T('#12308F', text='Inspiration of JAPAN', weight=500, w=.14, cx=.68, fixed=True)], {}),
 (['BEL'], [LOW('#14224D', [[0, 0], [.1, 0], [.15, 1], [1, 1]]), T('#14224D', text='brussels', weight=800, w=.15, cx=.76)], dict(stab='#14224D')),
 (['CPA'], [LOW('#DCE9EC', [[0, .62], [.5, .66], [1, .6]]), T('#17706E', text='CATHAY PACIFIC', weight=500, ls=.04, w=.26, cx=.76)], {}),
 (['CES'], [T('#1F3C88', text='CHINA EASTERN', weight=700, w=.17, cx=.66)], {}),
 (['ETH'], [T('#D4262C', text='Ethiopian', weight=700, w=.26, cx=.75)], {}),
 (['FIN'], [T('#10246B', text='FINNAIR', weight=900, italic=True, ls=.05, w=.34, cx=.68)], {}),
 (['JAL'], [T('#1A1A1A', text='JAPAN AIRLINES', weight=800, italic=True, w=.3, cx=.68)], {}),
 (['KQA'], [LOW('#2E9B4F', [[0, .1], [.1, .35], [.2, .75], [.26, 1], [1, 1]]), LOW('#D8232A', [[0, .25], [.09, .5], [.17, .85], [.22, 1], [1, 1]]), T('#D8232A', text='Kenya Airways', weight=800, italic=True, w=.22, cx=.74)], dict(engine='#D8232A')),
 (['LOT'], [T('#12296B', text='LOT', weight=900, italic=True, w=.1, cx=.82, fixed=True), T('#12296B', text='POLISH AIRLINES', weight=600, w=.13, cx=.67, fixed=True)], {}),
 (['QFA'], [LOW('#D32B2E', [[0, 0], [.06, .3], [.11, .7], [.15, 1], [1, 1]]), T('#3B3B3B', text='QANTAS', weight=800, ls=.08, w=.19, cx=.78), T('#777777', text='Spirit of Australia', weight=400, w=.11, cx=.62)], {}),
 (['RAM'], [LOW('#B2203A', [[0, .3], [.12, .34], [.3, .55], [.42, 1], [1, 1]]), T('#C42B3B', text='Royal Air Maroc', weight=800, italic=True, w=.23, cx=.76)], {}),
 (['SWR'], [T('#E3342F', text='SWISS', weight=900, ls=.04, w=.13, cx=.76)], {}),
 (['THY', 'TK'], [T('#1B3A8A', text='TURKISH AIRLINES', weight=800, ls=.02, w=.32, cx=.67)], dict(engine=N)),
 (['ETD'], [FILL('#E9E2D0'), LOW('#B58A3E', [[0, .3], [.1, .55], [.2, 1], [1, 1]]), T('#B28A3E', text='ETIHAD', weight=700, ls=.06, w=.2, cx=.7)], {}),
 (['HVN'], [FILL('#0F6FA3'), LOW('#EADFB8', [[0, .6], [.5, .64], [1, .6]]), T('#FFFFFF', text='Vietnam Airlines', weight=600, w=.22, cx=.72)], dict(engine='#0F6FA3', stab='#0F6FA3')),
 (['ABY'], [T('#D9242C', text='AirArabia', weight=800, w=.22, cx=.76)], dict(stab='#FFFFFF', engine=N)),
 (['KZR'], [T('#1B3A8C', text='air astana', weight=600, w=.14, cx=.74)], {}),
 (['AEA'], [T('#2B8BDC', text='AirEuropa', weight=800, w=.26, cx=.8)], dict(stab='#2E90E0')),
 (['KAC'], [LOW('#12306B', [[0, .4], [.1, .52], [.2, .8], [.28, 1], [1, 1]]), T('#12306B', text='KUWAIT', weight=800, ls=.04, w=.15, cx=.75)], dict(engine='#1B4F9C', stab='#FFFFFF')),
 (['CTN'], [T('#1B4F9C', text='CROATIA AIRLINES', weight=700, w=.3, cx=.7)], dict(stab='#FFFFFF')),
 (['ICE'], [T('#12296B', text='ICELANDAIR', weight=800, italic=True, w=.2, cx=.76)], dict(engine=N, stab='#FFFFFF')),
 (['LZB'], [T('#7A7F86', text='Bulgaria Air', weight=700, italic=True, w=.22, cx=.76)], dict(stab='#FFFFFF')),
 (['DAH'], [WP('#D21034', [[.4, .07], [.03, -.02]], [[.03, .2], [.4, .13]]), T('#D21034', text='AIR ALGÉRIE', weight=800, w=.22, cx=.74)], dict(stab='#FFFFFF')),
 (['ROT'], [LOW('#142C5E', [[0, 0], [.1, .1], [.25, .4], [.4, .6], [.5, 1], [1, 1]]), T('#142C5E', text='TAROM', weight=900, italic=True, w=.14, cx=.8)], dict(stab='#142C5E')),
 (['UZB'], [UP('#52B8EA', [[0, .3], [1, .3]]), LOW('#2E9B3E', [[0, .64], [.5, .68], [1, .62]]), T('#12296B', text='UZBEKISTAN', weight=800, italic=True, w=.2, cx=.8, below=True)], dict(engine='#52B8EA', stab='#52B8EA')),
 (['TUA'], [T('#0F7A3C', text='Turkmenistan', weight=700, w=.15, cx=.78)], dict(engine='#0F7A3C', stab='#0F7A3C')),
 (['SQP'], [T('#1A1A1A', text='SkyUp', weight=800, italic=True, w=.12, cx=.78)], dict(engine='#F26B21', stab='#F26B21')),
 (['SEH'], [T('#2438B8', text='SKY express', weight=800, w=.15, cx=.8)], dict(engine='#2438B8')),
 (['RZO'], [T('#142C5E', text='azores AIRLINES', weight=600, w=.16, cx=.74)], dict(stab='#142C5E')),
 (['FHY', 'FHM'], [T('#1C3C94', text='FREEBIRD', weight=800, w=.17, cx=.8)], dict(stab='#F9C80E')),
 (['CAI', 'CND'], [T('#D81E28', text='corendon', weight=800, w=.12, cx=.84)], dict(stab='#FFFFFF')),
 (['MGL'], [T('#1F3C94', text='MIAT', weight=900, w=.1, cx=.72), T('#1F3C94', text='MONGOLIAN AIRLINES', weight=500, w=.2, cx=.55)], dict(stab='#1F3C94')),
 (['AFR'], [T('#0B2A66', text='AIRFRANCE', weight=800, ls=.03, w=.2, cx=.72)], {}),
 (['EDW'], [UP('#E3262F', [[0, 0], [.55, 0], [.6, .5], [.8, .7], [1, 1]]), T('#FFFFFF', text='edelweiss', weight=900, w=.27, cx=.76)], {}),
 (['ELY'], [WP('#1B52B8', [[.95, .10], [.6, .06], [.4, .14], [.2, .10], [.03, 0]], [[.03, .2], [.2, .3], [.4, .4], [.6, .22], [.95, .16]]), T('#1B52B8', text='EL AL', weight=800, italic=True, w=.12, cx=.82)], {}),
 (['VLG'], [T('#5A5F66', text='vueling.com', weight=800, w=.24, cx=.72)], dict(engine='#FFD21E')),
 (['TRA', 'TVF'], [T('#00A859', text='transavia', weight=800, w=.36, cx=.62)], dict(engine='#00A859')),
 (['MEA'], [LN('#C8102E', .47, .01), LN('#2E8B3E', .49, .007), T('#C8102E', text='MEA', weight=800, w=.1, cx=.8, below=True)], dict(stab='#FFFFFF')),
 (['OMA'], [LOW('#0E6E7E', [[0, .5], [.2, .6], [.4, .8], [.55, 1], [1, 1]]), LN('#C9A24B', .64, .012), T('#8F99A3', text='OMAN AIR', weight=800, italic=True, w=.17, cx=.74)], dict(stab='#0F6B73')),
 (['RJA'], [FILL('#3F4448'), LOW('#D8D2C2', [[0, .58], [.4, .62], [.7, .62], [1, .56]]), T('#F2EBD6', text='ROYAL JORDANIAN', weight=600, ls=.03, w=.28, cx=.74)], dict(stab='#3B4044', engine='#3F4448')),
 (['ALK'], [T('#1673BE', text='SriLankan', weight=600, w=.25, cx=.72)], dict(engine=N, stab='#FFFFFF')),
 (['CAL'], [LOW('#2F63C4', [[0, 1], [.74, 1], [.8, .78], [.9, .7], [1, .66]]), T('#1A3A8A', text='CHINA AIRLINES', weight=700, w=.2, cx=.68)], dict(stab='#D5D0EC')),
 (['MSR'], [LOW('#1E6FC8', [[0, 1], [.62, 1], [.7, .65], [.85, .55], [.95, .62], [1, .9]]), T('#14377D', text='EGYPTAIR', weight=900, italic=True, w=.2, cx=.6)], dict(stab='#14377D')),
 (['ASL'], [T('#14377D', text='AirSERBIA', weight=800, italic=True, w=.24, cx=.72)], dict(engine='#D5232F', stab='#122A66')),
 (['AAR'], [dict(mode='lower', color='#B9AB9B', pts=[[0, .45], [.2, .55], [.4, .75], [.55, 1], [1, 1]]), dict(mode='lower', color='#D8344A', pts=[[0, .62], [.2, .72], [.35, .86], [.45, 1], [1, 1]]), dict(mode='lower', color='#43408F', pts=[[0, .82], [.15, .9], [.3, 1], [1, 1]]), T('#5A5F66', text='ASIANA AIRLINES', weight=700, w=.19, cx=.82)], dict(stab='#43408F')),
]
TAILS = {'ABY': 'air-arabia-1', 'KAC': 'kuwait-airways-1', 'CTN': 'croatia-1', 'ICE': 'icelandair-1', 'MEA': 'mea-1', 'RJA': 'royal-jordanian-1', 'ALK': 'srilankan-1', 'LZB': 'bulgaria-air-1', 'DAH': 'air-algerie-1', 'ROT': 'tarom-1', 'UZB': 'uzbekistan-1', 'TUA': 'turkmenistan-1', 'SQP': 'skyup-1', 'SEH': 'sky-express-1', 'RZO': 'sata-1', 'FHY': 'freebird-1', 'FHM': 'freebird-1', 'MSC': 'air-cairo-1', 'CAI': 'corendon-1', 'CND': 'corendon-1', 'MGL': 'miat-1', 'MSR': 'egyptair-1', 'ASL': 'air-serbia-1', 'HVN': 'vietnam-airlines-1', 'AEA': 'air-europa-1'}
TCOL = {'HVN': '#0F6FA3', 'AEA': '#2E90E0', 'KAC': '#FFFFFF', 'CTN': '#FFFFFF', 'ICE': '#FFFFFF', 'ALK': '#FFFFFF', 'ABY': '#FFFFFF', 'LZB': '#FFFFFF', 'DAH': '#FFFFFF', 'ROT': '#142C5E', 'UZB': '#52B8EA', 'TUA': '#0F7A3C', 'SQP': '#F26B21', 'SEH': '#FFFFFF', 'FHY': '#F9C80E', 'FHM': '#F9C80E', 'CAI': '#FFFFFF', 'CND': '#FFFFFF', 'MGL': '#1F3C94', 'MSR': '#14377D', 'ASL': '#122A66', 'RJA': '#3B4044', 'MEA': '#FFFFFF', 'RZO': '#142C5E'}
n = 0
for codes, zones, extra in W:
    for c in codes:
        base = liv['liveries'].get(c, {})
        for k in ('engine', 'stab'): base.pop(k, None)
        base.update(status='draft-wave7', zones=zones)
        for k, v in extra.items():
            if v is None: base.pop(k, None)
            else: base[k] = v
        liv['liveries'][c] = base; n += 1
        if c in TAILS:
            a = idx['airlines'].get(c, dict(name=c, variants=1)); a['file'] = TAILS[c] + '.svg'; a['color'] = TCOL.get(c, a.get('color', '#FFFFFF')); idx['airlines'][c] = a
idxP.write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
livP.write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
print(n, 'liveries updated;', len(idx['airlines']), 'tail codes')
