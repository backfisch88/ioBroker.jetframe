#!/usr/bin/env python3
"""KLM / KLM Cityhopper fin: lettering reads KML (K-M-L), both sides. Run in the project root after fixFins17.py. Idempotent."""
import re, sys
import numpy as np
sys.path.insert(0, 'tools')
from fixFins17 import D, split, raster, writeB, W, H

def shift(path, dx):
    return re.sub(r'(M|L)(-?[\d.]+) (-?[\d.]+)', lambda m: f'{m.group(1)}{float(m.group(2)) + dx:.1f} {m.group(3)}', path)

def main():
    for c in ('klm', 'klc'):
        a = (D / f'auto-{c}.svg').read_text()
        head, rect, rest = split(a)
        m = re.match(r'<g transform="([^"]*)">(.*)</g>$', rest, re.S)
        els = re.findall(r'<(?:path|circle)\b[^>]*?/>', m.group(2))
        if 'data-kml' in m.group(2): print(c, 'already KML'); continue
        sty = re.search(r'(fill="[^"]*" fill-rule="[^"]*" stroke="[^"]*" stroke-width="[^"]*" stroke-linejoin="[^"]*")', els[0]).group(1)
        dM = re.search(r' d="([^"]*)"', els[0]).group(1).strip()
        dKL = re.search(r' d="([^"]*)"', els[1]).group(1).strip()
        dK, dL = [x.strip() for x in re.split(r'(?=M)', dKL) if x.strip()]
        assert dK.startswith('M248.2') and dL.startswith('M237.7')
        g = 6.0
        wM = 182.8 - 102.2; wL = 240.1 - 191.4
        dxL = 102.2 - 191.4; dxM = (102.2 + wL + g) - 102.2; dxK = (102.2 + wL + g + wM + g) - 242.9
        mk = lambda d: f'<path d="{d}" {sty}/>'
        logo = (f'<g data-kml="1">' + mk(shift(dL, dxL)) + mk(shift(dM, dxM)) + mk(shift(dK, dxK)) + '</g>' + ''.join(els[2:]))
        wrapped = f'<g transform="{m.group(1)}">{logo}</g>'
        (D / f'auto-{c}.svg').write_text(head + '<g clip-path="url(#tailClip)">' + rect + wrapped + '</g></svg>')
        L = raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{wrapped}</svg>')
        xs = np.nonzero(L)[1]; cx = (xs.min() + xs.max()) / 2
        writeB(c, (D / f'auto-{c}.svg').read_text(), f'<g transform="translate({2 * cx:.2f} 0) scale(-1 1)">{wrapped}</g>')
        print(c, 'KML written')

if __name__ == '__main__':
    main()
