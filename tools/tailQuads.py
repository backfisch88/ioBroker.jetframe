#!/usr/bin/env python3
"""Fin quad per aircraft type, written next to the masks as <TYPE>.json.

The standard tail artwork (514x459 viewBox) is a fin: leading edge, straight trailing edge, flat top, flat root.
For each mask the leading and trailing edge are fitted as lines and cut with the top and root line, giving four
corners [topFront, topRear, rootFront, rootRear] in image pixels. The browser maps the artwork onto this quad
(projective), so the logo sits where it sits on the real fin, whatever the fin shape.

usage: python3 tools/tailQuads.py [maskDir=admin/aircraft/tailMasks]
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(sys.argv[1] if len(sys.argv) > 1 else 'admin/aircraft/tailMasks')


def fit(ys, xs):
    a, b = np.polyfit(ys, xs, 1)
    return lambda y: a * y + b


for f in sorted(D.glob('*.png')):
    m = np.array(Image.open(f)) > 128
    rows = np.nonzero(m.any(1))[0]
    width = m.sum(1)
    yTop = int(next(y for y in rows if width[y] >= 0.3 * width[rows[:80]].max()))   # skips thin slivers beside a T-tail
    yRoot = int(rows[-1])
    h = yRoot - yTop
    ys = np.arange(yTop + int(.2 * h), yTop + int(.88 * h))
    lead = [np.nonzero(m[y])[0].min() for y in ys]
    lf = fit(ys, lead)
    ysT = np.arange(yTop + int(.2 * h), yTop + int(.55 * h))
    trail = [np.nonzero(m[y])[0].max() for y in ysT]
    tf = fit(ysT, trail)
    quad = [[lf(yTop), yTop], [tf(yTop), yTop], [lf(yRoot), yRoot], [tf(yRoot), yRoot]]
    quad = [[round(float(x), 1), int(y)] for x, y in quad]
    f.with_suffix('.json').write_text(json.dumps({'quad': quad}))
    print(f.stem, quad)
