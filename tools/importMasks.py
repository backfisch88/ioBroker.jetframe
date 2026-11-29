#!/usr/bin/env python3
"""Import a colour-coded mask package (blank + segmentation per type) into the JetFrame aircraft folders.
usage: python3 tools/importMasks.py <packageDir> [TYPE ...]      (run in the project root; writes admin/aircraft/...)
mask colours: grey fuselage, blue wing, orange stabiliser, red fin, green engine, cyan prop/rotor, yellow gear/skids, purple windows.
Per type it writes: <T>.png (blank on the 2172x724 canvas), paintMasks/<T>_fuselage|_engine|_stab.png + <T>.json (profile, window row),
tailMasks/<T>.png + <T>.json (fin quad)."""
import sys, json
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
import cv2

PKG = Path(sys.argv[1]); OUT = Path('admin/aircraft')
W, H = 2172, 724
PAL = {'grey': (208, 208, 208), 'blue': (0, 112, 240), 'orange': (240, 136, 0), 'red': (240, 0, 0), 'green': (40, 180, 0),
       'cyan': (0, 230, 240), 'yellow': (240, 230, 0), 'purple': (136, 0, 208), 'black': (0, 0, 0)}
NAMES = list(PAL); COL = np.array([PAL[n] for n in NAMES], float)

def classes(rgb):
    d = ((rgb[:, :, None, :].astype(float) - COL[None, None]) ** 2).sum(-1)
    lab = d.argmin(-1)
    return {n: (lab == i) for i, n in enumerate(NAMES)}

def clean(m, k=3):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, cl, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    out = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] >= 60: out[cl == i] = 1
    return out.astype(bool)

def save_mask(m, path): Image.fromarray((m * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(0.8)).save(path)

def do(t):
    rgb = np.asarray(Image.open(PKG / 'masks' / f'{t}_mask.png').convert('RGB'))
    c = classes(rgb); c = {k: clean(v) if k != 'black' else v for k, v in c.items()}
    fus = c['grey'] | c['green']
    fus &= ~cv2.dilate(c['purple'].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)       # windows stay unpainted: livery colour and lettering never tint the glass
    # a few grey pixels at the boundaries of other parts are fine; close small holes
    fus = cv2.morphologyEx(fus.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    allp = ~c['black']
    ys, xs = np.where(allp); mx0, mx1, my0, my1 = xs.min(), xs.max(), ys.min(), ys.max()
    # blank: crop the opaque part, fit onto the aircraft box of the mask
    b = Image.open(PKG / 'aircraft' / f'{t}.png').convert('RGBA'); a = np.asarray(b)[..., 3]
    by, bx = np.where(a > 20); b = b.crop((bx.min(), by.min(), bx.max() + 1, by.max() + 1))
    b = b.resize((int(mx1 - mx0 + 1), int(my1 - my0 + 1)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 90, 2))
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0)); canvas.paste(b, (int(mx0), int(my0)), b); canvas.save(OUT / f'{t}.png')
    sil = np.asarray(canvas)[..., 3] > 60
    iou = (sil & allp).sum() / max(1, (sil | allp).sum())
    # paint masks
    (OUT / 'paintMasks').mkdir(exist_ok=True); (OUT / 'tailMasks').mkdir(exist_ok=True)
    save_mask(fus & sil | fus, OUT / 'paintMasks' / f'{t}_fuselage.png')
    g = c['green']
    gy, _ = np.where(g)
    if len(gy) and (c['grey'] | c['purple']).any() and gy.mean() > np.where(c['grey'])[0].max() - 0.15 * (np.where(c['grey'])[0].max() - np.where(c['grey'])[0].min()): g = np.zeros_like(g)    # green below the belly line = gear fairings, not an engine
    save_mask(g, OUT / 'paintMasks' / f'{t}_engine.png')
    save_mask(c['orange'], OUT / 'paintMasks' / f'{t}_stab.png')
    # fuselage profile (top/bottom of grey+purple, every 8 px) and window row
    body = (c['grey'] | c['purple'])
    cols = np.where(body.any(0))[0]; xt, xn = int(cols.min()), int(cols.max())
    top, bot = [], []
    for x in range(xt, xn + 1, 8):
        yy = np.where(body[:, x:x + 8].any(1))[0]
        if len(yy): top.append([x, int(yy.min())]); bot.append([x, int(yy.max())])
    from scipy.ndimage import median_filter, uniform_filter1d       # wing roots, struts and gear would notch the outline: median + moving average
    if len(top) > 12:
        for arr in (top, bot):
            ys_ = np.array([q[1] for q in arr], float)
            from scipy.ndimage import grey_closing, grey_opening
            ys_ = grey_closing(ys_, size=41, mode='nearest') if arr is bot else grey_opening(ys_, size=41, mode='nearest')      # wing roots hide part of the outline: bridge those gaps
            ys_ = uniform_filter1d(median_filter(ys_, size=9, mode='nearest'), 5, mode='nearest')
            for q, y_ in zip(arr, ys_): q[1] = int(round(y_))
    j = dict(xTail=xt, xNose=xn, top=top, bottom=bot)
    py, px = np.where(c['purple'])
    if len(px) > 200:
        n, cl, st, ce = cv2.connectedComponentsWithStats(c['purple'].astype(np.uint8), connectivity=8)
        comps = sorted([(ce[i][0], ce[i][1], st[i]) for i in range(1, n) if st[i, 4] > 150], key=lambda q: -q[0])      # nose side first
        if len(comps) >= 2:
            xsr = np.array([q[0] for q in comps]); ysr = np.array([q[1] for q in comps])
            k = np.polyfit(xsr, ysr, 1) if len(comps) >= 3 else [0.0, float(ysr.mean())]
            j['win'] = [round(float(k[0]), 5), round(float(k[1]), 2)]
            q = comps[-1]; j['win1'] = round((q[2][0] - xt) / max(1, xn - xt), 4)          # front end of the lettering: tail-side edge of the rearmost window (the name sits behind the cabin windows, between them and the fin)
    (OUT / 'paintMasks' / f'{t}.json').write_text(json.dumps(j, separators=(',', ':')))
    # fin
    r = c['red']
    if r.sum() > 400:
        rw_ = r.sum(1); big = np.where(rw_ >= 0.25 * rw_.max())[0]                 # ignore tiny parts (beacon dot on the tip)
        y0, y1 = big.min(), big.max(); h = y1 - y0
        top_ = r[y0:y0 + max(3, h // 25)]; bot_ = r[y1 - max(3, h // 25):y1 + 1]
        tx = np.where(top_.any(0))[0]; bx_ = np.where(bot_.any(0))[0]
        quad = [[float(tx.min()), int(y0)], [float(tx.max()), int(y0)], [float(bx_.min()), int(y1)], [float(bx_.max()), int(y1)]]
        save_mask(r, OUT / 'tailMasks' / f'{t}.png'); (OUT / 'tailMasks' / f'{t}.json').write_text(json.dumps({'quad': quad}))
    print(t, 'silhouette match %.2f' % iou, 'fuselage x', xt, xn, 'win' in j, 'fin' if r.sum() > 400 else 'no fin')
    return iou

if __name__ == '__main__':
    types = sys.argv[2:] or sorted(p.stem for p in (PKG / 'aircraft').glob('*.png'))
    for t in types: do(t)
