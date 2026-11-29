#!/usr/bin/env python3
"""Draft package engine masks are near-solid bounding boxes (fill > .85) -> dark boxes around the nacelle with coloured engines.
Cuts the corners with a superellipse inscribed in the box. usage: python3 tools/roundEngines.py TYPE... (run in the project root; idempotent via the fill check)"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
for t in sys.argv[1:]:
    p = Path('admin/aircraft/paintMasks') / f'{t}_engine.png'
    a = np.asarray(Image.open(p).convert('L')).astype(np.float32)
    m = a > 40; ys, xs = np.nonzero(m)
    if not len(xs): continue
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); fill = m.sum() / ((x1 - x0 + 1) * (y1 - y0 + 1))
    if fill <= .85: print(t, 'keep', round(fill, 2)); continue
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    cx, cy, ax, ay = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2
    r = (np.abs((xx - cx) / ax) ** 3.2 + np.abs((yy - cy) / ay) ** 3.2)
    soft = np.clip((1.0 - r) * 12, 0, 1)
    Image.fromarray((a * soft).astype(np.uint8), 'L').save(p, optimize=True)
    print(t, 'rounded', round(fill, 2), '->', round(((a * soft) > 40).sum() / ((x1 - x0 + 1) * (y1 - y0 + 1)), 2))
