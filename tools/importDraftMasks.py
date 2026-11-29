#!/usr/bin/env python3
"""Imports a draft base-model package (blank + masks per type) into the JetFrame aircraft folders.
usage: python3 tools/importDraftMasks.py <packageDir> TYPE [TYPE ...]      (run in the project root; packageDir holds admin/aircraft/<T>.png and admin/aircraft/paintMasks/<T>_<part>.png)
Package masks (alpha): fuselage, tail, stab, wing, engine, windows, cockpit (+ propeller / mainRotor / tailRotor / gear).
After the import run tools/roundEngines.py for the fixed-wing types (engine masks arrive as boxes).
Per type it writes: <T>.png, paintMasks/<T>_fuselage|_engine|_stab.png + <T>.json (profile, window row, lights), tailMasks/<T>.png + .json (fin quad),
tools/tailMasksSrc/<T>.png and the wing outline for the lights (tools/paintShapesAi.py)."""
import sys, os, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cv2

PKG = Path(sys.argv[1]); ONLY = sys.argv[2:]
AC = Path('admin/aircraft'); PM = AC / 'paintMasks'; W, H = 2172, 724
HELI = {'A109', 'A119', 'A169', 'AS32', 'B407', 'EC20', 'EC35', 'H500', 'R66'}
for d in (AC / 'tailMasks', PM, Path('tools/tailMasksSrc')): d.mkdir(parents=True, exist_ok=True)


def part(t, name):
    f = PKG / 'admin/aircraft/paintMasks' / f'{t}_{name}.png'
    return np.asarray(Image.open(f).convert('RGBA'))[..., 3].astype(np.float32) / 255 if f.exists() else np.zeros((H, W), np.float32)


def biggest(m):
    lab, n = ndi.label(m)
    if not n: return m
    return lab == (np.argmax(ndi.sum(m, lab, range(1, n + 1))) + 1)


def save_l(a, path): Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), 'L').save(path, optimize=True)


# H500 / R66: the package masks cover the whole canvas (unusable) -> hand-read outlines (display coordinates of the 1086 px preview, x2) + light-pixel segmentation of the blank
MANUAL = {
    'H500': dict(fin=[(86, 64), (148, 64), (166, 158), (138, 252), (106, 252), (124, 178), (120, 158)], stab=[(20, 58), (148, 58), (148, 68), (100, 69), (20, 66)],
                 eng=[(418, 138), (448, 106), (520, 90), (590, 88), (640, 94), (656, 118), (580, 124), (500, 136)], belly=584, dy=0),
    'R66': dict(fin=[(50, 50), (78, 46), (124, 160), (126, 176), (88, 245), (26, 242), (78, 184), (70, 160)], stab=[],
                eng=[(470, 138), (520, 128), (610, 122), (690, 138), (640, 158), (520, 163), (480, 158)], belly=584, dy=362),
}


def manual(t, blank):
    from PIL import ImageDraw
    c = MANUAL[t]; a = np.asarray(blank)
    def poly(pts):
        m = Image.new('L', (W, H), 0)
        if pts: ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in pts], fill=255)
        return np.asarray(m).astype(np.float32) / 255
    light = (a[..., 3] > 128) & (a[..., :3].mean(-1) > 135)
    light[c['belly']:] = False
    fin, st, en = poly(c['fin']), poly(c['stab']), poly(c['eng'])
    fin = fin * (a[..., 3] > 128)
    st = st * (a[..., 3] > 128) * (1 - fin)
    en = en * light
    F = light.astype(np.float32) * (1 - fin) * (1 - st) * (1 - en)
    F = ndi.binary_opening(F > .5, iterations=2).astype(np.float32)
    z = np.zeros((H, W), np.float32)
    return F, fin, st, z, en, z, z


shapes = {}
sp = Path('tools/paintShapesAi.py')
if sp.exists():
    ns = {}; exec(sp.read_text(), ns); shapes = ns.get('TYPES_AI', {})

