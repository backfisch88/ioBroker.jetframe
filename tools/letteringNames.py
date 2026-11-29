#!/usr/bin/env python3
"""Reads what is actually written on the fuselage of the reference side views (OCR) and keeps the wording that matches the airline name.
usage: python3 tools/letteringNames.py <referenceLibraryDir> <airlines.jsonl>   ->  tools/letteringNames.json  {ICAO: text}
Only the matched wording is stored (a few letters per airline); airlines whose lettering cannot be read fall back to the short brand name in autoLivery.py."""
import sys, json, re, difflib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pytesseract
from PIL import Image
HERE = Path(__file__).parent
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], 'admin/aircraft/tails']
sys.path.insert(0, str(HERE))
import autoLivery as A, segLib as S

def alnum(s): return re.sub(r'[^a-z0-9]', '', s.lower())

def words(img):
    d = pytesseract.image_to_data(img, config='--psm 11', output_type=pytesseract.Output.DICT)
    return [(t.strip(), float(c), (l, tp, w, h)) for t, c, l, tp, w, h in zip(d['text'], d['conf'], d['left'], d['top'], d['width'], d['height']) if t.strip() and float(c) > 35 and len(alnum(t)) >= 2]

def spaced(text, name):
    # the reference shows the wording with its word gaps: restore them when OCR returned the words run together
    if ' ' in text: return text
    for cand in candidates(name):
        if ' ' in cand and alnum(cand) == alnum(text):
            return cand.upper() if text.isupper() else cand.lower() if text.islower() else cand
    return text

# wording checked by eye on the aircraft where OCR could not read it (stylised or non-latin lettering)
MANUAL = {'MBU': 'marabu', 'AIQ': 'AirAsia', 'AXM': 'AirAsia', 'FFT': 'FRONTIER', 'WZZ': 'Wizz', 'POE': 'PORTER', 'AFL': 'AEROFLOT', 'SBI': 'S7 Airlines', 'EZY': 'easyJet', 'EZS': 'easyJet', 'EJU': 'easyJet Europe'}

def candidates(name):
    w = [x for x in re.split(r'\s+', name.strip()) if x]
    c = {name, ' '.join(w), w[0]}
    if len(w) >= 2: c.add(' '.join(w[:-1])); c.add(' '.join(w[:2]))
    c.add(''.join(w))
    return [x for x in c if len(alnum(x)) >= 3]

def one(code):
    try:
        e = A.pick(code)
        if not e: return code, None
        res = A.analyse(e['path']); g = res['geo']; a = g['a']; x0, x1, yt, yb = g['x0'], g['x1'], g['yt'], g['yb']; h = yb - yt
        crop = a[max(0, yt - int(.04 * h)):yt + int(.62 * h), x0:x0 + int(.72 * (x1 - x0)), :3].astype('uint8')
        im = Image.fromarray(crop); big = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
        outs = words(big.convert('L'))
        px = np.asarray(big).reshape(-1, 3).astype(float)
        cen = S.palette(px[::7], 5, 50)
        arr = np.asarray(big).astype(float)
        for cc in cen:
            m = np.sqrt(((arr - cc) ** 2).sum(-1)) < 60
            if 0.004 < m.mean() < 0.5:
                outs += words(Image.fromarray(np.where(m, 0, 255).astype('uint8')))
        toks = [t for t, _, _ in outs]; boxes = [b for _, _, b in outs]
        name = A.air[code]['airline_name'] or code
        best = (0, None, None, 0, None)
        for n in (1, 2, 3):
            for i in range(len(toks) - n + 1):
                for sep in ('', ' '):
                    tok = sep.join(toks[i:i + n]); ta = alnum(tok)
                    if len(ta) < 3: continue
                    for cand in candidates(name):
                        r = difflib.SequenceMatcher(None, ta, alnum(cand)).ratio()
                        if r >= .8 and (len(alnum(cand)), r) > (best[3], best[0]): best = (r, tok, cand, len(alnum(cand)), boxes[i:i + n])
        if best[0] >= .8:
            tok, cand = best[1], best[2]
            tok = re.sub(r'\.(com|net|org)\b.*$', '', tok, flags=re.I).strip(' .,-_|')
            if difflib.SequenceMatcher(None, alnum(tok), alnum(cand)).ratio() >= .85 and tok.isupper(): text = cand.upper()
            elif tok.islower(): text = cand.lower()
            else: text = cand
            bx = best[4]; l_ = min(b[0] for b in bx) / 3; t_ = min(b[1] for b in bx) / 3; r_ = max(b[0] + b[2] for b in bx) / 3; b_ = max(b[1] + b[3] for b in bx) / 3
            L = x1 - x0; y0c = max(0, yt - int(.04 * h)); ink = b_ - t_
            cap = ink / (1.28 if re.search(r'[gjpqy]', tok) else 1.0)            # box = ink: descenders (g j p q y) extend below the baseline
            basey = b_ - (0.28 * cap if re.search(r'[gjpqy]', tok) else 0)
            box = dict(xc=round(1 - (l_ + r_) / 2 / L, 4), w=round((r_ - l_) / L, 4), cap=round(cap / h, 4), base=round((y0c + basey - yt) / h, 4))
            return code, (spaced(text, name), box)
        return code, None
    except Exception as ex:
        return code, None

if __name__ == '__main__':
    codes = [c for c in sorted(A.by) if len(c) == 3 and c in A.air and A.pick(c)]
    out = {}; boxes = {}
    with Pool(2) as p:
        for i, (c, t) in enumerate(p.imap_unordered(one, codes, chunksize=8)):
            if t: out[c] = t[0]; boxes[c] = t[1]
            if i % 100 == 0: print(i, len(out), flush=True)
    out.update(MANUAL)
    (HERE / 'letteringNames.json').write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=0))
    (HERE / 'letteringBoxes.json').write_text(json.dumps(boxes, sort_keys=True, indent=0))      # where the wording sits on the reference: centre / width / capital height / baseline as fractions of fuselage length / height
    print('done', len(out), 'of', len(codes))
