#!/usr/bin/env python3
"""Fuselage and engine paint masks per aircraft type (hand-drawn exclusion polygons + image alpha + tail mask).
mask = alpha  -  fin  -  horizontal stabilizer  -  wing/winglet  -  engine  -  everything above the fuselage top line.
Only types listed in TYPES get masks; a foreign type's mask is never reused.

usage: python3 tools/buildPaintMasks.py <dir with blank PNGs> [out=admin/aircraft/paintMasks]
"""
import sys
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else 'admin/aircraft')
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else 'admin/aircraft/paintMasks')
TAIL = Path('admin/aircraft/tailMasks')

sys.path.insert(0, str(Path(__file__).parent))
from paintShapes import TYPES  # noqa: E402


def poly(size, pts, ss=2):
    if not pts:
        return np.zeros((size[1], size[0]), np.float32)
    m = Image.new('L', (size[0] * ss, size[1] * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return np.array(m.resize(size, Image.LANCZOS)).astype(np.float32) / 255


def build(t, cfg):
    im = Image.open(SRC / f'{t}.png').convert('RGBA')
    W, H = im.size
    a = np.clip((np.array(im.getchannel('A')).astype(np.float32) - 96) / 128, 0, 1)
    tail = np.array(Image.open(TAIL / f'{t}.png').convert('L').filter(ImageFilter.MaxFilter(5))).astype(np.float32) / 255
    above = np.zeros((H, W), np.float32); above[cfg['topY']:, :] = 1
    stab, wing, eng = (poly((W, H), cfg[k]) for k in ('stab', 'wing', 'engine'))
    for extra in ('engine2', 'engine3'):                      # four-engine types: further nacelles
        if extra in cfg:
            eng = np.maximum(eng, poly((W, H), cfg[extra]))
    if 'prop' in cfg:                                         # propeller disc: cut out of the fuselage, not painted
        wing = np.maximum(wing, poly((W, H), cfg['prop']))
    fus = a * above * (1 - tail) * (1 - stab) * (1 - wing) * (1 - eng)
    eng_m = a * eng
    stab_m = a * stab * (1 - tail)                            # horizontal stabilizer (painted by some liveries)
    # fuselage band (top/bottom line per column) from the silhouette without the wing cut-out, so the paint
    # zones can be placed relative to the real fuselage height
    band = a * above * (1 - tail) * (1 - stab) * (1 - eng)
    bandTop = a * above * (1 - tail) * (1 - stab)           # nacelles on the upper fuselage (high wing, rear engines) must not lower the top line
    cols = np.nonzero((band > .5).sum(0) > 40)[0]
    xT, xN = int(cols.min()), int(cols.max())
    top, bot = [], []
    for x in range(xT, xN + 1, 8):
        ys = np.nonzero(band[:, x] > .5)[0]
        yt = np.nonzero(bandTop[:, x] > .5)[0]
        top.append([x, int(yt.min())]); bot.append([x, int(ys.max())])
    OUT.mkdir(parents=True, exist_ok=True)
    engCols = np.nonzero((eng > .5).any(0))[0]               # behind the nacelle the fuselage bottom is hidden: interpolate
    if len(engCols):
        xs0, xs1 = int(engCols.min()) - 8, int(engCols.max()) + 8
        b0 = next((b[1] for b in reversed(bot) if b[0] <= xs0), None)
        b1 = next((b[1] for b in bot if b[0] >= xs1), None)
        b0 = b1 if b0 is None else b0                         # rear-engine types: nacelle sits at the tail end
        b1 = b0 if b1 is None else b1
        for b in bot:
            if xs0 < b[0] < xs1:
                b[1] = int(round(b0 + (b1 - b0) * (b[0] - xs0) / (xs1 - xs0)))
    (OUT / f"{t}.json").write_text(json.dumps({'xTail': xT, 'xNose': xN, 'top': top, 'bottom': bot}, separators=(',', ':')))
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray((fus * 255).astype('uint8'), 'L').save(OUT / f'{t}_fuselage.png', optimize=True)
    Image.fromarray((eng_m * 255).astype('uint8'), 'L').save(OUT / f'{t}_engine.png', optimize=True)
    Image.fromarray((stab_m * 255).astype('uint8'), 'L').save(OUT / f'{t}_stab.png', optimize=True)
    bg = Image.new('RGBA', (W, H), (70, 120, 190, 255)); bg.alpha_composite(im)
    for m, c in ((fus, (255, 40, 40, 150)), (eng_m, (40, 255, 40, 170)), (stab_m, (255, 220, 0, 170))):
        bg.paste(Image.new('RGBA', (W, H), c), (0, 0), Image.fromarray((m * 255).astype('uint8'), 'L'))
    bg.convert('RGB').save(Path('/tmp') / f'{t}_paintQa.png')   # QA overlay, not shipped


import os
for t, cfg in TYPES.items():
    if os.environ.get('ONLY') and t not in os.environ['ONLY'].split(','):
        continue
    build(t, cfg)
    print(t, 'ok')
