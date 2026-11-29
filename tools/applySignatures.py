#!/usr/bin/env python3
"""Builds the fuselage zones of the airline liveries from the schematic signatures (v2) into admin/aircraft/tails/liveries.json.
Colours come from tools/liverySignatures/enhanced-signatures-v2.json; the shapes are written down here in fuselage coordinates
(x: 0 = tail end .. 1 = nose, v: 0 = top .. 1 = bottom of the fuselage band).
Airlines whose brief says 'keep it neutral' get no fuselage zones. DLH, KLM and CFG stay as they are (tuned by hand earlier)."""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parents[1]
sig = json.loads((root / 'tools/liverySignatures/enhanced-signatures-v2.json').read_text())['signatures']
path = root / 'admin/aircraft/tails/liveries.json'
data = json.loads(path.read_text())
L = data['liveries']

def col(code, region, i=None):
    for p in sig[code]['orderedPaintInstructions']:
        if p['region'] == region and 'color' in p:
            c = p['color']
            return c[i] if isinstance(c, list) and i is not None else c
    raise KeyError((code, region))

def wedge(color, edge, after=None):         # rear colour area: behind an edge x(v), v = 0 top .. 1 bottom; 'after': only in front of this edge (so colours do not multiply)
    z = {'mode': 'tailCut', 'color': color, 'pts': edge}
    if after: z['after'] = after
    return z
def band(color, top, bottom, x=None, xf=None):   # between two curves v(x); xf = soft end length
    z = {'mode': 'band', 'color': color, 'top': top, 'bottom': bottom}
    if x: z['x'] = x
    if xf: z['xf'] = xf
    return z
def line(color, pts, w, off=0.0, x=None):   # thin line along a curve, optionally only within an x range
    z = {'mode': 'line', 'color': color, 'pts': pts, 'w': w, 'off': off}
    if x: z['x'] = x
    return z
def lower(color, pts): return {'mode': 'lower', 'color': color, 'pts': pts}
def chaikin(pts, it=3):                      # corner cutting: closed polygon with smooth, curved outline
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [[round(.75 * a[0] + .25 * b[0], 4), round(.75 * a[1] + .25 * b[1], 4)], [round(.25 * a[0] + .75 * b[0], 4), round(.25 * a[1] + .75 * b[1], 4)]]
        pts = out
    return pts
def poly(color, pts, smooth=0): return {'mode': 'poly', 'color': color, 'pts': chaikin(pts, smooth) if smooth else pts}

BELLY = [[0, .58], [.1, .66], [.28, .72], [.72, .72], [.9, .66], [1, .78]]      # shared belly sweep: rises towards tail and nose
def bellyOf(h): return [[x, round(v + (h - .72) , 3)] for x, v in BELLY]

D = {}
# ── P0 ───────────────────────────────────────────────────────────────────────────────────────
D['RYR'] = {'zones': [line(col('RYR', 'belly_top_edge'), BELLY, .034, -.02), lower(col('RYR', 'lower_belly'), BELLY)]}
D['EZY'] = {'zones': [
    wedge(col('EZY', 'aft_fuselage'), [[0, .3], [.2, .32], [.45, .28], [.7, .22], [1, .17]]),   # one connected orange area from the fin down the aft fuselage
    band(col('EZY', 'upper_forward_fuselage'), [[.6, -.1], [.8, -.02], [.95, .06]], [[.6, .05], [.8, .13], [.95, .3]], [.66, .97]),
], 'engine': col('EZY', 'engine_outer'), 'stab': col('EZY', 'aft_fuselage')}
def rear(c, v0, v1, e0=.20, e1=.285):         # rear fuselage section behind a straight diagonal edge (xn = e0 at the top .. e1 at the belly), between v0 and v1
    ex = lambda v: round(e0 + (e1 - e0) * v, 4)
    return poly(c, [[-.08, v0], [ex(v0), v0], [ex(v1), v1], [-.08, v1]])
