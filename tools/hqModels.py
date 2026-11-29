#!/usr/bin/env python3
"""HQ base models wave 01: blank -> admin/aircraft/<T>.png, fin mask (+quad, grown), window row, then buildPaintMasks / addLights for the new types.
usage: python3 tools/hqModels.py <dir with models/*.png> [TYPE ...]      (run in the project root; B77L-F is stored as B7LF)
Shapes: tools/paintShapesHq.py.  Windows are detected on the blank (dark blobs in the cabin row), 'win' = [slope, intercept], 'win1' as addFirstWindow."""
import sys, os, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).parent))
from paintShapesHq import TYPES_HQ, FIN_HQ, RAW

PKG = Path(sys.argv[1]); ONLY = sys.argv[2:] or list(RAW)
AC = Path('admin/aircraft'); (AC / 'tailMasks').mkdir(exist_ok=True); Path('tools/tailMasksSrc').mkdir(exist_ok=True)
SRC = lambda t: PKG / 'models' / (('B77L-F' if t == 'B7LF' else t) + '.png')

for t in ONLY:
    im = Image.open(SRC(t)).convert('RGBA'); assert im.size == (2172, 724), t
    im.save(AC / f'{t}.png', optimize=True)
    a = np.asarray(im)[..., 3] > 128
    line, xmax = FIN_HQ[t]
    xs = np.array([p[0] for p in line]); ys = np.array([p[1] for p in line])
    H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W]
    lim = np.interp(xx, xs, ys)                       # left of the first point: the same y as there
    reg = a & (yy < lim) & (xx <= xmax)
    lab, n = ndi.label(reg)
    big = np.argmax(ndi.sum(reg, lab, range(1, n + 1))) + 1
    fin = (lab == big)
    Image.fromarray((fin * 255).astype(np.uint8), 'L').save(Path('tools/tailMasksSrc') / f'{t}.png')
    Image.fromarray((fin * 255).astype(np.uint8), 'L').save(AC / 'tailMasks' / f'{t}.png')
    print(t, 'fin px', int(fin.sum()))

# fin quads only for the new masks (separate temp dir, so existing quads stay untouched)
import shutil, tempfile
tmp = Path(tempfile.mkdtemp())
for t in ONLY: shutil.copy(AC / 'tailMasks' / f'{t}.png', tmp / f'{t}.png')
subprocess.run([sys.executable, 'tools/tailQuads.py', str(tmp)], check=True)
for t in ONLY: shutil.copy(tmp / f'{t}.json', AC / 'tailMasks' / f'{t}.json')

# grow the fin mask down (seam) + dorsal fillet: needs paintMasks json (top) -> after buildPaintMasks. First build with the raw fin mask.
env = dict(os.environ, ONLY=','.join(ONLY))
subprocess.run([sys.executable, 'tools/buildPaintMasks.py', 'admin/aircraft'], check=True, env=env)

# grow the fin masks (seam + dorsal fillet) in a temp tree that holds only the new types, then build the paint masks again with the grown masks
root = Path.cwd(); gt = Path(tempfile.mkdtemp())
(gt / 'tools/tailMasksSrc').mkdir(parents=True); (gt / 'admin/aircraft/tailMasks').mkdir(parents=True); (gt / 'admin/aircraft/paintMasks').mkdir(parents=True)
for t in ONLY:
    shutil.copy(root / 'tools/tailMasksSrc' / f'{t}.png', gt / 'tools/tailMasksSrc'); shutil.copy(AC / f'{t}.png', gt / 'admin/aircraft')
    shutil.copy(AC / 'tailMasks' / f'{t}.json', gt / 'admin/aircraft/tailMasks'); shutil.copy(AC / 'paintMasks' / f'{t}.json', gt / 'admin/aircraft/paintMasks')
subprocess.run([sys.executable, str(root / 'tools/tailMaskGrow.py')], check=True, cwd=gt)
for t in ONLY: shutil.copy(gt / 'admin/aircraft/tailMasks' / f'{t}.png', AC / 'tailMasks' / f'{t}.png')
subprocess.run([sys.executable, 'tools/buildPaintMasks.py', 'admin/aircraft'], check=True, env=env)

# window row
for t in ONLY:
    mp = AC / 'paintMasks' / f'{t}.json'; m = json.loads(mp.read_text())
    rgba = np.asarray(Image.open(AC / f'{t}.png').convert('RGBA')).astype(float); lum = rgba[..., :3].mean(-1); al = rgba[..., 3] > 200
    xT, xN = m['xTail'], m['xNose']; L = xN - xT
    top = np.array(m['top']); bot = np.array(m['bottom'])
    ct = np.interp(xx, top[:, 0], top[:, 1]); cb = np.interp(xx, bot[:, 0], bot[:, 1])
    band = (yy > ct + .06 * (cb - ct)) & (yy < ct + .5 * (cb - ct)) & (xx > xT + .12 * L) & (xx < xN - .04 * L)
    dark = al & (lum < 125) & band
    lab, n = ndi.label(dark); bl = []
    for i, o in enumerate(ndi.find_objects(lab), 1):
        w, h = o[1].stop - o[1].start, o[0].stop - o[0].start; ar = (lab[o] == i).sum()
        if 7 <= w <= 34 and 9 <= h <= 36 and ar >= .45 * w * h and h >= .8 * w: bl.append(((o[1].start + o[1].stop) / 2, (o[0].start + o[0].stop) / 2, w, h))
    if len(bl) < 10: print(t, 'no window row', len(bl)); continue
    yv = np.array([b[1] for b in bl]); hist = [(np.abs(yv - y0) < 8).sum() for y0 in yv]; y0 = yv[int(np.argmax(hist))]
    row = [b for b in bl if abs(b[1] - y0) < 9]
    k = np.polyfit([b[0] for b in row], [b[1] for b in row], 1)
    m['win'] = [round(float(k[0]), 6), round(float(k[1]), 2)]
    mid = [b for b in row if .3 < (b[0] - xT) / L < .7] or row
    rw, rh = float(np.median([b[2] for b in mid])), float(np.median([b[3] for b in mid]))
    cab = [b[0] for b in row if abs(b[2] - rw) <= .25 * rw + 2 and abs(b[3] - rh) <= .25 * rh + 2]
    m['win1'] = round((max(cab) - xT) / L, 4)
    mp.write_text(json.dumps(m, separators=(',', ':')) + '\n')
    print(t, 'windows', len(row), 'row y', round(float(y0)), 'win1', m['win1'], 'size', round(rw), round(rh))
