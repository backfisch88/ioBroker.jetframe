#!/usr/bin/env python3
"""QA: compares every generated fin (admin/aircraft/tails/<file>.svg) with the reference tail picture of the airline and ranks the airlines by difference.
usage: python3 tools/qaTails.py <referenceLibraryDir> <airlines.jsonl> [outDir]    -> qaTails.json {code: score}, contact sheets of the worst in outDir"""
import sys, json, io
from pathlib import Path
import numpy as np, cairosvg
from PIL import Image
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path('/tmp/qa')
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], 'admin/aircraft/tails']
sys.path.insert(0, str(Path(__file__).parent))
import autoLivery as A
D = Path('admin/aircraft/tails'); N = 64

def prep(im):
    im = im.convert('RGBA'); a = np.asarray(im)[..., 3] > 128
    ys, xs = np.where(a)
    if len(xs) < 100: return None
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    return im.resize((N, N), Image.LANCZOS)

def score(code, file):
    tl = [t for t in A.by.get(code, []) if t['type'] == 'TAIL']
    if not tl: return None, None, None
    ref = Image.open(A.LIB / tl[0]['path']).convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
    png = cairosvg.svg2png(url=str(D / file), output_width=400)
    new = Image.open(io.BytesIO(png))
    r, n = prep(ref), prep(new)
    if r is None or n is None: return None, ref, new
    ra, na = np.asarray(r).astype(float), np.asarray(n).astype(float)
    m = (ra[..., 3] > 128) & (na[..., 3] > 128)
    if m.sum() < 200: return 99., ref, new
    d = np.abs(ra[..., :3] - na[..., :3]).mean(-1)[m]
    return float(d.mean()), ref, new

if __name__ == '__main__':
    idx = json.loads((D / 'index.json').read_text())['airlines']
    seen, res = {}, {}
    for c, v in sorted(idx.items()):
        f = v.get('file')
        if not f or f in seen: continue
        seen[f] = c
        if len(c) != 3 and any(len(k) == 3 and idx[k].get('file') == f for k in idx): c = next(k for k in idx if len(k) == 3 and idx[k].get('file') == f)
        s, _, _ = score(c, f)
        if s is not None: res[c] = (s, f)
    (Path('tools') / 'qaTails.json').write_text(json.dumps({k: round(v[0], 1) for k, v in res.items()}, sort_keys=True))
    worst = sorted(res.items(), key=lambda t: -t[1][0])
    print(len(res), 'compared; median', np.median([v[0] for v in res.values()]))
    OUT.mkdir(exist_ok=True, parents=True)
    from PIL import ImageDraw
    per = 24
    for sh in range(0, min(len(worst), 120), per):
        W = Image.new('RGB', (6 * 260, 4 * 250), (215, 220, 228)); d = ImageDraw.Draw(W)
        for i, (c, (s, f)) in enumerate(worst[sh:sh + per]):
            _, ref, new = score(c, f)
            x, y = (i % 6) * 260, (i // 6) * 250
            r2 = ref.copy(); r2.thumbnail((120, 200)); n2 = new.copy(); n2.thumbnail((120, 200))
            W.paste(r2, (x + 4, y + 20), r2); W.paste(n2, (x + 130, y + 20), n2)
            d.text((x + 4, y + 2), f'{c} {s:.0f} {A.air.get(c, {}).get("airline_name", "")[:22]}', fill='black')
        W.save(OUT / f'worst{sh // per}.png')
