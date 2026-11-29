#!/usr/bin/env python3
"""Wave 20: replace traced logo / wordmark details of auto fins by own geometric symbols and neutral lettering.
Usage (project root): python3 tools/redrawLogos.py LIST.tsv [CODE ...]
Colour fields are kept (simplified), small detail shapes (letters, emblems, photo fragments) are removed and, per fin, replaced by
 - a neutral bold sans-serif wordmark (airline short name or ICAO code), or
 - one of our own geometric symbols (tools/ownSymbols below).
Both fin sides are generated: port side = true mirror, lettering counter-mirrored (never reversed)."""
import re, io, sys, json, math, hashlib, collections
import numpy as np, cairosvg
from PIL import Image, ImageDraw
from pathlib import Path
from scipy.ndimage import distance_transform_edt, binary_dilation, label

import os
D = Path('admin/aircraft/tails'); W, H = 514, 462
SRC = Path(os.environ.get('SRC', str(D)))      # pristine input dir (run once; with SRC == D already redrawn fins are skipped)
FONT = 'Helvetica, Arial, sans-serif'

# ---------- own symbols, drawn in a +-50 box around (0,0) ----------
def star(n=5, ro=48, ri=20, rot=-90):
    pts = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri; a = math.radians(rot + i * 180 / n); pts.append(f'{r * math.cos(a):.1f} {r * math.sin(a):.1f}')
    return 'M' + ' L'.join(pts) + 'Z'
def SYM(kind, c, bg):
    if kind == 'ring':    return f'<circle r="38" fill="none" stroke="{c}" stroke-width="11"/><circle r="13" fill="{c}"/>'
    if kind == 'wing':    return f'<path d="M-50 6 Q-26 -36 0 -4 Q26 -36 50 6 Q26 -10 0 14 Q-26 -10 -50 6Z" fill="{c}"/>'
    if kind == 'wingRing':return f'<circle r="46" fill="none" stroke="{c}" stroke-width="8"/><path d="M-32 8 Q-16 -22 0 -2 Q16 -22 32 8 Q16 -6 0 8 Q-16 -6 -32 8Z" fill="{c}"/>'
    if kind == 'star':    return f'<path d="{star()}" fill="{c}"/>'
    if kind == 'diamond': return f'<path d="M0 -50 L34 0 L0 50 L-34 0Z" fill="{c}"/><path d="M0 -22 L14 0 L0 22 L-14 0Z" fill="{bg}"/>'
    if kind == 'rosette':
        pet = ''.join(f'<ellipse cx="0" cy="-27" rx="13" ry="25" fill="{c}" transform="rotate({a})"/>' for a in range(0, 360, 60))
        return pet + f'<circle r="11" fill="{bg}"/>'
    if kind == 'chevrons':return ''.join(f'<path d="M-46 {y - 8} L0 {y - 34} L46 {y - 8} L46 {y + 6} L0 {y - 20} L-46 {y + 6}Z" fill="{c}"/>' for y in (-14, 14, 42))
    if kind == 'sun':     return f'<circle r="22" fill="{c}"/>' + ''.join(f'<path d="M-5 -30 L0 -49 L5 -30Z" fill="{c}" transform="rotate({a})"/>' for a in range(0, 360, 30))
    if kind == 'crown':   return f'<path d="M-46 30 L-46 -22 L-22 4 L0 -34 L22 4 L46 -22 L46 30Z" fill="{c}"/><rect x="-46" y="36" width="92" height="12" fill="{c}"/>'
    if kind == 'shield':  return f'<path d="M-38 -44 L38 -44 L38 4 Q38 34 0 50 Q-38 34 -38 4Z" fill="{c}"/><path d="M-20 -26 L20 -26 L20 2 Q20 20 0 30 Q-20 20 -20 2Z" fill="{bg}"/>'
    if kind == 'arrow':   return f'<path d="M0 -50 L40 6 L16 6 L16 50 L-16 50 L-16 6 L-40 6Z" fill="{c}"/>'
    if kind == 'hex':     return f'<path d="M0 -48 L42 -24 L42 24 L0 48 L-42 24 L-42 -24Z" fill="none" stroke="{c}" stroke-width="12" stroke-linejoin="round"/><circle r="12" fill="{c}"/>'
    if kind == 'waves':   return ''.join(f'<path d="M-48 {y} Q-24 {y - 22} 0 {y} T48 {y}" fill="none" stroke="{c}" stroke-width="10" stroke-linecap="round"/>' for y in (-24, 2, 28))
    if kind == 'peaks':   return f'<path d="M-50 40 L-14 -30 L14 20 L28 -4 L50 40Z" fill="{c}"/>'
    if kind == 'cross':   return f'<path d="M-14 -48 L14 -48 L14 -14 L48 -14 L48 14 L14 14 L14 48 L-14 48 L-14 14 L-48 14 L-48 -14 L-14 -14Z" fill="{c}"/>'
    if kind == 'disc':    return f'<circle r="44" fill="{c}"/><path d="M-44 0 A44 44 0 0 1 44 0 Z" fill="{bg}" transform="rotate(-35)"/>'
    raise KeyError(kind)
