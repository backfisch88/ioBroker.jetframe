#!/usr/bin/env python3
"""The draft imports take the belly profile from the fuselage mask only; under wings and nacelles that is 100+ px above the lowest point of the aircraft
(747: 464 vs 575). The older types use the lowest silhouette point (gear anchor, v scale of the paint zones), so this raises the profile to the
median-smoothed alpha bottom of the model. usage: python3 tools/fixBelly.py TYPE...   (project root)"""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as ndi
for t in sys.argv[1:]:
    p = Path('admin/aircraft/paintMasks') / f'{t}.json'; j = json.loads(p.read_text())
    al = np.asarray(Image.open(Path('admin/aircraft') / f'{t}.png').split()[-1]) > 128
    ab = np.array([np.nonzero(al[:, int(q[0])])[0].max() if al[:, int(q[0])].any() else q[1] for q in j['bottom']], float)
    ab = ndi.median_filter(ab, size=11, mode='nearest')
    b = np.array([q[1] for q in j['bottom']], float); new = np.maximum(b, ab); ch = int((new > b).sum())
    for q, v in zip(j['bottom'], new): q[1] = int(round(v))
    p.write_text(json.dumps(j, separators=(',', ':')))
    print(t, 'raised', ch, 'max', int((new - b).max()))
