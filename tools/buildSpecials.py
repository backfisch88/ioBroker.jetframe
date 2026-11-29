#!/usr/bin/env python3
"""Special liveries (selection v1, phase A): registration -> design, written to the 'specials' key of admin/aircraft/tails/liveries.json.
Everything is schematic (colour areas only, no text on the fuselage, no characters). 'confirmed': false = preview only (frame.html ?special=preview) until the design is compared with a photo; a confirmed design shows by default.
Fuselage coordinates: x 0 = tail end .. 1 = nose, v 0 = top .. 1 = bottom of the fuselage band."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
path = root / 'admin/aircraft/tails/liveries.json'
data = json.loads(path.read_text())
designs, regs = {}, {}

def add(did, name, base, zones, registrations, **kw):
    d = {'name': name, 'base': base, 'confirmed': False, 'paint': {'zones': zones}}
    for k in ('engine', 'stab', 'tex'):
        if k in kw: d['paint'][k] = kw.pop(k)
    d.update(kw)
    designs[did] = d
    for r in registrations: regs[r] = did

def line(color, pts, w, off=0.0, x=None, xf=None):
    z = {'mode': 'line', 'color': color, 'pts': pts, 'w': w, 'off': off}
    if x: z['x'] = x
    if xf: z['xf'] = xf
    return z
def band(color, top, bottom, x=None, xf=None, **kw):
    z = {'mode': 'band', 'color': color, 'top': top, 'bottom': bottom}
    if x: z['x'] = x
    if xf: z['xf'] = xf
    z.update(kw); return z
def lower(color, pts, **kw): z = {'mode': 'lower', 'color': color, 'pts': pts}; z.update(kw); return z
def upper(color, pts, **kw): z = {'mode': 'upper', 'color': color, 'pts': pts}; z.update(kw); return z
def fill(color, **kw): z = {'mode': 'fill', 'color': color}; z.update(kw); return z
def poly(color, pts, **kw): z = {'mode': 'poly', 'color': color, 'pts': pts}; z.update(kw); return z
def wedge(color, edge): return {'mode': 'tailCut', 'color': color, 'pts': edge}
def flat(v): return [[0, v], [1, v]]
BELLY = [[0, .58], [.1, .66], [.28, .72], [.72, .72], [.9, .66], [1, .78]]
def bellyOf(h): return [[x, round(v + (h - .72), 3)] for x, v in BELLY]

# ── Lufthansa 100 years: navy fuselage with a large white crane shape cut out
# one large white crane after the D-ABYN photo and the logo: long beak towards the nose, broad body/wing over the fuselage whose rear edge ends in feather tips, a tail 'leg' sweeping down and back
def chaikin(pts, it=1):                      # round the corners (closed polygon)
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            out += [[round(.8 * p[0] + .2 * q[0], 4), round(.8 * p[1] + .2 * q[1], 4)], [round(.2 * p[0] + .8 * q[0], 4), round(.2 * p[1] + .8 * q[1], 4)]]
        pts = out
    return pts
# Traced 1:1 from the D-AIMH side view (Herpa/Andrup illustration): the white areas form ONE crane - beak spike towards the nose,
# body and wing over the middle of the fuselage, the belly white as its leg - between a navy rear section and a navy front section.
# Pixel coordinates of the illustration -> xn = (x-128)/934, v = (y-348)/(bottom(x)-348)
def _bot(x): return float(__import__('numpy').interp(x, [360, 484, 600, 700, 830, 960, 1040], [447, 455, 466, 469, 460, 459, 449]))
def _n(p): return [round((p[0] - 128) / 934, 4), round((p[1] - 348) / (_bot(p[0]) - 348), 4)]
FRONT_IN = [[586,350],[615,372],[651,387],[681,395],[718,400],[766,399],[806,393],[817,388],[815,386],[776,388],[752,392],[748,390],[747,386],[749,383],
            [758,381],[776,381],[785,378],[835,372],[857,372],[892,367],[908,375],[952,371],[960,372],[962,375],[960,382],[956,384],[913,388],[866,396],
            [828,406],[787,422],[787,425],[814,432],[819,436],[819,442],[793,454],[767,458],[762,462],[762,470]]
front = [_n(p) for p in FRONT_IN] + [[_n([762, 470])[0], 1.14], [1.12, 1.14], [1.12, -.14], [_n([586, 350])[0], -.14]]
REAR_IN = [[385,350],[420,357],[450,371],[472,392],[484,423],[441,437],[399,445],[360,447]]
rear = [[-.08, -.14], [_n([385, 350])[0], -.14]] + [_n(p) for p in REAR_IN] + [[_n([360, 447])[0], 1.14], [-.08, 1.14]]
NAVY = '#0F1F5C'
add('LH_CENTENARY', 'Lufthansa 100 Jahre', 'DLH', [poly(NAVY, chaikin(rear, 1)), poly(NAVY, chaikin(front, 1))],
    ['D-ABPU', 'D-ABYN', 'D-AIMH', 'D-AIND', 'D-AING', 'D-AIXL', 'D-AIFA'])

# ── Condor Eintracht Frankfurt: broad black/white stripes, the special tail already exists as a Condor variant file
add('CFG_SGE', 'Condor Eintracht Frankfurt', 'CFG', [{'mode': 'stripes', 'color': '#151515', 'w': .33, 'nose': .28}], ['D-ASGE'], tailVariant='black', confirmed=True)   # confirmed against a photo (user, 2026-11-23)

# ── KLM Orange Pride: orange nose and front upper fuselage fading back into KLM blue
KLMC = [[0, .56], [.55, .5], [.85, .46], [1, .4]]
add('KLM_ORANGE_PRIDE', 'KLM Orange Pride', 'KLM', [
    upper('#009FD9', KLMC, grad=[[0, '#009FD9'], [.42, '#009FD9'], [.72, '#FF6A13'], [1, '#FF7F11']]),
    line('#174A7D', KLMC, .02, .012, x=[0, .6], xf=.8),
], ['PH-BVA'])

# ── Lufthansa retro
# D-ABYT (photos): ONE broad blue cheatline through the window row at constant height (no gold line), rising and narrowing at the tail, black nose tip.
# The fuselage profile of the 747 has the upper-deck hump, so v is derived from the B748 profile to keep the line level.
import json as _j, os as _o
_p = _j.load(open(_o.path.join(_o.path.dirname(__file__), '..', 'admin', 'aircraft', 'paintMasks', 'B748.json')))
def _prof(k, x):
    pts = _p[k]; return float(__import__('numpy').interp(x, [q[0] for q in pts], [q[1] for q in pts]))
def _v(xn, y): x = _p['xTail'] + xn * (_p['xNose'] - _p['xTail']); tp, bt = _prof('top', x), _prof('bottom', x); return round((y - tp) / (bt - tp), 4)
_wy = lambda xn: 443.4 - .00245 * (_p['xTail'] + xn * (_p['xNose'] - _p['xTail'])) + 1   # centre of the stripe = the window row (windows sit inside the stripe), dead straight
_xs = [round(i * .01, 2) for i in range(0, 98)]            # dense samples so the line stays straight in the picture
_lift = {}                                              # no kink: the stripe is completely straight
_top = [[x, _v(x, _wy(x) - 13 + _lift.get(x, 0))] for x in _xs]
_bot = [[x, _v(x, _wy(x) + 13 + _lift.get(x, 0))] for x in _xs]
import math as _m
_nose = [[round(.972 + .03 * ((.45 - v) / .45) ** 2, 4), v] for v in [.0, .1, .2, .3, .4, .45]] + [[.972, 1.0], [.972, 1.7], [1.2, 1.7], [1.2, .0]]   # black nose cone down to the chin, rounded towards the windscreen (as on D-ABYT)
add('LH_RETRO_747', 'Lufthansa 747 Retro', 'DLH', [
    {'mode': 'winBelow', 'color': '#AAB0B9', 'half': .06, 'off': .095, 'x': [.0, .97]},        # grey belly below the stripe (as on the photos)
    {'mode': 'winBand', 'color': '#2358AE', 'half': .06, 'off': .095, 'x': [.02, .968]},        # blue cheatline: straight, directly below the window row
    poly('#15171C', _nose),
], ['D-ABYT'], tail={'file': 'lufthansa-retro.svg', 'color': '#1D4E9F'})
add('LH_RETRO_PARABOLA', 'Lufthansa 1950er Parabel-Retro', 'DLH', [
    line('#1F3F7A', [[0, .26], [.15, .36], [.5, .43], [.85, .41], [1, .36]], .02, x=[.03, .97]),
    wedge('#1F3F7A', [[0, .1], [.5, .11], [1, .14]]),
], ['D-AISZ'])
add('AUA_RETRO', 'Austrian 1980er Retro', 'AUA', [line('#CE1C32', [[0, .46], [.5, .47], [1, .44]], .05, x=[.03, .97]), line('#CE1C32', [[0, .54], [.5, .55], [1, .52]], .014, x=[.03, .97])], ['OE-LBO'])
add('BA_BEA_RETRO', 'British Airways BEA Retro', 'BAW', [band('#1A2744', flat(.27), flat(.45), x=[.02, .97]), line('#C8102E', flat(.51), .02, x=[.02, .97])], ['G-EUPJ'], tail={'color': '#D2232A'})
add('QTR_RETRO', 'Qatar Airways Retro', 'QTR', [band('#5C0632', flat(.47), flat(.54), x=[.03, .95]), band('#5C0632', flat(.58), flat(.605), x=[.03, .95])], ['A7-BAC', 'A7-BOC'])
add('THY_RETRO', 'Turkish Airlines Retro', 'THY', [line('#E30A17', flat(.46), .035, x=[.03, .96]), line('#E30A17', flat(.52), .012, x=[.03, .96])], ['TC-JNC'])
add('TUI_50', 'TUIfly 50 Jahre', 'TUI', [wedge('#1B9BDA', [[0, .16], [.5, .22], [1, .3]]), line('#DA283A', [[.16, .66], [.28, .72], [.42, .64]], .026, x=[.14, .42])], ['D-AMAH'])
add('CFG_RETRO', 'Condor Retro', 'CFG', [line('#D0202E', flat(.43), .022, x=[.03, .97]), line('#F2B01E', flat(.475), .022, x=[.03, .97]), line('#1D4F91', flat(.52), .022, x=[.03, .97])], ['D-AICH'], tailVariant='yellow')

# ── Southwest Freedom One: blue / red / white flag effect
add('SWA_FREEDOM', 'Southwest Freedom One', 'SWA', [
    lower('#2A4EA6', [[0, .52], [.3, .6], [.7, .6], [1, .5]]),
    band('#C8102E', [[0, .4], [.3, .47], [.7, .47], [1, .38]], [[0, .5], [.3, .58], [.7, .58], [1, .48]]),
], ['N500WR'])

# ── ANA Flying Honu: pattern texture rectified from the manufacturer illustration (admin/aircraft/tails/honu*.png), turtle head on the nose
for did, nm, tx, rr in (('ANA_HONU_BLUE', 'ANA Flying Honu (blau)', 'honuBlue.png', ['JA381A']), ('ANA_HONU_TURQUOISE', 'ANA Flying Honu (türkis)', 'honuTurquoise.png', ['JA382A']), ('ANA_HONU_ORANGE', 'ANA Flying Honu (orange)', 'honuOrange.png', ['JA383A'])):
    add(did, nm, 'ANA', [{'mode': 'tex'}], rr, tex=tx, tail={'file': 'ana-2.svg', 'color': '#FFFFFF'})

# ── Lufthansa "Die Maus": standard Lufthansa tail cut plus orange and grey colour patches
add('LH_MOUSE', 'Lufthansa Die Maus', 'DLH', [
    {'mode': 'tailLine', 'color': '#042552'},
    poly('#F28C1B', [[.66, .24], [.84, .12], [.97, .2], [.95, .5], [.78, .54]]),
    poly('#8E949B', [[.2, .72], [.45, .62], [.72, .68], [.5, .86]]),
], ['D-AIRY'], stab='#042552')

# ── Eurowings Borussia Dortmund: black/yellow
add('EW_BVB', 'Eurowings Borussia Dortmund', 'EWG', [{'mode': 'stripes', 'color': '#FDE100', 'w': .55, 'nose': .55}, lower('#151515', bellyOf(.7))], ['D-AEWM'])

# ── SunExpress VfB / Star Trek (no SunExpress tail artwork: plain coloured tail)
add('SXS_VFB', 'SunExpress VfBExpress', 'SXS', [lower('#E30613', bellyOf(.62)), line('#1D1D1B', bellyOf(.62), .02, -.012), wedge('#E30613', [[0, .12], [.5, .16], [1, .22]])], ['TC-SOI'], tail={'color': '#E30613'})
def star(x, v): return [[x, v - .06], [x + .004, v], [x, v + .06], [x - .004, v]]
streaks = [[[.18, .62], [.42, .34], [.8, .16], [.42, .4], [.2, .66]], [[.3, .8], [.6, .56], [.92, .46], [.6, .6], [.32, .84]]]
add('SXS_STREK', 'SunExpress Star Trek', 'SXS', [fill('#0E1630', **{'except': streaks + [star(.12, .3), star(.35, .7), star(.55, .2), star(.7, .78), star(.86, .66), star(.95, .3)]})], ['TC-SPO'], tail={'color': '#0E1630'}, stab='#0E1630')

data['specials'] = {'source': 'jetframe-sonderlackierungen-auswahl v1, phase A (schematic, unverified)', 'designs': designs, 'regs': regs}
path.write_text(json.dumps(data, separators=(',', ':')) + '\n')
print(len(designs), 'designs,', len(regs), 'registrations')