KINDS = ['star', 'diamond', 'rosette', 'chevrons', 'sun', 'hex', 'waves', 'peaks', 'disc', 'cross', 'arrow']
OVERRIDE = {'JST': 'star', 'JSA': 'star', 'JJP': 'star', 'JKT': 'star', 'CSN': 'rosette', 'CSG': 'rosette', 'CAL': 'rosette', 'UGD': 'wing', 'CLH': 'wingRing',
            'LOT': 'wingRing', 'RJA': 'crown', 'THA': 'diamond', 'THD': 'diamond', 'UPS': 'shield', 'AZU': 'diamond', 'ACN': 'diamond', 'HAL': 'wing',
            'LHA': 'wing', 'FJI': 'diamond', 'FKH': 'wing', 'EVA': 'wing', 'UBA': 'wing', 'EDW': 'wing', 'OBS': 'wing'}
TEXTS = {'RBA': 'RB', 'SAS': 'SAS', 'NCA': 'NCA', 'VJC': 'VJC', 'JST': 'Jetstar'}
TEXT_ONLY = {'OAL', 'RYR', 'RUK', 'ASA', 'QXE', 'FDX', 'CFS', 'MTN', 'URG', 'VAL', 'AAC', 'RFR', 'EVY', 'QAF', 'BGF', 'AEG', 'AIT', 'AEC', 'AIA'}

# ---------- parsing ----------
def mmul(a, b): return a @ b
def parseT(s):
    M = np.eye(3)
    for name, args in re.findall(r'(matrix|translate|scale|rotate)\(([^)]*)\)', s):
        v = [float(x) for x in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?', args)]
        if name == 'matrix': T = np.array([[v[0], v[2], v[4]], [v[1], v[3], v[5]], [0, 0, 1.0]])
        elif name == 'translate': T = np.array([[1, 0, v[0]], [0, 1, v[1] if len(v) > 1 else 0], [0, 0, 1.0]])
        elif name == 'scale': T = np.diag([v[0], v[1] if len(v) > 1 else v[0], 1.0])
        else:
            a = math.radians(v[0]); T = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
        M = M @ T
    return M
def circlePts(cx, cy, rx, ry, n=28): return np.array([[cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)] for i in range(n)])
def parse(svg):
    head, body = svg.split('<g clip-path="url(#tailClip)">', 1)
    body = body.rsplit('</g></svg>', 1)[0]
    rect = re.match(r'<rect[^>]*fill="([^"]*)"[^>]*/>', body)
    rectXml = rect.group(0); rest = body[len(rectXml):]
    items = []; stack = [np.eye(3)]
    for m in re.finditer(r'<g transform="([^"]*)">|</g>|<path\b([^>]*?)/>|<circle\b([^>]*?)/>|<ellipse\b([^>]*?)/>|<polygon\b([^>]*?)/>|<text\b[^>]*>.*?</text>|<g\b[^>]*>', rest, re.S):
        t = m.group(0)
        if t.startswith('<g transform'): stack.append(stack[-1] @ parseT(m.group(1)))
        elif t.startswith('<g'): stack.append(stack[-1])
        elif t == '</g>': stack.pop()
        elif t.startswith('<text'): items.append(dict(kind='text', xml=t, M=stack[-1].copy()))
        else:
            a = t; style = re.sub(r'\s(d|points|cx|cy|r|rx|ry)="[^"]*"', '', re.sub(r'^<\w+', '', a)).rstrip('/> ').strip()
            M = stack[-1]
            if t.startswith('<path'):
                d = re.search(r' d="([^"]*)"', t).group(1); subs = []
                for sd in re.split(r'(?=M)', d):
                    n = [float(x) for x in re.findall(r'-?\d+\.?\d*', sd)]
                    if len(n) >= 6: subs.append(np.array(list(zip(n[0::2], n[1::2]))))
            elif t.startswith('<polygon'):
                n = [float(x) for x in re.findall(r'-?\d+\.?\d*', re.search(r'points="([^"]*)"', t).group(1))]; subs = [np.array(list(zip(n[0::2], n[1::2])))]
            else:
                g = lambda k: float(re.search(rf'\b{k}="([^"]*)"', t).group(1)) if re.search(rf'\b{k}="', t) else 0.0
                rx = g('r') or g('rx'); ry = g('r') or g('ry'); subs = [circlePts(g('cx'), g('cy'), rx, ry)]
            subs = [(np.c_[s, np.ones(len(s))] @ M.T)[:, :2] for s in subs]
            items.append(dict(kind='poly', style=style, subs=subs))
    return head, rect.group(1), rectXml, items