D['OCN'] = {'status': 'draft-v3', 'zones': [       # Discover side view: navy rear section, front edge a straight diagonal; blue at the fin base fading to dark navy at the belly
    rear('#1F5BAD', -.12, .34),
    rear('#17458F', .30, .64),
    rear('#0B2565', .60, 1.14),
]}
D['EWG'] = {'zones': [           # curved swoosh shapes: magenta from the fin root down to a soft tip near the belly, light blue lying against its front edge
    poly(col('EWG', 'aft_fuselage', 0), [[-.05, -.08], [.14, -.08], [.15, .1], [.19, .3], [.26, .55], [.34, .78], [.37, .9], [.28, .88], [.15, .8], [.04, .76], [-.05, .74]], 2),
    poly('#47B5DC', [[.17, -.08], [.3, -.08], [.31, .1], [.31, .25], [.3, .4], [.27, .52], [.23, .42], [.2, .3], [.17, .12]], 2),
]}
D['WZZ'] = {'zones': [
    wedge(col('WZZ', 'aft_fuselage', 0), [[0, .1], [.4, .12], [.75, .19], [1, .24]]),
    wedge(col('WZZ', 'aft_fuselage', 1), [[0, .17], [.4, .2], [.75, .27], [1, .33]], [[0, .1], [.4, .12], [.75, .19], [1, .24]]),
]}
D['BAW'] = {'zones': [lower(col('BAW', 'belly'), bellyOf(.66))]}
D['AUA'] = {'zones': [wedge(col('AUA', 'aft_fuselage'), [[0, .13], [.4, .16], [.75, .2], [1, .24]])]}
D['ITY'] = {'zones': [{'mode': 'fill', 'color': '#0F78E0'}]}      # bright ITA blue over the whole fuselage, white stabiliser and engines (EI-EID photo)
D['TUI'] = {'zones': [
    wedge(col('TUI', 'aft_fuselage'), [[0, .12], [.5, .16], [1, .22]]),
    line(col('TUI', 'rear_mid_fuselage'), [[.12, .66], [.2, .7], [.3, .64]], .02, 0, [.1, .3]),
]}
D['SXS'] = {'zones': [      # TC-SEP: thin belly stripe along the whole fuselage, widening into a blue rear section
    poly('#0B3A80', [[-.08, -.14], [.13, -.14], [.17, .12], [.2, .5], [.25, .8], [.34, .9], [.55, .94], [.97, .94], [1.1, .96], [1.1, 1.14], [-.08, 1.14]], 1),
    {'mode': 'disc', 'color': '#F9B000', 'nx': .47, 'v': .6, 'r': .17, 'sp': .5, 'n': 12, 'hole': .09},      # nose sun (round emblem under the cockpit)
    {'mode': 'disc', 'color': '#EE7410', 'nx': .47, 'v': .6, 'r': .088},
], 'engine': '#0B3A80', 'stab': '#0B3A80'}
D['PGT'] = {'zones': [wedge(col('PGT', 'aft_fuselage'), [[0, .1], [.5, .13], [1, .17]]), line(col('PGT', 'rear'), [[.13, .62], [.2, .64], [.26, .6]], .012, 0, [.12, .27])]}
D['EIN'] = {'zones': [wedge(col('EIN', 'aft_fuselage'), [[0, .12], [.5, .16], [1, .22]])]}
D['ACA'] = {'zones': [lower(col('ACA', 'lower_belly'), bellyOf(.76))]}
D['UAL'] = {'zones': [
    band(col('UAL', 'aft_fuselage', 1), [[.1, .5], [.22, .56], [.34, .74]], [[.1, .8], [.25, .86], [.34, .74]], [.1, .34]),
    wedge(col('UAL', 'aft_fuselage', 0), [[0, .14], [.5, .17], [1, .22]]),
]}
D['DAL'] = {'zones': [lower(col('DAL', 'lower_belly'), bellyOf(.72))]}
D['IBE'] = {'zones': [wedge(col('IBE', 'aft_fuselage'), [[0, .12], [.5, .14], [1, .18]]), line(col('IBE', 'aft_accent'), [[0, .2], [.14, .16], [.2, .2], [.3, .3]], .02, 0, [.12, .3])]}
D['TAP'] = {'zones': [
    band(col('TAP', 'aft_fuselage', 1), [[.1, .52], [.22, .58], [.34, .72]], [[.1, .78], [.25, .84], [.34, .72]], [.1, .34]),
    band(col('TAP', 'aft_fuselage', 0), [[.1, .36], [.2, .4], [.3, .6]], [[.1, .58], [.22, .64], [.3, .6]], [.1, .3]),
]}
D['BTI'] = {'zones': [wedge(col('BTI', 'aft_lower_fuselage'), [[0, .1], [.45, .12], [.65, .22], [1, .3]])]}
D['ETD'] = {'zones': [
    poly(col('ETD', 'aft_fuselage', 1), [[0, .2], [.18, .1], [.3, .5], [.12, .6]]),
    poly(col('ETD', 'aft_fuselage', 0), [[.1, .5], [.3, .3], [.4, .7], [.2, .9]]),
]}
D['SIA'] = {'zones': [line(col('SIA', 'upper_mid_fuselage'), [[0, .3], [.5, .32], [1, .3]], .03), line(col('SIA', 'under_navy'), [[0, .3], [.5, .32], [1, .3]], .012, .03)]}
D['AIC'] = {'zones': [
    poly(col('AIC', 'aft_fuselage', 0), [[0, .22], [.22, .16], [.3, .52], [.08, .6]]),
    poly(col('AIC', 'aft_fuselage', 1), [[.02, .64], [.24, .54], [.36, .84], [.12, .92]]),
]}
D['SAS'] = {'zones': [wedge(col('SAS', 'aft_fuselage'), [[0, .12], [.5, .16], [1, .22]])]}

for code, d in D.items():
    cur = L.get(code, {})
    entry = {'status': d.get('status', 'draft-v2'), 'zones': d['zones']}
    for k in ('engine', 'stab'):
        if d.get(k): entry[k] = d[k]
    for k in ('variants', 'types'):
        if k in cur and code not in ('EZY',): entry[k] = cur[k]
    L[code] = entry
def smooth(pts, n=6):                       # monotone cubic (Fritsch-Carlson) resampling: same curve, no kinks at the control points
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; m = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(m - 1)]
    s = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, m - 1)] + [d[-1]]
    out = []
    for i in range(m - 1):
        h = xs[i + 1] - xs[i]
        for k in range(n):
            u = k / n; h00 = 2*u**3 - 3*u**2 + 1; h10 = u**3 - 2*u**2 + u; h01 = -2*u**3 + 3*u**2; h11 = u**3 - u**2
            out.append([round(xs[i] + u * h, 4), round(h00 * ys[i] + h10 * h * s[i] + h01 * ys[i + 1] + h11 * h * s[i + 1], 4)])
    out.append([xs[-1], ys[-1]]); return out
if 'KLM' in L and not L['KLM'].get('_smooth'):
    def sm(zs): return [dict(z, pts=smooth(z['pts'])) if 'pts' in z else z for z in zs]
    L['KLM']['zones'] = sm(L['KLM']['zones'])
    for ty, v in (L['KLM'].get('types') or {}).items(): v['zones'] = sm(v['zones'])
    L['KLM']['_smooth'] = True

data['source'] = data.get('source', '') + ' | schematic signatures v2 (tools/liverySignatures)'
path.write_text(json.dumps(data, separators=(',', ':')) + '\n')
print('written:', ', '.join(sorted(D)))
