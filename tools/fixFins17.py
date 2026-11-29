#!/usr/bin/env python3
"""Wave 17 fin/index fixes. Run in the project root after fixFins14.py. Idempotent (every step rewrites from the current A file).
- index.json: no source note, CA -> Air China, LATAM names unified, IATA codes follow the improved ICAO fin
- NAC / SBI: wordmark moved/scaled to sit fully inside the fin (A and port side)
- RBA: small black crest remnant removed
- JBU / JJA: port side rebuilt as a true mirror, only the lettering is counter-mirrored at its own centre
"""
import re, io, json
import numpy as np
import cairosvg
from PIL import Image
from pathlib import Path

D = Path('admin/aircraft/tails')
W, H = 514, 462


def raster(svg):
    im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=W, output_height=H))).convert('RGBA')
    return np.array(im)[:, :, 3] > 128


def split(a):
    head, body = a.split('<g clip-path="url(#tailClip)">', 1)
    body = body.rsplit('</g></svg>', 1)[0]
    rect = re.match(r'<rect[^>]*/>', body).group(0)
    return head, rect, body[len(rect):]


def writeB(c, a, innerBody):
    head, _, _ = split(a)
    hb = head.replace('fin after measured colours: ', 'fin after measured colours: ', 1)
    hb = re.sub(r'(aria-label="[^"]*?)"', lambda m: m.group(1) + ' (port side)"', hb, count=1) if '(port side)' not in hb else hb
    rect = split(a)[1]
    (D / f'auto-{c}-b.svg').write_text(hb + '<g transform="translate(514 0) scale(-1 1)"><g clip-path="url(#tailClip)">' + rect + innerBody + '</g></g></svg>')


def finMask(a):
    clip = re.search(r'<clipPath id="tailClip">(.*?)</clipPath>', a, re.S).group(1)
    return raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{clip.replace("<path", "<path fill=\"#000\"")}</svg>')


def fitLogo(c, margin=13):
    a = (D / f'auto-{c}.svg').read_text()
    head, rect, rest = split(a)
    rest = re.sub(r'^<g id="fit17" transform="[^"]*">(.*)</g>$', r'\1', rest, flags=re.S)     # undo an earlier fit
    inner = rest
    test = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{inner}</svg>'
    L = raster(test)
    ys, xs = np.nonzero(L)
    sel = np.random.RandomState(0).choice(len(xs), min(len(xs), 6000), replace=False)
    px, py = xs[sel].astype(float), ys[sel].astype(float)
    cx, cy = xs.mean(), ys.mean()
    fin = finMask(a)
    from scipy.ndimage import distance_transform_edt
    dist = distance_transform_edt(fin)
    best = None
    for s in np.arange(1.0, 0.55, -0.02):
        cands = []
        for dx in range(-70, 71, 2):
            for dy in range(-50, 51, 2):
                qx = np.round(cx + s * (px - cx) + dx).astype(int); qy = np.round(cy + s * (py - cy) + dy).astype(int)
                if qx.min() < 0 or qy.min() < 0 or qx.max() >= W or qy.max() >= H: continue
                if dist[qy, qx].min() >= margin: cands.append((dx * dx + dy * dy, dx, dy))
        if cands:
            _, dx, dy = min(cands); best = (s, dx, dy); break
    s, dx, dy = best
    tx, ty = cx * (1 - s) + dx, cy * (1 - s) + dy
    wrapped = f'<g id="fit17" transform="matrix({s:.4f} 0 0 {s:.4f} {tx:.2f} {ty:.2f})">{inner}</g>'
    (D / f'auto-{c}.svg').write_text(head + '<g clip-path="url(#tailClip)">' + rect + wrapped + '</g></svg>')
    bx = (xs.min() + xs.max()) / 2
    ncx = bx * s + tx                                # new horizontal bbox centre of the wordmark
    # port side: true mirror position, wordmark counter-mirrored around its own centre
    a2 = (D / f'auto-{c}.svg').read_text()
    writeB(c, a2, f'<g transform="translate({2 * ncx:.2f} 0) scale(-1 1)">{wrapped}</g>')
    print(c, 'fit scale %.2f shift %d,%d' % (s, dx, dy))


def fixRba():
    a = (D / 'auto-rba.svg').read_text()
    head, rect, rest = split(a)
    m = re.match(r'<g transform="([^"]*)">(.*)</g>$', rest, re.S)
    paths = re.findall(r'<path\b[^>]*?/>', m.group(2))
    paths = [p for p in paths if not p.startswith('<path d="M158.5 164.5')]     # crest remnant
    assert len(paths) == 2, len(paths)
    wrapped = f'<g transform="{m.group(1)}">' + ''.join(paths) + '</g>'
    (D / 'auto-rba.svg').write_text(head + '<g clip-path="url(#tailClip)">' + rect + wrapped + '</g></svg>')
    L = raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{wrapped}</svg>')
    cx = (np.nonzero(L)[1].min() + np.nonzero(L)[1].max()) / 2
    writeB('rba', (D / 'auto-rba.svg').read_text(), f'<g transform="translate({2 * cx:.2f} 0) scale(-1 1)">{wrapped}</g>')
    print('rba crest removed')


def fixText(c):
    a = (D / f'auto-{c}.svg').read_text()
    head, rect, rest = split(a)
    def wrap(m):
        t = m.group(0); cx = float(re.search(r'translate\(([-\d.]+) ', t).group(1))
        return f'<g transform="translate({2 * cx:.2f} 0) scale(-1 1)">{t}</g>'
    if c == 'jbu':      # a little smaller so the lettering clears the trailing edge
        a = a.replace('font-size="80" textLength="253"', 'font-size="73" textLength="232"').replace('translate(232.8 336.3)', 'translate(222 336.3)')
        (D / f'auto-{c}.svg').write_text(a); rest = split(a)[2]
    body = re.sub(r'<text\b.*?</text>', wrap, rest, flags=re.S)
    writeB(c, a, body)
    print(c, 'port side rebuilt')


def main():
    idxp = D / 'index.json'
    j = json.loads(idxp.read_text()); air = j['airlines']
    air['CA'] = dict(air['CCA'])                                   # IATA CA = Air China (was Dalian)
    for k in ('LAP', 'LPE'): air[k]['name'] = 'LATAM Airlines'
    for k, icao in {'EK': 'UAE', 'D7': 'XAX', 'VA': 'VOZ', 'MC': 'RCH', '4O': 'MNE', 'PQ': 'SQP'}.items():
        air[k] = dict(air[icao]); air[k]['name'] = air[icao]['name']
    air['TAM'] = dict(air['LAN'], name='LATAM Airlines Brasil')       # same fin as the other LATAM airlines
    idxp.write_text(json.dumps({'airlines': air}, ensure_ascii=False, separators=(',', ':')))
    for c in ('nac', 'sbi'): fitLogo(c)
    fixRba()
    for c in ('jbu', 'jja'): fixText(c)
    print('index.json: source removed, CA -> Air China')


if __name__ == '__main__':
    main()
