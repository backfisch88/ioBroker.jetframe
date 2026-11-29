#!/usr/bin/env python3
"""Traced wordmarks that came out mirrored (reference tail was flipped): re-reflect the wordmark elements along their reading axis. Run in the project root; idempotent via fixedMirror.json."""
import re, json
import numpy as np
from pathlib import Path
D = Path('admin/aircraft/tails')
SEL = {'klm': 'all', 'klc': 'all', 'nac': 'all', 'nca': 'all', 'sas': 'all', 'sbi': 'all', 'rba': 'all', 'vjc': list(range(1, 8))}   # indices of the wordmark elements behind the background rect
AXIS = {'sbi': (1.0, 0.0), 'rba': (1.0, 0.0)}      # wordmarks whose principal axis is not the reading direction: flip left-right
ROTATED = {'vjc'}      # strongly rotated wordmarks: the port side needs the mirrored reading line, not just a shifted copy
SCALE = {'vjc': 0.78}      # long wordmarks get a little smaller so they stay inside the visible fin
ELS = re.compile(r'<(?:path|circle)\b[^>]*?/>')
def pts(el):
    if el.startswith('<circle'): return [(float(re.search(r'cx="([^"]+)"', el).group(1)), float(re.search(r'cy="([^"]+)"', el).group(1)))]
    n = [float(x) for x in re.findall(r'-?\d+\.?\d*', re.search(r' d="([^"]*)"', el).group(1))]
    return list(zip(n[0::2], n[1::2]))
def main():
    done = json.loads((D.parent.parent.parent / 'tools' / 'fixedMirror.json').read_text()) if (Path('tools') / 'fixedMirror.json').exists() else {}
    for c, sel in SEL.items():
        if done.get(c): continue
        a = (D / f'auto-{c}.svg').read_text(); b = (D / f'auto-{c}-b.svg').read_text()
        head, body = a.split('<g clip-path="url(#tailClip)">', 1)
        body = body.rsplit('</g></svg>', 1)[0]
        rect = re.match(r'<rect[^>]*/>', body).group(0); rest = body[len(rect):]
        els = ELS.findall(rest); assert ''.join(els) == rest, c
        idx = list(range(len(els))) if sel == 'all' else sel
        logo = [els[i] for i in idx]; bgs = [e for i, e in enumerate(els) if i not in idx]
        P = np.array([p for e in logo for p in pts(e)]); cen = P.mean(0); u = np.array(AXIS[c]) if c in AXIS else np.linalg.eigh(np.cov((P - cen).T))[1][:, -1]
        M = (np.eye(2) - 2 * np.outer(u, u)) * (SCALE.get(c, 1.0)); t = cen - M @ cen                               # reflection across the line perpendicular to the reading axis, through the wordmark's centre
        mat = f'matrix({M[0,0]:.5f} {M[1,0]:.5f} {M[0,1]:.5f} {M[1,1]:.5f} {t[0]:.2f} {t[1]:.2f})'
        L = f'<g transform="{mat}">' + ''.join(logo) + '</g>'
        (D / f'auto-{c}.svg').write_text(head + '<g clip-path="url(#tailClip)">' + rect + ''.join(bgs) + L + '</g></svg>')
        tv = [g for g in re.findall(r'<g transform="translate\((-?[\d.]+) 0\) scale\(-1 1\)">', b)][-1]
        hb = b.split('<g transform="translate(514 0) scale(-1 1)">', 1)[0]
        if c in ROTATED:
            Mx = np.array([[-1, 0, 514], [0, 1, 0], [0, 0, 1.0]]); cf = Mx @ np.array([cen[0], cen[1], 1.0])
            up = np.array([-u[0], u[1]]); Rm = np.eye(2) - 2 * np.outer(up, up); Ra = np.eye(3); Ra[:2, :2] = Rm; Ra[:2, 2] = cf[:2] - Rm @ cf[:2]
            Q = Mx @ Ra @ Mx
            q = f'matrix({Q[0,0]:.5f} {Q[1,0]:.5f} {Q[0,1]:.5f} {Q[1,1]:.5f} {Q[0,2]:.2f} {Q[1,2]:.2f})'
            inner = f'<g transform="{q}">' + L + '</g>'
        else:
            inner = f'<g transform="translate({tv} 0) scale(-1 1)">' + L + '</g>'
        (D / f'auto-{c}-b.svg').write_text(hb + '<g transform="translate(514 0) scale(-1 1)"><g clip-path="url(#tailClip)">' + rect + ''.join(bgs) + inner + '</g></g></svg>')
        done[c] = True
    Path('tools/fixedMirror.json').write_text(json.dumps(done))
    print('mirrored wordmarks fixed:', sorted(done))
if __name__ == '__main__': main()