def finMask(head):
    clip = re.search(r'<clipPath id="tailClip">(.*?)</clipPath>', head, re.S).group(1)
    return raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{clip.replace("<path", "<path fill=\"#000\"")}</svg>')
def render(svg): return np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=W, output_height=H))).convert('RGBA'))
def raster(svg): return render(svg)[:, :, 3] > 128
def polyMask(subs):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for s in subs: d.polygon([tuple(p) for p in s], fill=255)
    return np.array(im) > 0

def dp(P, eps):
    if len(P) <= 4: return P
    keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True; st = [(0, len(P) - 1)]
    while st:
        a, b = st.pop()
        if b <= a + 1: continue
        p, q = P[a], P[b]; v = q - p; L = np.hypot(*v) or 1e-9
        dist = np.abs(v[0] * (P[a + 1:b, 1] - p[1]) - v[1] * (P[a + 1:b, 0] - p[0])) / L
        i = int(np.argmax(dist))
        if dist[i] > eps: keep[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return P[keep]
def simplify(P, eps=1.6):
    Q = dp(np.vstack([P, P[:1]]), eps)[:-1]
    return Q if len(Q) >= 3 else P

def chaikin(P, it=2):
    for _ in range(it):
        Q = np.roll(P, -1, axis=0); P = np.vstack([.75 * P + .25 * Q, .25 * P + .75 * Q]).reshape(2, -1, 2).transpose(1, 0, 2).reshape(-1, 2)
    return P
def lum(c):
    c = np.array(c[:3], float) / 255; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4); return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def contrast(a, b): la, lb = lum(a), lum(b); return (max(la, lb) + .05) / (min(la, lb) + .05)
def hexc(c): return '#%02X%02X%02X' % tuple(int(x) for x in c[:3])

def shortName(name, code):
    n = re.sub(r'\b(Airlines?|Airways|Aviation|Air Lines|Aero|Flugdienst)\b', '', name, flags=re.I).strip(); n = re.sub(r'\s+', ' ', n)
    n = re.sub(r'\s*\(.*?\)', '', n)
    return n if 2 <= len(n) <= 9 else code

def textSvg(txt, fs, color, extra=''):
    return f'<text x="0" y="{fs * .36:.1f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{fs:.1f}" fill="{color}"{extra}>{txt}</text>'
def maskOf(inner, cx, cy, ang, sc=1.0):
    return raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><g transform="translate({cx} {cy}) rotate({ang}) scale({sc})">{inner}</g></svg>')

