#!/usr/bin/env python3
"""Livery wave 8: measure colours/bands/lettering from a reference side view and write JetFrame zones + an own, generic fin.
The reference images are only measured (numbers), nothing of them is copied or shipped; the fin motif is an own, generic shape.
usage: python3 tools/autoLivery.py <referenceLibraryDir> <airlines.jsonl> [adminTailsDir] [--only CODE,CODE]"""
import sys, json, re, math, hashlib, collections
import numpy as np
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from tailLib import sideA, sideB, rect, dband, star, ring
import segLib

LIB, AIRJ = Path(sys.argv[1]), Path(sys.argv[2])
D = Path(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else Path('admin/aircraft/tails')
ONLY = None; FORCE = set()
if '--force' in sys.argv: FORCE = set(sys.argv[sys.argv.index('--force') + 1].split(','))
if '--only' in sys.argv: ONLY = set(sys.argv[sys.argv.index('--only') + 1].split(','))
BODY = re.compile(r'^(A3\d\d|A2\dN|A1\d\d|A35K|A359|A388|A339|B7\d\d|B3\dM|B38M|B39M|B78X|B77[LW]|E1\d\d|E[27]\d+[LS]?|E19|E29|BCS\d|CRJ\d|AT\d\d|DH8[A-D]|SF34|MD\d\d|F100|SU95|B190|T204|A22\d)$')
PREF = ['A320', 'A20N', 'A321', 'A21N', 'B738', 'B38M', 'A319', 'A359', 'A333', 'B789', 'B788', 'B77W', 'B772', 'A332', 'E190', 'E75L']
ent = [json.loads(l) for l in open(LIB / 'library/generations/1.0.37/index.jsonl')]
by = collections.defaultdict(list)
for e in ent: by[e['airline']].append(e)
air = {}
for l in open(AIRJ):
    r = json.loads(l)
    if r.get('icao'): air[r['icao']] = r

def pick(code):
    L = [e for e in by.get(code, []) if BODY.match(e['type'])]
    for t in PREF:
        for e in L:
            if e['type'] == t: return e
    return L[0] if L else None

def hexc(c): return '#%02X%02X%02X' % tuple(int(round(v)) for v in c)
def dist(a, b): return float(np.sqrt(((np.asarray(a, float) - np.asarray(b, float)) ** 2).sum(-1)))
def sat(c): c = np.asarray(c, float); return float(c.max() - c.min())
def near_white(c): return min(c) > 205 and sat(c) < 40
def nice(c):                                           # pull near-greys of the white body to white
    return '#FFFFFF' if near_white(c) else hexc(c)

def analyse(path):
    im = Image.open(LIB / path).convert('RGBA'); a = np.asarray(im).astype(float)
    m = a[..., 3] > 140; H, W = m.shape
    ys, xs = np.where(m)
    if len(xs) < 2000: return None
    x0, x1 = xs.min(), xs.max(); top = np.array([np.where(m[:, x])[0].min() if m[:, x].any() else H for x in range(W)])
    if np.argmin(top) < (x0 + x1) / 2: a = a[:, ::-1]; m = m[:, ::-1]; top = top[::-1]         # nose to the left
    L = x1 - x0
    cols = lambda f: range(int(x0 + f * L), int(x0 + (f + 0.02) * L))
    yt = int(np.median([top[x] for f in (0.10, 0.2, 0.3, 0.5, 0.6, 0.7) for x in cols(f)]))
    yb = int(np.median([np.where(m[:, x])[0].max() for f in (0.08, 0.12, 0.18, 0.24) for x in cols(f)]))
    h = yb - yt
    if h < 30: return None
    rgb = a[..., :3]
    # body colour: upper band over the windows, forward half
    samp = rgb[yt + int(.05 * h):yt + int(.28 * h), int(x0 + .1 * L):int(x0 + .6 * L)].reshape(-1, 3)
    q = (samp // 24).astype(int); key, cnt = collections.Counter(map(tuple, q)).most_common(1)[0]
    sel = samp[(q == key).all(1)]; base = sel.mean(0)
    # fin colours
    fin = rgb[max(0, int(yt - .9 * h)):yt, int(x0 + .86 * L):x1 + 1]; fm = m[max(0, int(yt - .9 * h)):yt, int(x0 + .86 * L):x1 + 1]
    fp = fin[fm]
    fcol = collections.Counter(map(tuple, (fp // 20).astype(int))).most_common(6) if len(fp) else []
    def colmean(k): s = fp[(fp // 20 == np.array(k)).all(1)]; return s.mean(0)
    fins = []
    for k, c in fcol:
        mc = colmean(k)
        if all(dist(mc, f) > 60 for f in fins): fins.append(mc)
    # lower / upper coverage
    cx = [x0 + (i + .5) / 24 * L for i in range(1, 24)]
    lum = lambda p: 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]
    def covered(p): return dist(p, base) > 55 and (sat(p) > 38 or abs(lum(p) - lum(base)) > 85)
    def cover(down):
        out = []; colour = []
        for i, x in enumerate(cx):
            f = (i + 1) / 24; x = int(x)
            if .34 < f < .64: out.append(np.nan); colour.append(None); continue          # wing / engine region: interpolated
            y = yb - 3 if down else yt + 3; n = 0; st = -1 if down else 1; cs = []
            while yt <= y <= yb and n < h:
                p = rgb[y, x]
                if m[y, x] and covered(p): n += 1; cs.append(p); y += st; continue
                break
            out.append(n / h); colour.append(np.mean(cs, 0) if cs else None)
        o = np.array(out); ok = ~np.isnan(o)
        o = np.interp(np.arange(len(o)), np.where(ok)[0], o[ok])
        for _ in range(2): o = np.array([np.median(o[max(0, j - 1):j + 2]) for j in range(len(o))])
        o[o < .08] = 0
        for j in range(len(colour)):
            if colour[j] is None:
                nb = [colour[k] for k in range(max(0, j - 3), min(len(colour), j + 4)) if colour[k] is not None]
                colour[j] = np.mean(nb, 0) if nb else None
        return o, colour
    lowc, lowcol = cover(True); upc, upcol = cover(False)
    # cheatlines: rows below the windows with a saturated colour across a long run
    lines = []
    rows = range(yt + int(.40 * h), yt + int(.85 * h))
    for y in rows:
        seg = rgb[y, int(x0 + .12 * L):int(x0 + .6 * L)]; ok = (np.sqrt(((seg - base) ** 2).sum(1)) > 70) & ((seg.max(1) - seg.min(1)) > 45)
        if ok.mean() > .55: lines.append((y, seg[ok].mean(0)))
    # engine
    eng = rgb[yb + 2:yb + int(.4 * h), int(x0 + .38 * L):int(x0 + .48 * L)]; em = m[yb + 2:yb + int(.4 * h), int(x0 + .38 * L):int(x0 + .48 * L)]
    ec = eng[em].mean(0) if em.sum() > 50 else None
    # lettering: strongest non-base colour in the forward upper band
    band = rgb[yt + int(.08 * h):yt + int(.36 * h), int(x0 + .08 * L):int(x0 + .62 * L)]; bm = (np.sqrt(((band - base) ** 2).sum(-1)) > 90)
    tx = None
    if bm.sum() > 60:
        pts = band[bm]; q2 = (pts // 32).astype(int); cm = collections.Counter(map(tuple, q2)).most_common(2); tcs = [pts[(q2 == np.array(k)).all(1)].mean(0) for k, _ in cm]
        tc = min(tcs, key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]) if near_white(base) else tcs[0]
        sel2 = np.zeros_like(bm); sel2 = (np.sqrt(((band - tc) ** 2).sum(-1)) < 50)
        cc = np.where(sel2.sum(0) > 2)[0]
        if len(cc) > 8:
            lo, hi = np.percentile(cc, [3, 97]); tx = (tc, (lo + hi) / 2 / L + .08 + 0.0, (hi - lo) / L)
    return dict(base=base, fins=fins, low=lowc, lowcol=lowcol, up=upc, upcol=upcol, lines=lines, eng=ec, text=tx, h=h, geo=dict(rgb=rgb, m=m, x0=int(x0), x1=int(x1), yt=yt, yb=yb, top=top, a=a))

MOTIFS = ['ring', 'chev', 'bars', 'diamond', 'arc', 'star', 'wave', 'disc']
def motif(code, c1, c2):
    k = MOTIFS[int(hashlib.md5(code.encode()).hexdigest(), 16) % len(MOTIFS)]
    if k == 'ring': return ring(215, 285, 62, 14, c2)
    if k == 'chev': return f'<path d="M130 340 L205 250 L280 340" fill="none" stroke="{c2}" stroke-width="16" stroke-linejoin="round"/><path d="M150 385 L205 315 L260 385" fill="none" stroke="{c2}" stroke-width="12" stroke-linejoin="round"/>'
    if k == 'bars': return ''.join(f'<rect x="{150+i*34}" y="{300-i*22}" width="20" height="{100+i*22}" fill="{c2}"/>' for i in range(4))
    if k == 'diamond': return f'<path d="M205 225 L270 290 L205 355 L140 290Z" fill="{c2}"/>'
    if k == 'arc': return f'<path d="M120 380 C150 280 240 235 330 245" fill="none" stroke="{c2}" stroke-width="22" stroke-linecap="round"/>'
    if k == 'star': return star(210, 290, 64, 26, 5, -90, c2)
    if k == 'wave': return ''.join(f'<path d="M100 {y} C170 {y-45} 250 {y+45} 340 {y}" fill="none" stroke="{c2}" stroke-width="14" stroke-linecap="round"/>' for y in (270, 315, 360))
    return f'<circle cx="212" cy="290" r="56" fill="{c2}"/>'

def tailcols(code, kind='TAIL'):
    t = [e for e in by.get(code, []) if e['type'] == kind]
    if not t: return None
    a = np.asarray(Image.open(LIB / t[0]['path']).convert('RGBA')).astype(float); p = a[..., :3][a[..., 3] > 200]
    if len(p) < 500: return None
    out = []
    for k, c in collections.Counter(map(tuple, (p // 24).astype(int))).most_common(12):
        mc = p[(p // 24 == np.array(k)).all(1)].mean(0)
        if all(dist(mc, o) > 60 for o in out): out.append(mc)
    return out[:3]

def finsvg(code, res):
    f = tailcols(code) or res['fins']; base = res['base']
    c1 = f[0] if f else base
    c2 = None
    for x in f[1:]:
        if dist(x, c1) > 70: c2 = x; break
    if c2 is None: c2 = (255, 255, 255) if sum(c1) < 480 else tuple(np.clip(np.asarray(c1) * .45, 0, 255))
    bg = rect(nice(c1) if not near_white(c1) else '#FFFFFF')
    if len(f) > 2 and dist(f[2], c1) > 70 and dist(f[2], c2) > 50: bg += dband(-60, -20, hexc(f[2]))
    logo = motif(code, hexc(c1), hexc(c2))
    return bg, logo, hexc(c1)

def isScript(name, let):
    return bool(re.search(r'air\s?asia|virgin|jet\s?airways', name, re.I))        # known script wordmarks; everything else uses the normal face

try: LET = json.loads((Path(__file__).parent / 'letteringNames.json').read_text())      # wording read from the reference fuselages (letteringNames.py)
except Exception: LET = {}

def brand(name):
    w = name.split()
    if len(w) >= 2 and w[-1].lower() in ('airlines', 'airways') and len(' '.join(w[:-1])) >= 4: return ' '.join(w[:-1])
    return name

def bodyRest(Z, name, res, base):
    ex = {}
    if res['text']:
        tc, cxm, w = res['text']
        if res.get('letcol') is not None: tc = res['letcol']                       # colour of the lettering blobs found on the fuselage (white on a coloured nose, dark on white ...)
        tcol = '#FFFFFF' if min(tc) > 200 and sat(tc) < 45 else hexc(tc)
        name = LET.get(res.get('code')) or brand(name)
        sc = bool(res.get('script'))
        tw = min(.42, w * 1.05) if sc else min(.36, w * 1.05, .05 + .022 * len(name))
        Z.append(dict(mode='text', color=tcol, text=name, cx=0.68, w=round(float(max(.08, tw)), 3), weight=700, **({'script': True} if sc else {})))
    else:
        Z.append(dict(mode='text', color='#222E4F', text=(LET.get(res.get('code')) or brand(name)), cx=0.68, w=round(min(.3, .06 + .011 * len(LET.get(res.get('code')) or brand(name))), 3), weight=700))
    if res['eng'] is not None and dist(res['eng'], base) > 70 and not near_white(res['eng']): ex['engine'] = hexc(res['eng'])
    return Z, ex

def zones(code, name, res):
    Z = []; ex = {}
    base = res['base']
    g = res.get('geo'); res['code'] = code
    if g is not None and not res.get('fallback'):
        try:
            pz, let = segLib.bodyPolys(g['rgb'], g['m'], g['x0'], g['x1'], g['yt'], g['yb'], eng=res['eng'])
            res['script'] = isScript(name, let)
            res['letcol'] = max(let, key=lambda t: t[1])[0] if let and max(t[1] for t in let) > 25 else None
        except Exception as e2: pz = None
        if pz is not None: return bodyRest(Z + pz, name, res, base)
    if not near_white(base): Z.append(dict(mode='fill', color=hexc(base)))
    def prof(vals): return [[round(1 - (i + 1) / 24, 3), round(float(1 - v), 3)] for i, v in enumerate(vals)]
    for kind, cv, cc in (('lower', res['low'], res['lowcol']), ('upper', res['up'], res['upcol'])):
        good = [i for i, v in enumerate(cv) if v > .08]
        if len(good) >= 4 and cv.max() > .14 and np.median(cv[good]) > .1:
            col = np.mean([cc[i] for i in good if cc[i] is not None], 0)
            pts = [[round(1 - (i + 1) / 24, 3), round(float(1 - v if kind == 'lower' else v), 3)] for i, v in enumerate(cv)]
            pts.sort(); Z.append(dict(mode=kind, color=hexc(col), pts=pts))
    for y, c in res['lines'][:1]:
        Z.append(dict(mode='line', color=hexc(c), pts=[[0, .55], [1, .55]], w=.012))
    if res['text']:
        tc, cxm, w = res['text']
        tcol = hexc(tc)
        Z.append(dict(mode='text', color=tcol, text=name, cx=0.68, w=round(float(max(.08, min(.36, w * 1.05))), 3), weight=700))
    else:
        dark = '#222E4F' if near_white(base) else '#FFFFFF'
        Z.append(dict(mode='text', color=dark, text=name, cx=0.68, w=round(min(.3, .06 + .011 * len(name)), 3), weight=700))
    if res['eng'] is not None and dist(res['eng'], base) > 70 and not near_white(res['eng']): ex['engine'] = hexc(res['eng'])
    return Z, ex

def main():
    idxP, livP = D / 'index.json', D / 'liveries.json'
    idx, liv = json.loads(idxP.read_text()), json.loads(livP.read_text())
    done = skipped = 0; keep_rich = set()
    for c, l in liv['liveries'].items():
        if l.get('status') not in ('draft-auto', 'draft-text') and c not in FORCE: keep_rich.add(c)           # hand-made (waves 1-7 etc.) stay untouched
    for code in sorted(by):
        if len(code) != 3 or (ONLY and code not in ONLY): continue
        if code in keep_rich and code in air and idx['airlines'].get(code, {}).get('file', '').startswith('auto-'):     # hand-made body, generated fin: the fin is always rebuilt from the reference tail
            tl = [t for t in by.get(code, []) if t['type'] == 'TAIL']
            if tl:
                try:
                    fd = segLib.finDesign(Image.open(LIB / tl[0]['path']).convert('RGBA'), air[code]['airline_name'] or code)
                    if fd:
                        bg, logo, tcol, exx = fd; key = idx['airlines'][code]['file'][:-4]
                        (D / (key + '.svg')).write_text(sideA(bg, logo, 'JetFrame fin after measured colours: ' + (air[code]['airline_name'] or code)))
                        (D / (key + '-b.svg')).write_text(sideB(bg, logo, 'JetFrame fin after measured colours: ' + (air[code]['airline_name'] or code), round(exx), True))
                except Exception as e4: print('fin fail', code, e4)
            continue
        if code in keep_rich or code not in air: continue
        e = pick(code); res = None
        if e:
            try: res = analyse(e['path'])
            except Exception as ex: res = None
        if not res:                                              # no side view: white body, lettering + fin from the tail/logo palette
            pal = tailcols(code, 'TAIL') or tailcols(code, 'LOGO')
            if not pal: skipped += 1; continue
            res = dict(base=np.array([245., 245, 245]), fins=pal, low=np.zeros(23), lowcol=[None] * 23, up=np.zeros(23), upcol=[None] * 23, lines=[], eng=None, text=None, h=100)
            dk = min(pal, key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]); res['text'] = (np.array(dk) if sum(dk) < 600 else np.array([34., 46, 79]), .3, min(.3, .06 + .011 * len((air[code]['airline_name'] or code))))
            res['fallback'] = True
        a = air[code]; name = a['airline_name'] or code
        fd = None
        try:
            tl = [t for t in by.get(code, []) if t['type'] == 'TAIL']
            src = Image.open(LIB / tl[0]['path']).convert('RGBA') if tl else None
            if src is None and res.get('geo') is not None:
                sf = segLib.sideFin(res['geo']); src = Image.fromarray(sf.astype('uint8')) if sf is not None else None
            if src is not None: fd = segLib.finDesign(src, name)
        except Exception as e3: print('fin fail', code, e3); fd = None
        key = 'auto-' + code.lower()
        if fd:
            bg, logo, tcol, exx = fd
            (D / (key + '.svg')).write_text(sideA(bg, logo, 'JetFrame fin after measured colours: ' + name))
            (D / (key + '-b.svg')).write_text(sideB(bg, logo, 'JetFrame fin after measured colours: ' + name, round(exx), True))
        else:
            bg, logo, tcol = finsvg(code, res)
            (D / (key + '.svg')).write_text(sideA(bg, logo, 'JetFrame generic fin: ' + name))
            (D / (key + '-b.svg')).write_text(sideB(bg, logo, 'JetFrame generic fin: ' + name, 212))
        Z, ex = zones(code, name, res)
        for c in {code, a.get('iata') or code}:
            if c in keep_rich: continue
            idx['airlines'][c] = dict(name=name, file=key + '.svg', color=tcol, variants=1)
            liv['liveries'][c] = dict(status='draft-auto', zones=Z, **ex)
        done += 1
    idxP.write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
    livP.write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
    print(done, 'airlines generated,', skipped, 'without usable reference;', len(idx['airlines']), 'tail codes')
if __name__ == '__main__': main()
