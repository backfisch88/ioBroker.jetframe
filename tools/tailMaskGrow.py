#!/usr/bin/env python3
"""Grows every fin mask a few pixels DOWN (only where the blank aircraft has pixels), so the thin light seam line
between the painted fin and the fuselage below it gets painted too (no visible edge at the fin root).
Reads tools/tailMasksSrc/<T>.png (original masks), writes admin/aircraft/tailMasks/<T>.png. The fin quad JSON is kept.
usage: python3 tools/tailMaskGrow.py [px=6]
"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image

PX = int(sys.argv[1]) if len(sys.argv) > 1 else 6
SRC = Path('tools/tailMasksSrc'); OUT = Path('admin/aircraft/tailMasks')
for f in sorted(SRC.glob('*.png')):
    m = np.array(Image.open(f).convert('L'))
    base = Path('admin/aircraft') / f.name
    alpha = np.array(Image.open(base).convert('RGBA'))[:, :, 3] if base.exists() else np.full(m.shape, 255)
    g = m.copy()
    for d in range(1, PX + 1):
        g[d:] = np.maximum(g[d:], m[:-d])
    # dorsal fillet: the fin paint continues down to the fuselage crest between the straight continuations of the
    # fin's rear and front edge (the white wedge between fin root and fuselage on the blank)
    qf = OUT / (f.stem + '.json'); pf = Path('admin/aircraft/paintMasks') / (f.stem + '.json')
    if qf.exists() and pf.exists():
        q = json.loads(qf.read_text())['quad']; top = json.loads(pf.read_text())['top']
        xs_t = [p[0] for p in top]; ys_t = [p[1] for p in top]
        sRear = (q[2][0] - q[0][0]) / ((q[2][1] - q[0][1]) or 1); sFront = (q[3][0] - q[1][0]) / ((q[3][1] - q[1][1]) or 1)
        H, W = m.shape
        yy, xx = np.mgrid[0:H, 0:W]
        rear = q[2][0] + sRear * (yy - q[2][1]); front = q[3][0] + sFront * (yy - q[3][1])
        crest = np.interp(xx, xs_t, ys_t)
        ax, bx = q[2][0], q[3][0]                                  # chord along the fuselage crest from fin root rear to root front
        ay, by = float(np.interp(ax, xs_t, ys_t)), float(np.interp(bx, xs_t, ys_t))
        t = np.clip((xx - ax) / (bx - ax), 0, 1)
        chord = ay + (by - ay) * t + 5 * np.sin(np.pi * t)         # slightly bowed down, like the real fillet
        reg = (yy >= crest - 3) & (yy <= chord) & (xx >= rear - 2) & (xx <= front) & (yy >= q[2][1] - 30) & (alpha > 0)
        g = np.where(reg, 255, g)
    g = np.where(alpha > 0, g, m)
    Image.fromarray(g).save(OUT / f.name)
    print(f.stem, int((g > 128).sum() - (m > 128).sum()), 'px added')