for t in ONLY:
    blank = Image.open(PKG / 'admin/aircraft' / f'{t}.png').convert('RGBA'); assert blank.size == (W, H), (t, blank.size)
    blank.save(AC / f'{t}.png', optimize=True)
    F, TL, ST, WG, EN, WI, CK = manual(t, blank) if t in MANUAL else (part(t, n) for n in ('fuselage', 'tail', 'stab', 'wing', 'engine', 'windows', 'cockpit'))
    heli = t in HELI
    if not heli:      # the package assigns the rear cone to the stabiliser mask: merge the part below the fin root (near the cone) into the fuselage, so the cone paints and the profile starts at the tail
        fc = np.nonzero((F > .5).sum(0) > 40)[0]; xF0 = int(fc.min()) if len(fc) else 0
        root = np.full(W, -1.0)
        for x in range(W):
            ys = np.nonzero(TL[:, x] > .5)[0]
            if len(ys): root[x] = ys.max()
        known = np.nonzero(root >= 0)[0]
        if len(known): root = np.interp(np.arange(W), known, root[known])
        yy, xx = np.mgrid[0:H, 0:W]
        cone = (ST > .5) & (xx < xF0 + 40) & (yy >= root[None, :] - 4)
        F = np.where(cone, np.maximum(F, ST), F); ST = np.where(cone, 0, ST)
        if (ST > .5).sum() < 400: ST = np.zeros_like(ST)
    # --- fin mask (+ quad), grown like the other types
    fin = biggest(TL > .5)
    save_l(fin, Path('tools/tailMasksSrc') / f'{t}.png'); save_l(fin, AC / 'tailMasks' / f'{t}.png')
    tmp = Path(tempfile.mkdtemp()); shutil.copy(AC / 'tailMasks' / f'{t}.png', tmp / f'{t}.png')
    subprocess.run([sys.executable, 'tools/tailQuads.py', str(tmp)], check=True, stdout=subprocess.DEVNULL)
    shutil.copy(tmp / f'{t}.json', AC / 'tailMasks' / f'{t}.json')
    # --- profile: fuselage band (without fin, stab, engine, wing cut-out refilled)
    body = (F > .5) | (WI > .5) | (CK > .5)
    bodyTop = body | (EN > .5)
    cols = np.nonzero(body.sum(0) > (14 if heli else 40))[0]; xT, xN = int(cols.min()), int(cols.max())
    top, bot = [], []
    for x in range(xT, xN + 1, 8):
        ys = np.nonzero(body[:, x])[0]; yt = np.nonzero(bodyTop[:, x])[0]
        if not len(ys) or not len(yt):                      # gap in the masks (e.g. a nacelle column): carry the last values
            top.append(list(top[-1][:1]) and [x, top[-1][1]]); bot.append([x, bot[-1][1]]); continue
        top.append([x, int(yt.min())]); bot.append([x, int(ys.max())])
    tz = np.array([b[1] for b in top], float); tm = ndi.median_filter(tz, size=9, mode='nearest')
    for i, b in enumerate(top):
        if abs(tz[i] - tm[i]) > 25: b[1] = int(tm[i])
    bz = np.array([b[1] for b in bot], float)
    med = ndi.median_filter(bz, size=61, mode='nearest')
    wcol = np.array([(WG[:, b[0]] > .5).any() for b in bot])
    bz = np.where(wcol, np.maximum(bz, med), bz)              # wing root cuts the lower fuselage: refill
    if not heli:
        eg = np.nonzero((EN > .5).any(0))[0]
        if len(eg):                                            # behind the nacelle the belly is hidden: interpolate
            x0, x1 = int(eg.min()) - 8, int(eg.max()) + 8
            b0 = next((bot[i][1] for i in range(len(bot) - 1, -1, -1) if bot[i][0] <= x0), None)
            b1 = next((bot[i][1] for i in range(len(bot)) if bot[i][0] >= x1), None)
            b0 = b1 if b0 is None else b0; b1 = b0 if b1 is None else b1
            if b0 is not None:
                for i, b in enumerate(bot):
                    if x0 < b[0] < x1 and (EN[:, b[0]] > .5).any() and bz[i] > min(b0, b1) - 1: pass
    for i, b in enumerate(bot): b[1] = int(round(bz[i]))
    prof = {'xTail': xT, 'xNose': xN, 'top': top, 'bottom': bot}
    # --- window row (fixed wing): blobs of the windows mask, the row with most windows
    if not heli:
        lab, n = ndi.label(WI > .5); bl = []
        for i, o in enumerate(ndi.find_objects(lab), 1):
            w, h = o[1].stop - o[1].start, o[0].stop - o[0].start; ar = (lab[o] == i).sum()
            if 5 <= w <= 40 and 7 <= h <= 48 and ar >= .4 * w * h and h >= .7 * w: bl.append(((o[1].start + o[1].stop) / 2, (o[0].start + o[0].stop) / 2, w, h))
        if len(bl) >= 8:
            yv = np.array([b[1] for b in bl]); hist = [(np.abs(yv - y0) < 14).sum() for y0 in yv]; y0 = yv[int(np.argmax(hist))]
            row = [b for b in bl if abs(b[1] - y0) < 15]
            k = np.polyfit([b[0] for b in row], [b[1] for b in row], 1)
            L = xN - xT
            mid = [b for b in row if .3 < (b[0] - xT) / L < .7] or row
            rw, rh = float(np.median([b[2] for b in mid])), float(np.median([b[3] for b in mid]))
            cab = [b[0] for b in row if abs(b[2] - rw) <= .3 * rw + 2 and abs(b[3] - rh) <= .3 * rh + 2 and (b[0] - xT) / L < .95]   # not the cockpit windows
            prof['win'] = [round(float(k[0]), 6), round(float(k[1]), 2)]; prof['win1'] = round((max(cab) - xT) / L, 4); prof['winH'] = round(rh, 1)
            print(t, 'windows', len(row), 'win1', prof['win1'], 'h', round(rh))
        else:
            print(t, 'no window row', len(bl))
    # --- wing outline for the lights (fixed wing)
    if not heli:
        cs, _ = cv2.findContours(biggest(WG > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        c = max(cs, key=cv2.contourArea); c = cv2.approxPolyDP(c, 3, True)[:, 0, :]
        pts = [(int(x), int(y)) for x, y in c]
        if sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) < 0: pts = pts[::-1]
        i0 = min(range(len(pts)), key=lambda i: (pts[i][1], pts[i][0])); pts = pts[i0:] + pts[:i0]     # tip first, clockwise
        shapes[t] = {'wing': pts}
    (PM / f'{t}.json').write_text(json.dumps(prof, separators=(',', ':')))
    # --- grow the fin mask (seam + dorsal fillet) in a temp tree, then the paint masks
    root = Path.cwd(); gt = Path(tempfile.mkdtemp())
    (gt / 'tools/tailMasksSrc').mkdir(parents=True); (gt / 'admin/aircraft/tailMasks').mkdir(parents=True); (gt / 'admin/aircraft/paintMasks').mkdir(parents=True)
    shutil.copy(root / 'tools/tailMasksSrc' / f'{t}.png', gt / 'tools/tailMasksSrc'); shutil.copy(AC / f'{t}.png', gt / 'admin/aircraft')
    shutil.copy(AC / 'tailMasks' / f'{t}.json', gt / 'admin/aircraft/tailMasks'); shutil.copy(PM / f'{t}.json', gt / 'admin/aircraft/paintMasks')
    subprocess.run([sys.executable, str(root / 'tools/tailMaskGrow.py')], check=True, cwd=gt, stdout=subprocess.DEVNULL)
    shutil.copy(gt / 'admin/aircraft/tailMasks' / f'{t}.png', AC / 'tailMasks' / f'{t}.png')
    tailG = np.asarray(Image.open(AC / 'tailMasks' / f'{t}.png').convert('L')).astype(np.float32) / 255
    save_l(F * (1 - tailG), PM / f'{t}_fuselage.png'); save_l(EN, PM / f'{t}_engine.png'); save_l(ST * (1 - tailG), PM / f'{t}_stab.png')
    print(t, 'ok', xT, xN)

# lights for the fixed-wing types (addLights reads tools/paintShapesAi.py)
sp.write_text('"""Wing outlines of the draft base models (derived from the package masks by importDraftMasks.py): only used for the lights."""\nTYPES_AI = ' + json.dumps(shapes, separators=(',', ':')) + '\n')
fixed = [t for t in ONLY if t not in HELI]
if fixed:
    env = dict(os.environ, ONLY=','.join(fixed))
    subprocess.run([sys.executable, 'tools/addLights.py'], check=True, env=env, stdout=subprocess.DEVNULL)
