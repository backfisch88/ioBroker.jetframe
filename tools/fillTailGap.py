#!/usr/bin/env python3
"""Fills the unpainted strip between the fin and the fuselage mask (fin root fairing) and the rear tip into the fuselage paint mask.
usage: python3 tools/fillTailGap.py TYPE...   (project root; Beluga ST/XL)"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as ndi
A = Path('admin/aircraft')
def m(p):
    i = Image.open(p); return np.asarray(i.split()[-1] if i.mode == 'RGBA' else i.convert('L')) > 40
for t in sys.argv[1:]:
    al = np.asarray(Image.open(A / f'{t}.png').split()[-1]) > 128
    fu, tl, st, en = m(A / 'paintMasks' / f'{t}_fuselage.png'), m(A / 'tailMasks' / f'{t}.png'), m(A / 'paintMasks' / f'{t}_stab.png'), m(A / 'paintMasks' / f'{t}_engine.png')
    H, W = al.shape; add = np.zeros_like(al)
    xs = np.nonzero(tl.any(0))[0]; xe = int(xs.max()) + 6
    for x in range(int(xs.min()), xe):
        ft, fb = np.nonzero(tl[:, x])[0], np.nonzero(fu[:, x])[0]
        if len(ft) and len(fb) and fb.min() > ft.max(): add[ft.max() + 1:fb.min(), x] = True
    free = al & ~fu & ~tl & ~st & ~en
    near = ndi.binary_dilation(fu | add, iterations=10)
    box = np.zeros_like(al); box[:, :xe] = True
    add |= free & near & box
    add &= al & ~st & ~en & ~tl
    new = fu | add
    Image.fromarray((new * 255).astype(np.uint8), 'L').save(A / 'paintMasks' / f'{t}_fuselage.png', optimize=True)
    print(t, 'added px', int(add.sum()))
