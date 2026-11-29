#!/usr/bin/env python3
"""Adds the position lights (image pixels of the blank) to every paint profile: wing tip (nav + strobe), tail light,
beacon top/belly and the landing light at the nose gear. Derived from the hand-drawn shapes and the fuselage profile.

usage: python3 tools/addLights.py [paintMasks dir]   (QA sheet: /tmp/lightsQa.png)
"""
import sys, json
from pathlib import Path
from PIL import Image, ImageDraw

D = Path(sys.argv[1] if len(sys.argv) > 1 else 'admin/aircraft/paintMasks')
sys.path.insert(0, str(Path(__file__).parent))
from paintShapes import TYPES  # noqa: E402
try:
    from paintShapesAi import TYPES_AI      # draft base models: wing outline from the package masks
    TYPES = dict(TYPES); TYPES.update(TYPES_AI)
except ImportError:
    pass


def at(pts, x):
    if x <= pts[0][0]: return pts[0][1]
    for a, b in zip(pts, pts[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / ((b[0] - a[0]) or 1)
    return pts[-1][1]


tiles = []
import os
for t, cfg in TYPES.items():
    if os.environ.get('ONLY') and t not in os.environ['ONLY'].split(','): continue
    f = D / f'{t}.json'
    if not f.exists(): continue
    j = json.loads(f.read_text())
    xT, xN, top, bot = j['xTail'], j['xNose'], j['top'], j['bottom']
    L = xN - xT
    wing = cfg['wing'] + cfg.get('wing_pre', []) + cfg.get('wing_post', [])
    tip = min(wing, key=lambda p: (p[1], p[0]))
    mid = lambda x: (at(top, x) + at(bot, x)) / 2
    xb = xT + .44 * L
    xl = xT + .86 * L
    im0 = Image.open(f'admin/aircraft/{t}.png')
    # extra anchors for the manufacturer profiles (visible = starboard side, nose right): wing root underside, two points
    # along the wing leading edge, fin top, wing tip front/rear
    xs_w = [p[0] for p in wing]
    xr = max(xs_w) - 40
    wing_root = [round(xr), round(at(bot, xr)) - 6]
    iT = wing.index(tip); iR = max(range(len(wing)), key=lambda i: wing[i][0])
    le = wing[iT:iR + 1] if iT <= iR else wing[iR:iT + 1][::-1]
    segs = [(a, b, ((b[0]-a[0])**2 + (b[1]-a[1])**2) ** .5) for a, b in zip(le, le[1:])]
    total = sum(g[2] for g in segs) or 1
    def along(f):
        d = f * total
        for a, b, l in segs:
            if d <= l: return [round(a[0] + (b[0]-a[0]) * d / (l or 1)), round(a[1] + (b[1]-a[1]) * d / (l or 1))]
            d -= l
        return [round(le[-1][0]), round(le[-1][1])]
    tipPts = [p for p in wing if p[1] <= tip[1] + 6]
    tipR = min(p[0] for p in tipPts); tipF = max(p[0] for p in tipPts)
    if tipF - tipR < 24: tipR, tipF = tip[0] - 12, tip[0] + 12
    qf = Path(f'admin/aircraft/tailMasks/{t}.json')
    fin_top = None
    if qf.exists():
        q = json.loads(qf.read_text())['quad']
        fin_top = [round(q[0][0] + .55 * (q[1][0] - q[0][0])), q[0][1] + 8]
    j['lights'] = {
        'W': im0.width, 'H': im0.height,
        'tip': [int(tip[0]), int(tip[1])],
        'tail': [xT + 6, round(mid(xT + 6))],
        'beaconTop': [round(xb), round(at(top, xb)) + 2],
        'beaconBelly': [round(xT + .52 * L), round(at(bot, xT + .52 * L)) - 2],
        'landing': [round(xl), round(at(bot, xl)) - 4],
        'wingRoot': wing_root,
        'wingLE': [along(.45), along(.7)],
        'tipF': [round(tipF), int(tip[1]) + 2], 'tipR': [round(tipR), int(tip[1]) + 2],
    }
    if fin_top: j['lights']['finTop'] = fin_top
    f.write_text(json.dumps(j, separators=(',', ':')))
    im = Image.open(f'admin/aircraft/{t}.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (40, 60, 90, 255)); bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    for k, c in (('tip', 'red'), ('tail', 'white'), ('beaconTop', 'yellow'), ('beaconBelly', 'yellow'), ('landing', 'cyan')):
        x, y = j['lights'][k]; d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=c, width=5)
    tiles.append((t, bg.resize((im.width // 3, im.height // 3))))
w = max(i.width for _, i in tiles); h = max(i.height for _, i in tiles)
sheet = Image.new('RGB', (w * 2, h * ((len(tiles) + 1) // 2)), 'black')
for n, (t, i) in enumerate(tiles):
    sheet.paste(i.convert('RGB'), ((n % 2) * w, (n // 2) * h)); ImageDraw.Draw(sheet).text(((n % 2) * w + 8, (n // 2) * h + 8), t, fill='white')
sheet.save('/tmp/lightsQa.png'); print(len(tiles), 'types')
