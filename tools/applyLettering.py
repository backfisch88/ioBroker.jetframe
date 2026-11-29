#!/usr/bin/env python3
"""Airline lettering on the fuselage: appends a 'text' zone to every airline in admin/aircraft/tails/index.json (liveries.json).
Position: centred at cx (0 = tail .. 1 = nose) on the window row, baseline above the windows; width w as a fraction of the fuselage length.
Font does not have to match, the colour should. Run after applySignatures.py; safe to run again (old text zones are replaced)."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
path = root / 'admin/aircraft/tails/liveries.json'
data = json.loads(path.read_text())
L = data['liveries']
IDX = json.loads((root / 'admin/aircraft/tails/index.json').read_text())['airlines']

# ICAO -> (text, colour, options)  options: w (width), cx, weight, italic, ls
T = {
 'DLH': ('Lufthansa', '#05164D', {'w': .17, 'cx': .66, 'ov': {      # per type (ov): cap = capital height px @2172 wide, dy = baseline vs. the window row px; front/anchor = first window behind L1
        'B748': {'cap': 44, 'dy': -15},       # between the upper-deck and main-deck window rows
        'A388': {'cap': 50, 'dy': 60}}}),     # A388: the measured row is the upper deck, text sits in the gap below it
 'CFG': ('Condor', '#222222', {'w': .13, 'cx': .66}),
 'KLM': ('KLM', '#009FD9', {'w': .09, 'cx': .68, 'weight': 800}),
 'EWG': ('eurowings', '#A5246F', {'w': .16, 'cx': .66}),
 'EZY': ('easyJet', '#FF6600', {'w': .16, 'cx': .52, 'weight': 800, 'fixed': True}),
 'RYR': ('RYANAIR', '#16389C', {'w': .17, 'ls': .03, 'cx': .66}),
 'WZZ': ('WIZZ', '#C71C79', {'w': .10, 'cx': .66, 'weight': 800}),
 'BAW': ('BRITISH AIRWAYS', '#172C4C', {'w': .25, 'cx': .64, 'ls': .02}),
 'AUA': ('Austrian', '#D71920', {'w': .15, 'cx': .66}),
 'ITY': ('ITA AIRWAYS', '#FFFFFF', {'w': .20, 'cx': .64, 'ls': .04}),
 'SXS': ('SunExpress', '#123A86', {'w': .18, 'cx': .66}),
 'PGT': ('PEGASUS', '#D71920', {'w': .14, 'cx': .66}),
 'EIN': ('Aer Lingus', '#006E69', {'w': .17, 'cx': .66}),
 'ACA': ('AIR CANADA', '#111111', {'w': .20, 'cx': .66, 'ls': .03}),
 'UAL': ('UNITED', '#0056A8', {'w': .15, 'cx': .66, 'ls': .03}),
 'DAL': ('DELTA', '#143E68', {'w': .13, 'cx': .66, 'ls': .03}),
 'IBE': ('IBERIA', '#D51C2B', {'w': .15, 'cx': .66, 'ls': .03}),
 'TAP': ('TAP AIR PORTUGAL', '#00A859', {'w': .24, 'cx': .64, 'ls': .02}),
 'BTI': ('airBaltic', '#5A9E1C', {'w': .16, 'cx': .66}),
 'ETD': ('ETIHAD', '#A67C2C', {'w': .16, 'cx': .66, 'ls': .06}),
 'SIA': ('SINGAPORE AIRLINES', '#1C2A5C', {'w': .26, 'cx': .64, 'ls': .02}),
 'AIC': ('AIR INDIA', '#C42B35', {'w': .18, 'cx': .66, 'ls': .03}),
 'SAS': ('SAS', '#1D3599', {'w': .08, 'cx': .68, 'weight': 800}),
 'TUI': ('TUI', '#0A2E6E', {'w': .08, 'cx': .68, 'weight': 800}),
 'OCN': ('DISCOVER', '#08294E', {'w': .16, 'cx': .66, 'ls': .06}),
 'AFR': ('AIR FRANCE', '#002157', {'w': .20, 'cx': .66, 'ls': .03}),
 'QTR': ('QATAR AIRWAYS', '#751A47', {'w': .22, 'cx': .65, 'ls': .03}),
 'THY': ('TURKISH AIRLINES', '#183D63', {'w': .24, 'cx': .64, 'ls': .02}),
 'SWR': ('SWISS', '#D71920', {'w': .12, 'cx': .67, 'ls': .04}),
 'FIN': ('FINNAIR', '#0B1560', {'w': .15, 'cx': .66, 'ls': .04}),
 'LOT': ('LOT POLISH AIRLINES', '#0F2C6B', {'w': .26, 'cx': .64, 'ls': .02}),
 'QFA': ('QANTAS', '#E40000', {'w': .15, 'cx': .66, 'ls': .04}),
 'ANA': ('ANA', '#223F9A', {'w': .08, 'cx': .68, 'weight': 800}),
 'JAL': ('JAPAN AIRLINES', '#3A3A3A', {'w': .22, 'cx': .65, 'ls': .02}),
 'CPA': ('CATHAY PACIFIC', '#005D63', {'w': .22, 'cx': .65, 'ls': .03}),
 'VLG': ('vueling', '#4A4A4A', {'w': .13, 'cx': .66}),
 'AAL': ('American', '#2F3E4E', {'w': .15, 'cx': .66}),
 'NOZ': ('norwegian', '#D81939', {'w': .17, 'cx': .66}),
 'UAE': ('Emirates', '#B69B63', {'w': .17, 'cx': .66, 'italic': True}),
 'IBS': ('IBERIA', '#D7192D', {'w': .15, 'cx': .66, 'ls': .03}),
}
SKIP = {'ANA_special'}   # nothing yet

def lum(h):
    h = h.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4)); return (.299 * r + .587 * g + .114 * b) / 255
def darken(h, k):
    h = h.lstrip('#'); return '#%02X%02X%02X' % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))
def zone(text, color, o):
    z = {'mode': 'text', 'text': text, 'color': color, 'cx': round(o.get('cx', .65) + .03, 3), 'w': o.get('w', round(min(.26, max(.07, .0185 * len(text))), 3))}
    for k in ('weight', 'italic', 'ls', 'off', 'fixed', 'ov'):
        if k in o: z[k] = o[k]
    return z
def strip(zs): return [z for z in zs if z.get('mode') != 'text']

n = 0
for code, a in IDX.items():
    if code in ('ITY',) and code not in T: continue
    if code in T: text, color, o = T[code]
    else:
        name = a.get('name', code)
        text = name.upper() if len(name) <= 5 else name
        c = a.get('color', '#FFFFFF')
        color = '#1F2A44' if lum(c) > .88 else (darken(c, .55) if lum(c) > .6 else c)
        o = {}
    z = zone(text, color, o)
    e = L.setdefault(code, {'status': 'draft-text', 'zones': []})
    if 'zones' in e or 'variants' not in e: e['zones'] = strip(e.get('zones', [])) + [z]
    for v in (e.get('variants') or {}).values(): v['zones'] = strip(v.get('zones', [])) + [z]
    for t in (e.get('types') or {}).values(): t['zones'] = strip(t.get('zones', [])) + [z]
    n += 1
path.write_text(json.dumps(data, separators=(',', ':')) + '\n')
print('lettering for', n, 'airline codes')