def place(inner, cx0, cy0, ang, fin, margin=11, scales=None):
    dist = distance_transform_edt(fin)
    for sc in (scales or [1.0, .94, .88, .82, .76, .7, .64, .58, .52]):
        m = maskOf(inner, cx0, cy0, ang, sc)
        ys, xs = np.nonzero(m)
        if len(xs) == 0: continue
        sel = np.random.RandomState(0).choice(len(xs), min(len(xs), 2500), replace=False); px, py = xs[sel], ys[sel]
        best = None
        for dx in range(-70, 71, 3):
            for dy in range(-60, 61, 3):
                qx, qy = px + dx, py + dy
                if qx.min() < 0 or qy.min() < 0 or qx.max() >= W or qy.max() >= H: continue
                if dist[qy, qx].min() >= margin:
                    c = dx * dx + dy * dy
                    if best is None or c < best[0]: best = (c, dx, dy)
        if best: return cx0 + best[1], cy0 + best[2], sc
    return cx0, cy0, scales[-1] if scales else .5

def clusters(subs, gap=9):
    boxes = [(s[:, 0].min(), s[:, 1].min(), s[:, 0].max(), s[:, 1].max()) for s in subs]
    n = len(boxes); par = list(range(n))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            a, b = boxes[i], boxes[j]
            if a[0] - gap <= b[2] and b[0] - gap <= a[2] and a[1] - gap <= b[3] and b[1] - gap <= a[3]: par[f(i)] = f(j)
    g = collections.defaultdict(list)
    for i in range(n): g[f(i)].append(i)
    return [[subs[i] for i in v] for v in g.values()]

def polyArea(P): return abs(float(np.dot(P[:, 0], np.roll(P[:, 1], -1)) - np.dot(P[:, 1], np.roll(P[:, 0], -1)))) / 2
def isDetail(s, rec='DESIGN_BEHALTEN'):
    w, h = np.ptp(s[:, 0]), np.ptp(s[:, 1]); a = w * h
    if a < 60: return True
    if rec == 'BEREINIGEN': return w < 200 and h < 170 and a < 20000
    if rec == 'MOTIV_NEU': return w < 230 and h < 230 and a < 38000 and (len(s) >= 12 or a < 12000)
    return w < 200 and h < 150 and a < 12000 and (len(s) >= 8 or a < 500)

