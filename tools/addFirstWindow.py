#!/usr/bin/env python3
"""Writes 'win1' (xn of the first cabin window behind the forward door, 0 = tail .. 1 = nose) into admin/aircraft/paintMasks/<TYPE>.json.
Detected on the blank PNGs: dark blobs along the window row; the cockpit windows (big) and the small door window are skipped. Used to anchor the lettering."""
import json, pathlib, numpy as np
from PIL import Image
from scipy import ndimage as ndi
DY = {'A388': 76}
LIMIT = {'B748': -284}   # B748: windows also exist in front of the door; only take those behind it (x < xNose - 284)
root = pathlib.Path(__file__).resolve().parents[1]
for mp in sorted((root / 'admin/aircraft/paintMasks').glob('*.json')):
    t = mp.stem; m = json.loads(mp.read_text())
    if 'win' not in m: print(t, 'no window row'); continue
    im = np.array(Image.open(root / f'admin/aircraft/{t}.png').convert('RGBA')).astype(float)
    H, W = im.shape[:2]; a, b = m['win']
    lum = im[..., :3].mean(-1); yy, xx = np.mgrid[0:H, 0:W]
    dy = DY.get(t, 0)                                   # A388: the main-deck row lies below the measured (upper-deck) row
    strip = (abs(yy - (a * xx + b + dy)) < 14) & (im[..., 3] > 200) & (lum < 110)
    lab, n = ndi.label(strip); bl = []
    for i, o in enumerate(ndi.find_objects(lab), 1):
        ar = (lab[o] == i).sum()
        if ar >= 8: bl.append(((o[1].start + o[1].stop) / 2, ar, o[1].stop - o[1].start, o[0].stop - o[0].start))
    mid = [q for q in bl if .3 < (q[0] - m['xTail']) / (m['xNose'] - m['xTail']) < .7] or bl      # reference window size from the middle of the cabin
    rw, rh = float(np.median([q[2] for q in mid])), float(np.median([q[3] for q in mid]))
    cab = [q[0] for q in bl if abs(q[2] - rw) <= .25 * rw + 2 and abs(q[3] - rh) <= .25 * rh + 2 and q[0] < LIMIT.get(t, 1e9) * 1 + (m['xNose'] if t in LIMIT else 0)]
    x1 = max(cab); m['win1'] = round((x1 - m['xTail']) / (m['xNose'] - m['xTail']), 4)
    mp.write_text(json.dumps(m, separators=(',', ':')) + '\n'); print(t, round(x1), m['win1'], 'blobs', len(bl), 'win', round(rw), 'x', round(rh))
