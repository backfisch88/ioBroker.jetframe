#!/usr/bin/env python3
"""Adds the ink colour of the lettering to letteringBoxes.json (measured inside the box on the reference side view).
usage: python3 tools/letteringColors.py <referenceLibraryDir> <airlines.jsonl>"""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], 'admin/aircraft/tails']
sys.path.insert(0, str(HERE))
import autoLivery as A

box = json.loads((HERE / 'letteringBoxes.json').read_text()); n = 0
for code, b in box.items():
    try:
        e = A.pick(code); res = A.analyse(e['path']); g = res['geo']; a = g['a']; x0, x1, yt, yb = g['x0'], g['x1'], g['yt'], g['yb']; L = x1 - x0; h = yb - yt
        cx = x0 + (1 - b['xc']) * L; hw = b['w'] * L / 2
        ya, yb2 = int(yt + (b['base'] - b['cap']) * h), int(yt + b['base'] * h)
        px = a[max(0, ya):yb2 + 1, int(cx - hw):int(cx + hw) + 1]
        al = px[..., 3] > 200; rgb = px[..., :3][al]
        if len(rgb) < 40: continue
        bg = np.median(rgb, 0); d = np.sqrt(((rgb - bg) ** 2).sum(1))
        far = rgb[d >= np.percentile(d, 85)]; ink = far[np.sqrt(((far - bg) ** 2).sum(1)) > 70]
        if len(ink) < 8: continue
        c = np.median(ink, 0); b['col'] = '#%02X%02X%02X' % tuple(int(v) for v in c); n += 1
        # capital height / baseline from the rows that really carry ink (the OCR box may include logo parts, descenders or neighbouring lines)
        r0, r1 = int(max(0, ya - .08 * h)), int(yb2 + .08 * h)
        reg = a[r0:r1 + 1, int(cx - hw):int(cx + hw) + 1]
        ms = (np.sqrt(((reg[..., :3] - c) ** 2).sum(-1)) < 60) & (reg[..., 3] > 200)
        rows = ms.sum(1)
        if rows.max() >= 6:
            k = int(rows.argmax()); thr = .3 * rows.max(); t0 = k; t1 = k
            while t0 > 0 and rows[t0 - 1] >= thr: t0 -= 1
            while t1 < len(rows) - 1 and rows[t1 + 1] >= thr: t1 += 1
            if t1 - t0 >= 5: b['cap'] = round((t1 - t0 + 1) / h, 4); b['base'] = round((r0 + t1 + 1 - yt) / h, 4)
    except Exception as ex_: pass
(HERE / 'letteringBoxes.json').write_text(json.dumps(box, sort_keys=True, indent=0))
print('colours for', n, 'of', len(box))