def build(code, name, fname, rec, force=None):
    path = SRC / fname; svg = path.read_text()
    if 'own stylised fin' in svg: return None
    head, rectFill, rectXml, items = parse(svg)
    fin = finMask(head)
    orig = render(svg)
    # split details from fields
    keepItems = []; det = []; hasText = False; oldText = None
    nsub = sum(len(it['subs']) for it in items if it['kind'] == 'poly')
    nsub = sum(len(it['subs']) for it in items if it['kind'] == 'poly')
    areas = sorted((polyArea(x) for it in items if it['kind'] == 'poly' for x in it['subs']), reverse=True); bigCut = areas[min(1 if nsub > 60 else 4 if nsub > 40 else 6, len(areas) - 1)] if areas else 0
    thr = 'BEREINIGEN' if (code in TEXTS or rec == 'BEREINIGEN') else rec
    for it in items:
        if it['kind'] == 'text':
            t = it['xml']; g = lambda k, d=0.0: float(re.search(rf'{k}="([-\d.]+)', t).group(1)) if re.search(rf'{k}="[-\d.]', t) else d
            tr = re.search(r'translate\(([-\d.]+) ([-\d.]+)\)', t); rot = re.search(r'rotate\(([-\d.]+)\)', t)
            fs0 = g('font-size', 60); y0 = g(' y', 0.36 * fs0); col0 = re.search(r'fill="(#[0-9A-Fa-f]{6})"', t)
            if tr: oldText = dict(cx=float(tr.group(1)), cy=float(tr.group(2)) + y0 - .36 * fs0, ang=float(rot.group(1)) if rot else 0.0, w=g('textLength', 160), col=col0.group(1) if col0 else '#FFFFFF')
            continue
        keep = []
        for s in it['subs']:
            if isDetail(s, thr): det.append(s)
            elif (nsub > 40 or (rec == 'BEREINIGEN' and nsub > 9)) and polyArea(s) < (bigCut if nsub > 60 else min(bigCut, 7000)): det.append(s)       # fragmented fin: keep only the biggest colour fields
            else: keep.append(chaikin(simplify(s, 3.5), 2) if (rec == 'BEREINIGEN' and nsub > 9) else simplify(s, 3.5 if nsub > 40 else 1.6))
        if keep: keepItems.append(dict(kind='poly', style=it['style'], subs=keep))
    def fieldsSvg(its):
        out = []
        for it in its:
            if it['kind'] == 'text':
                M = it['M']; tr = f'matrix({M[0,0]:.5f} {M[1,0]:.5f} {M[0,1]:.5f} {M[1,1]:.5f} {M[0,2]:.2f} {M[1,2]:.2f})'
                out.append(f'<g transform="{tr}">{it["xml"]}</g>' if not np.allclose(M, np.eye(3)) else it['xml'])
            else:
                d = ' '.join('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in s) + 'Z' for s in it['subs'])
                out.append(f'<path d="{d}" {it["style"]}/>')
        return ''.join(out)
    base = fieldsSvg(keepItems)
    baseRender = render(re.sub(r'<g clip-path.*', '', svg, flags=re.S) + f'<g clip-path="url(#tailClip)">{rectXml}{base}</g></svg>') if False else None
    # clusters of removed details
    cl = [c for c in clusters(det, 16 if (rec == 'BEREINIGEN' or code in TEXTS) else 9)] if det else []
    info = []
    baseSvg = head + '<g clip-path="url(#tailClip)">' + rectXml + base + '</g></svg>'
    baseR = render(baseSvg)
    for c in cl:
        m = polyMask(c); ys, xs = np.nonzero(m)
        if len(xs) < 40: continue
        w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
        col = np.median(orig[ys, xs, :3], axis=0); bg = np.median(baseR[ys, xs, :3], axis=0)
        cov = np.cov(np.c_[xs, ys].T); ev, evec = np.linalg.eigh(cov); u = evec[:, 1]; ang = math.degrees(math.atan2(u[1], u[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        sol = len(xs) / max(1, np.ptp(xs) * np.ptp(ys))
        info.append(dict(n=len(xs), w=w, h=h, cx=xs.mean() * .5 + (xs.min() + xs.max()) / 4, cy=ys.mean() * .5 + (ys.min() + ys.max()) / 4, col=col, bg=bg, ang=ang, ev=ev, sol=sol, m=m))
    info.sort(key=lambda i: -i['n'])
    kids = []; nm = TEXTS.get(code) or shortName(name, code); done = False
    for k, i in enumerate(info[:3]):
        if i['n'] < 150: continue
        ln = max(i['w'], i['h']); aspect = (math.sqrt(i['ev'][1]) / max(1e-6, math.sqrt(i['ev'][0])))
        col = i['col'] if contrast(i['col'], i['bg']) >= (2.8 if (aspect >= 2.4 or rec == 'BEREINIGEN' or code in TEXT_ONLY or code in TEXTS) else 1.7) else (np.array([255, 255, 255]) if lum(i['bg']) < .4 else np.array([30, 34, 44]))
        if lum(col) > .9 and lum(i['bg']) > .7: col = np.array([30, 34, 44])
        ch = hexc(col); bgc = hexc(i['bg'])
        wordmark = aspect >= 2.4 or rec == 'BEREINIGEN' or code in TEXT_ONLY or code in TEXTS
        if force == 'text': wordmark = True
        if wordmark:
            if any(x[0] == 'text' for x in kids): continue
            if kids and ((kids[0][1] - i['cx']) ** 2 + (kids[0][2] - i['cy']) ** 2 < 70 ** 2 or i['n'] < 250): continue
            ang = i['ang'] if (aspect >= 3.4 and abs(i['ang']) >= 25) else 0.0
            ang = max(-55, min(55, ang))
            tw = min(250, max(96, ln * (1.0 if aspect >= 2.4 else .8)))
            # natural width at font-size 100
            m100 = raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><g transform="translate(257 231)">{textSvg(nm, 100, "#000")}</g></svg>')
            wn = np.ptp(np.nonzero(m100)[1]) + 1; fs = max(26, min(84, tw / wn * 100))
            inner = textSvg(nm, fs, ch)
            cx, cy, sc = place(inner, i['cx'], i['cy'], ang, fin, scales=[1.0, .94, .88, .82, .76, .7, .64, .58, .52, .46])
            kids.append(('text', cx, cy, ang * 1.0, fs * sc, ch, nm))
        else:
            if any(x[0] == 'sym' for x in kids): continue
            if kids and ((kids[0][1] - i['cx']) ** 2 + (kids[0][2] - i['cy']) ** 2 < 70 ** 2 or i['n'] < 250): continue
            kind = force if force and force != 'text' else OVERRIDE.get(code)
            if not kind:
                hsh = int(hashlib.md5(code.encode()).hexdigest(), 16)
                if 1.6 <= aspect < 2.4: kind = 'wing'
                elif aspect < 1.12 and i['w'] < i['h'] * .75: kind = 'arrow'
                else: kind = KINDS[hsh % len(KINDS)]
            size = max(64, min(138, ln * 1.05)); sc0 = size / 100
            inner = f'<g transform="scale({sc0:.3f})">{SYM(kind, ch, bgc)}</g>'
            cx, cy, sc = place(inner, i['cx'], i['cy'], 0, fin, scales=[1.0, .92, .84, .76, .68, .6])
            kids.append(('sym', cx, cy, 0, sc0 * sc, ch, SYM(kind, ch, bgc), kind))
    if oldText and not any(x[0] == 'text' for x in kids) and code not in OVERRIDE:
        o = oldText; ang = o['ang'] if abs(o['ang']) >= 25 else 0.0
        m100 = raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><g transform="translate(257 231)">{textSvg(nm, 100, "#000")}</g></svg>')
        wn = np.ptp(np.nonzero(m100)[1]) + 1; fs = max(26, min(80, min(250, o['w']) / wn * 100)); ch = o['col']
        cx, cy, sc = place(textSvg(nm, fs, ch), o['cx'], o['cy'], ang, fin, scales=[1.0, .94, .88, .82, .76, .7, .64, .58, .52, .46])
        kids.append(('text', cx, cy, ang * 1.0, fs * sc, ch, nm))
    return head, rectXml, base, kids, len(det), len(info)

def emit(kids, side):
    out = []
    for k in kids:
        if k[0] == 'text':
            _, cx, cy, ang, fs, ch, nm = k
            tr = f'translate({cx:.1f} {cy:.1f}) rotate({ang:.1f})' if side == 'A' else f'translate({cx:.1f} {cy:.1f}) scale(-1 1) rotate({-ang:.1f})'
            out.append(f'<g transform="{tr}">{textSvg(nm, fs, ch)}</g>')
        else:
            _, cx, cy, ang, sc, ch, inner, kind = k
            out.append(f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.3f})">{inner}</g>')
    return ''.join(out)

def write(code, name, fname, built):
    head, rectXml, base, kids, nd, ncl = built
    head = re.sub(r'aria-label="[^"]*"', f'aria-label="JetFrame own stylised fin: {name}"', head, 1)
    A = head + '<g clip-path="url(#tailClip)">' + rectXml + base + emit(kids, 'A') + '</g></svg>'
    hb = re.sub(r'aria-label="([^"]*)"', r'aria-label="\1 (port side)"', head, 1)
    B = hb + '<g transform="translate(514 0) scale(-1 1)"><g clip-path="url(#tailClip)">' + rectXml + base + emit(kids, 'B') + '</g></g></svg>'
    (D / fname).write_text(A); (D / fname.replace('.svg', '-b.svg')).write_text(B)

def main():
    rows = [l.rstrip('\r\n').split('\t') for l in open(sys.argv[1], encoding='utf-8-sig')][1:]
    rows = [r for r in rows if len(r) >= 5]
    idx = json.loads((D / 'index.json').read_text())['airlines']
    only = set(sys.argv[2:])
    log = []
    for code, fname, _, rec, _m in rows:
        if only and code not in only: continue
        if code in ('KLM', 'KLC'): continue
        names = sorted({v['name'] for k, v in idx.items() if v.get('file') == fname}, key=len); name = names[0] if names else code
        try:
            b = build(code, name, fname, rec)
            if b is None: continue
            write(code, name, fname, b)
            log.append((code, rec, b[4], b[5], [k[0] + (':' + k[7] if k[0] == 'sym' else ':' + k[6]) for k in b[3]]))
        except Exception as e:
            log.append((code, 'ERROR', repr(e)))
        print(log[-1], flush=True)
    Path('/tmp/redrawLog.json').write_text(json.dumps(log, default=str))

if __name__ == '__main__':
    main()
