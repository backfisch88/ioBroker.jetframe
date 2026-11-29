"""Segmentation helpers for the livery generator: coarse colour regions of a side view / fin -> polygons, plus own emblem primitives.
Reference images are only measured; the emblems are own simple shapes placed by position, size and colour of what was measured."""
import math, collections
import numpy as np, cv2
from scipy import ndimage as ndi
from tailLib import blade, star

def sat(c): c = np.asarray(c, float); return float(c.max() - c.min())
def lum(c): return float(0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])
def hexc(c): return '#%02X%02X%02X' % tuple(int(round(min(255, max(0, v)))) for v in c)
def isWhite(c): return lum(c) >= 185 and sat(c) < 42
def isJunk(c): return sat(c) < 30 and 60 < lum(c) < 185          # neutral mid grey: wing, windows, engine, radome
def nice(c): return '#FFFFFF' if isWhite(c) and min(c) > 215 else hexc(c)

def sameHue(a, b):                      # shaded variants of one livery colour (belly shadow, dirt) merge
    if sat(a) < 55 or sat(b) < 55: return False
    ca, cb = a / np.linalg.norm(a), b / np.linalg.norm(b)
    r = lum(a) / max(lum(b), 1)
    return float(ca @ cb) > .992 and .45 < r < 2.2

def palette(px, K=8, merge=44):
    cv2.setRNGSeed(1)
    px = np.asarray(px, np.float32)
    if len(px) > 50000: px = px[np.random.RandomState(1).choice(len(px), 50000, replace=False)]
    K = max(1, min(K, len(px)))
    _, lab, cen = cv2.kmeans(px, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 25, .5), 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lab.ravel(), minlength=K).astype(float); cl = []
    for i in np.argsort(-cnt):
        for c in cl:
            if np.linalg.norm(c[0] - cen[i]) < merge or sameHue(c[0], cen[i]): c[0] = (c[0] * c[1] + cen[i] * cnt[i]) / (c[1] + cnt[i]); c[1] += cnt[i]; break
        else: cl.append([cen[i].copy(), cnt[i]])
    return np.array([c[0] for c in cl])

def assign(img, cen):
    d = ((img[:, :, None, :] - cen[None, None]) ** 2).sum(-1)
    return d.argmin(-1)

def inpaint_labels(lab, bad):
    """cells flagged bad take the label of the nearest good cell"""
    if not bad.any(): return lab
    if bad.all(): return lab
    idx = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True)
    return lab[idx[0], idx[1]]

def majority(lab, n, k=(3, 5)):
    ker = np.ones((k[0], k[1]), np.float32) / (k[0] * k[1]); best = None; bi = None
    for l in range(n):
        s = cv2.filter2D((lab == l).astype(np.float32), -1, ker, borderType=cv2.BORDER_REPLICATE)
        if best is None: best, bi = s, np.zeros(lab.shape, int)
        else: m = s > best; best[m] = s[m]; bi[m] = l
    return bi

def comps(mask):
    n, cl, st, cen = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    return [(i, cl == i, st[i], cen[i]) for i in range(1, n)]

def contours(mask, up=4, blur=2.2, eps=2.6):
    """smoothed outer contours + holes of a binary mask, in mask pixel units (float); eps in upsampled pixels"""
    m = cv2.resize(mask.astype(np.float32), (mask.shape[1] * up, mask.shape[0] * up), interpolation=cv2.INTER_NEAREST)
    m = cv2.GaussianBlur(m, (0, 0), blur * up / 4 * 1.0)
    b = (m > .5).astype(np.uint8)
    cs, hier = cv2.findContours(b, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    if hier is None: return out
    for i, c in enumerate(cs):
        if cv2.contourArea(c) < 6 * up * up * .25: continue
        ap = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float) / up
        if len(ap) < 3: continue
        out.append((ap + 0.5 / up * 0, hier[0][i][3] >= 0))     # (points, isHole)
    return out

# ------------------------------------------------------------------ fuselage
def bodyPolys(rgb, m, x0, x1, yt, yb, NX=260, NV=44, eng=None):
    """returns (zones, lettering) : polygon zones in (xn, v); white = unpainted; lettering colour candidates from dropped interior blobs"""
    band = rgb[yt:yb + 1, x0:x1 + 1].astype(np.float32); am = m[yt:yb + 1, x0:x1 + 1].astype(np.float32)
    sm = cv2.resize(band * am[..., None], (NX, NV), interpolation=cv2.INTER_AREA); a = cv2.resize(am, (NX, NV), interpolation=cv2.INTER_AREA)
    sm = sm / np.maximum(a[..., None], 1e-3); valid = a > .6
    cen = palette(sm[valid], 8, 46)
    lab = assign(sm, cen); n = len(cen)
    junk = np.array([isJunk(c) for c in cen]); white = np.array([isWhite(c) for c in cen])
    bad = ~valid | junk[lab]
    lab = inpaint_labels(lab, bad)
    lab = majority(lab, n)
    letter = []
    def dropPass(lab):
        drop = np.zeros(lab.shape, bool)
        for l in range(n):
            dark = lum(cen[l]) < 95 and sat(cen[l]) < 45
            for i, mk, st, ce in comps(lab == l):
                area = st[4]; w, h = st[2], st[3]; top, bot = st[1], st[1] + st[3]
                touches = top <= 1 or bot >= NV - 2
                if area < 0.0035 * NX * NV and not (touches and area > 18): drop |= mk; continue
                if h <= 3 and dark: drop |= mk; continue                                   # window row / door outlines
                if eng is not None and bot >= NV - 2 and .26 * NX < ce[0] < .52 * NX and area < .06 * NX * NV and float(np.linalg.norm(cen[l] - eng)) < 75: drop |= mk; continue   # engine nacelle seen over the belly line
                if bot >= NV - 2 and w < 0.14 * NX and area < 0.03 * NX * NV and st[0] > 3 and st[0] + w < NX - 3 and not (.26 * NX < ce[0] < .56 * NX): drop |= mk; continue   # small lettering fragments on the belly
                if dark and st[0] < 0.07 * NX and area < 0.05 * NX * NV: drop |= mk; continue   # radome, cockpit windows
                if bot < 0.50 * NV and w < 0.56 * NX and st[0] > 2 and st[0] + w < NX - 2: drop |= mk; letter.append((cen[l], area, ce[0] / NX, w / NX, area / max(1, w * h))); continue     # lettering band above the windows
                if not touches and w < 0.42 * NX and area < 0.12 * NX * NV: drop |= mk; letter.append((cen[l], area, ce[0] / NX, w / NX, area / max(1, w * h)))
        return majority(inpaint_labels(lab, drop), n, (3, 3))
    lab = dropPass(lab)
    ker = np.ones((5, 7), np.uint8)                       # thin white strokes inside a colour (script lettering) are closed
    for l in sorted([l for l in range(n) if not white[l]], key=lambda l: -(lab == l).sum()):
        cl_ = cv2.morphologyEx((lab == l).astype(np.uint8), cv2.MORPH_CLOSE, ker, borderType=cv2.BORDER_REPLICATE).astype(bool)
        lab[cl_ & white[lab]] = l
    lab = dropPass(lab)
    zones = []
    order = sorted([l for l in range(n) if not white[l]], key=lambda l: -(lab == l).sum())
    for l in order:
        mk = lab == l
        if mk.sum() < 0.004 * NX * NV: continue
        pts = []; hole = []
        for P, ish in contours(mk, 4, 3.0, 2.6):
            q = []
            for x, y in P:
                xn = 1 - x / NX; v = y / NV
                if y <= 0.6: v = -0.2
                elif y >= NV - 0.6: v = 1.2
                if x <= 0.6: xn = 1.1
                elif x >= NX - 0.6: xn = -0.1
                q.append([round(xn, 3), round(v, 3)])
            if len(q) >= 3: (hole if ish else pts).append(q)
        for q in pts:
            z = dict(mode='poly', color=nice(cen[l]), pts=q)
            hs = [h for h in hole if len(h) >= 3 and cv2.pointPolygonTest(np.array(q, np.float32), tuple(map(float, h[0])), False) >= 0]
            if hs: z['except'] = hs
            zones.append(z)
    return zones, letter

# ------------------------------------------------------------------ fin
def finDesign(rgba, name, work=200, simple=False):
    """rgba: fin picture (leading edge facing left, as the PlaneSlate tails); returns (bgSvg, logoSvg, mainColour, emblemX) in the 514x462 tail space"""
    a = np.asarray(rgba).astype(np.float32); al = a[..., 3] > 128
    ys, xs = np.where(al)
    if len(xs) < 500: return None
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1][:, ::-1].copy(); al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1][:, ::-1]
    H0, W0 = al.shape; k = work / W0
    W, H = work, max(20, int(round(H0 * k)))
    am = al.astype(np.float32)
    sm = cv2.resize(a[..., :3] * am[..., None], (W, H), interpolation=cv2.INTER_AREA); aa = cv2.resize(am, (W, H), interpolation=cv2.INTER_AREA)
    sm = sm / np.maximum(aa[..., None], 1e-3); valid = aa > .55
    cen = palette(sm[valid], 4 if simple else 7, 70 if simple else 40)
    lab = inpaint_labels(assign(sm, cen), ~valid); n = len(cen)
    lab = majority(lab, n, (9, 9) if simple else (3, 3))
    area_tot = valid.sum()
    cnt = [((lab == l) & valid).sum() for l in range(n)]
    base = int(np.argmax(cnt))
    edge = valid & ~cv2.erode(valid.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    X0, X1, Y0, Y1 = 4., 500., 0., 459.
    sx, sy = (X1 - X0) / W, (Y1 - Y0) / H; S = math.sqrt(sx * sy)
    mapx = lambda x: X0 + x * sx; mapy = lambda y: Y0 + y * sy
    struct, emb = [], []
    drop = np.zeros(lab.shape, bool)
    for l in range(n):
        if l == base: continue
        for i, mk, st, ce in comps((lab == l) & valid):
            A = st[4]; f = A / area_tot
            if f < 0.0035: drop |= mk; continue
            contact = (mk & edge).sum() / A
            if contact > 0.07 or f > 0.2 or (st[2] > .6 * W): struct.append((l, mk, A))
            else: emb.append((l, mk, A, st, ce))
    if not simple and len(struct) + len(emb) > 22: return finDesign(rgba, name, work, True)
    lab2 = inpaint_labels(lab, drop)
    bg = f'<rect width="514" height="462" fill="{nice(cen[base])}"/>'
    struct.sort(key=lambda t: -t[2])
    for l, mk, A in struct[:8]:
        d = ''
        for P, ish in contours(mk, 4, 2.2, 3.2):
            pts = []
            for x, y in P:
                X = mapx(x); Y = mapy(y)
                if x <= .6: X -= 30
                if x >= W - .6: X += 30
                if y <= .6: Y -= 30
                if y >= H - .6: Y += 30
                pts.append(f'{X:.1f} {Y:.1f}')
            d += 'M' + ' L'.join(pts) + 'Z '
        if d: bg += f'<path d="{d}" fill="{nice(cen[l])}" fill-rule="evenodd"/>'
    # emblems: own primitives at measured position/size/colour; rows of small blobs become the airline's name
    W2 = 520; H2 = max(40, int(round(H0 * W2 / W0)))
    sm2 = cv2.resize(a[..., :3] * am[..., None], (W2, H2), interpolation=cv2.INTER_AREA); aa2 = cv2.resize(am, (W2, H2), interpolation=cv2.INTER_AREA)
    sm2 = sm2 / np.maximum(aa2[..., None], 1e-3); valid2 = aa2 > .55
    hl = majority(inpaint_labels(assign(sm2, cen), ~valid2), n, (5, 5)); kx = W2 / W
    def tracer(e, inside=False):
        l, mk, A_, st_, ce_ = e
        mkU = cv2.resize(mk.astype(np.uint8), (W2, H2), interpolation=cv2.INTER_NEAREST)
        if not inside: mkU = cv2.dilate(mkU, np.ones((5, 5), np.uint8))
        mkU = mkU.astype(bool)
        hm = (hl == l) & mkU & valid2
        if hm.sum() < 30: return None
        d = ''
        for P, ish in contours(hm, 2, 2.4, 3.2):
            if len(P) < 3: continue
            d += 'M' + ' L'.join(f'{mapx(x / kx):.1f} {mapy(y / kx):.1f}' for x, y in P) + 'Z '
        if not d: return None
        return f'<path d="{d}" fill="{nice(cen[l])}" fill-rule="evenodd" stroke="{nice(cen[l])}" stroke-width="1.2" stroke-linejoin="round"/>'
    def inner(hole):                                           # labels (other than the ring's own background) that show inside a ring: the emblem content
        hk = cv2.erode(cv2.resize(hole.astype(np.uint8), (W2, H2), interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8)).astype(bool)
        c = np.bincount(hl[hk & valid2], minlength=n)
        if c.sum() < 50: return []
        bgl = int(c.argmax()); return [i for i in range(n) if i != bgl and c[i] > .01 * c.sum()]
    tracer.inner = inner
    emb.sort(key=lambda t: -t[2]); logo = ''
    small = [e for e in emb if e[2] / area_tot < 0.03]
    text = textGroups(small)
    used = set()
    def gw(g): return max(e[3][0] + e[3][2] for e in g) - min(e[3][0] for e in g)
    text = sorted(text, key=gw, reverse=True)[:1]                       # one wordmark per fin (a second row would repeat the name)
    for grp in text:
        um = np.zeros(lab.shape, np.uint8)
        for e in grp: um |= e[1].astype(np.uint8)
        ptsm = cv2.findNonZero(um)
        (rcx, rcy), (rw_, rh_), rang = cv2.minAreaRect(ptsm)
        # long side of the rectangle = reading direction of the lettering (fins often carry slanted wordmarks)
        if rw_ < rh_: rw_, rh_, rang = rh_, rw_, rang + 90
        ang = ((rang + 90) % 180) - 90                                   # -90..90, text reads left to right
        col = nice(cen[collections.Counter(e[0] for e in grp).most_common(1)[0][0]])
        wd = rw_ * S * 1.02; cap = rh_ * S; fs = max(10, min(80, cap / .78))
        cxm, cym = mapx(rcx), mapy(rcy)
        if wd < 30: continue
        ext = abs(math.cos(math.radians(ang))) * wd / 2 + abs(math.sin(math.radians(ang))) * fs * .4      # keep the wordmark inside the fin
        yb = cym + abs(math.sin(math.radians(ang))) * wd / 2 + fs * .4
        xl = 14 + max(0., yb - 80) * .25 + 16                                # inner edges of the fin outline at the text height
        xr = min(484., 140 + max(0., cym - 32) * .873) - 16
        room = xr - xl
        if 2 * ext > room and abs(ang) < 20: k = room / (2 * ext); wd *= k; fs *= k; ext = room / 2
        if abs(ang) < 20: cxm = min(max(cxm, xl + ext), xr - ext)
        txt = shortName(name)
        logo += (f'<text transform="translate({cxm:.1f} {cym:.1f}) rotate({ang:.0f})" x="0" y="{.36 * fs:.1f}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-weight="700" font-size="{fs:.0f}" '
                 f'textLength="{wd:.0f}" lengthAdjust="spacingAndGlyphs" fill="{col}">{txt}</text>')
        for e in grp: used.add(id(e[1]))
    ex = []
    for e in emb[:9]:
        if id(e[1]) in used: continue
        s = primitive(e, cen, S, mapx, mapy, W, H, tracer)
        if s: logo += s[0]; ex.append((e[2], s[1]))
    exx = 212.
    if ex: tot = sum(a for a, _ in ex); exx = sum(a * x for a, x in ex) / tot
    return bg, logo, nice(cen[base]), exx

def shortName(name):
    w = [x for x in name.replace('&', ' ').split() if x.lower() not in ('airlines', 'airways', 'air', 'lines', 'aviation', 'airline', 'airlink', 'the', 'international')] or name.split()
    t = w[0][:14]
    return (t.upper() if len(t) <= 4 else t).replace('&', '&amp;').replace('<', '')

def textGroups(small):
    """group small blobs lying on one row (letters)"""
    ss = sorted(small, key=lambda e: e[4][0]); groups = []
    for e in ss:
        for g in groups:
            l = g[-1]; hh = max(l[3][3], e[3][3])
            if abs(e[4][1] - l[4][1]) < .7 * hh and e[3][0] - (l[3][0] + l[3][2]) < 1.6 * hh: g.append(e); break
        else: groups.append([e])
    out = []
    for g in groups:
        if len(g) < 3: continue
        w = max(e[3][0] + e[3][2] for e in g) - min(e[3][0] for e in g); h = max(e[3][3] for e in g)
        if w / max(h, 1) >= 2.2: out.append(g)
    return out

def primitive(e, cen, S, mapx, mapy, W, H, tracer=None):
    l, mk, A, st, ce = e
    col = nice(cen[l]); cx, cy = mapx(ce[0]), mapy(ce[1])
    mk8 = mk.astype(np.uint8)
    cs, hier = cv2.findContours(mk8, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if not cs or hier is None: return None
    outers = [i for i in range(len(cs)) if hier[0][i][3] < 0]; i0 = max(outers, key=lambda i: cv2.contourArea(cs[i]))
    c = cs[i0]; Ao = max(cv2.contourArea(c), 1.0); P = max(cv2.arcLength(c, True), 1.0)
    holes = [cv2.contourArea(cs[i]) for i in range(len(cs)) if hier[0][i][3] == i0]
    holeA = max(holes) if holes else 0
    circ = 4 * math.pi * Ao / P ** 2
    hull = cv2.convexHull(c); Ah = max(cv2.contourArea(hull), 1.0); sol = Ao / Ah
    (rx0, ry0), (rw, rh), ang = cv2.minAreaRect(c); rw, rh = max(rw, 1), max(rh, 1)
    ar = max(rw, rh) / min(rw, rh); fillr = Ao / (rw * rh)
    big, small_ = max(rw, rh) * S, min(rw, rh) * S
    R = math.sqrt(Ao / math.pi) * S
    # ring
    if holeA > .08 * Ao and circ > .5 and ar < 1.7:
        ro = math.sqrt((Ao + holeA) / math.pi) * S; ri = math.sqrt(holeA / math.pi) * S; w = max(4, ro - ri)
        a_, b_ = (rw * S / 2, rh * S / 2) if rw >= rh else (rh * S / 2, rw * S / 2)
        sc = ro / max(a_, 1) if ar < 1.25 else 1
        rs = (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{(a_ if ar>=1.25 else ro) - w/2:.1f}" ry="{(b_ if ar>=1.25 else ro) - w/2:.1f}" fill="none" stroke="{col}" stroke-width="{w:.1f}" transform="rotate({ang:.0f} {cx:.1f} {cy:.1f})"/>' if ar >= 1.25 else
              f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{ro - w/2:.1f}" fill="none" stroke="{col}" stroke-width="{w:.1f}"/>')
        if tracer is not None:                                   # hi-res trace of the whole emblem (ring plus what is inside it) instead of a plain ring
            tr = tracer(e)
            if tr:
                hi = [i for i in range(len(cs)) if hier[0][i][3] == i0]; hi = max(hi, key=lambda i: cv2.contourArea(cs[i]))
                hm = np.zeros(mk8.shape, np.uint8); cv2.drawContours(hm, [cs[hi]], -1, 1, -1)
                extra = ''.join(tracer((l2, hm.astype(bool), A, st, ce), inside=True) or '' for l2 in tracer.inner(hm.astype(bool)))
                return tr + extra, cx
        if tracer is not None:                                   # same-colour parts inside the ring (plane, bird, shield): traced from the hi-res labels, only inside the hole
            hi = [i for i in range(len(cs)) if hier[0][i][3] == i0]; hi = max(hi, key=lambda i: cv2.contourArea(cs[i]))
            hm = np.zeros(mk8.shape, np.uint8); cv2.drawContours(hm, [cs[hi]], -1, 1, -1); hm = cv2.erode(hm, np.ones((3, 3), np.uint8))
            for l2 in tracer.inner(hm.astype(bool)): rs += tracer((l2, hm.astype(bool), A, st, ce), inside=True) or ''
        return rs, cx
    if circ > .78 and sol > .9:
        if ar < 1.25: return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="{col}"/>', cx
        return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{max(rw, rh) * S / 2:.1f}" ry="{min(rw, rh) * S / 2:.1f}" fill="{col}" transform="rotate({ang + (0 if rw >= rh else 90):.0f} {cx:.1f} {cy:.1f})"/>', cx
    if tracer is not None:                                       # everything that is not a clean circle / ring: own simplified trace of the emblem at higher resolution
        t = tracer(e)
        if t: return t, cx
    ap = cv2.approxPolyDP(hull, 0.05 * cv2.arcLength(hull, True), True)[:, 0, :]
    if len(ap) == 3 and sol > .78:
        p = ' '.join(f'{mapx(x):.1f},{mapy(y):.1f}' for x, y in ap)
        return f'<polygon points="{p}" fill="{col}" stroke="{col}" stroke-width="6" stroke-linejoin="round"/>', cx
    if fillr > .82 and sol > .9:
        ww, hh = rw * S, rh * S
        return f'<rect x="{cx - ww/2:.1f}" y="{cy - hh/2:.1f}" width="{ww:.1f}" height="{hh:.1f}" rx="{min(ww, hh) * .12:.1f}" fill="{col}" transform="rotate({ang:.0f} {cx:.1f} {cy:.1f})"/>', cx
    # star: several clear spikes
    defs = []
    try:
        hi = cv2.convexHull(c, returnPoints=False); d = cv2.convexityDefects(c, hi)
        if d is not None: defs = [v / 256. for v in d.reshape(-1, 4)[:, 3] if v / 256. > .22 * math.sqrt(Ao / math.pi)]
    except cv2.error: pass
    if 4 <= len(defs) <= 8 and ar < 1.4 and circ < .62:
        Rr = max(np.linalg.norm(c[:, 0, :] - np.array([ce[0], ce[1]]), axis=1)) * S
        return star(cx, cy, Rr, Rr * .5, len(defs), -90, col), cx
    if (ar >= 2.3 and sol < .9) or (ar >= 1.6 and sol < .6):                                  # swoosh / feather: tapered blade along the long axis with the measured bow
        pts = c[:, 0, :].astype(float); mu = pts.mean(0); u, s_, vt = np.linalg.svd(pts - mu, full_matrices=False); ax = vt[0]; nrm = np.array([-ax[1], ax[0]])
        pr = (pts - mu) @ ax; e0, e1 = mu + ax * pr.min(), mu + ax * pr.max()
        bow = float(np.mean((pts - mu) @ nrm) * 0) + float(np.mean((pts[(pr > pr.min() * .3 + pr.max() * .7 - 1e-9) | True] - (e0 + e1) / 2) @ nrm))
        wid = max(5., Ao / max(np.linalg.norm(e1 - e0), 1) * S * .6)
        P0 = (mapx(e0[0]), mapy(e0[1])); T = (round(mapx(e1[0]), 1), round(mapy(e1[1]), 1))
        return f'<g fill="{col}">{blade(P0, T, wid, bow * S * 1.4)}</g>', cx
    # everything else: coarse rounded blob with the measured size and orientation (own simplified shape)
    ap2 = cv2.approxPolyDP(hull, 0.075 * cv2.arcLength(hull, True), True)[:, 0, :]
    if len(ap2) < 3: return None
    p = ' '.join(f'{mapx(x):.1f},{mapy(y):.1f}' for x, y in ap2)
    return f'<polygon points="{p}" fill="{col}" stroke="{col}" stroke-width="8" stroke-linejoin="round"/>', cx


def sideFin(geo):
    """cut the fin out of a nose-left side view (RGBA array, leading edge facing left)"""
    a, m, top, x0, x1, yt, yb = geo['a'], geo['m'], geo['top'], geo['x0'], geo['x1'], geo['yt'], geo['yb']
    h = yb - yt; L = x1 - x0
    cols = [x for x in range(int(x0 + .62 * L), x1 + 1) if top[x] < yt - .22 * h]
    if len(cols) < 8: return None
    xa, xb = min(cols), max(cols); y0 = int(top[xa:xb + 1].min())
    # fin only: above the fuselage top line (+ a little root)
    sub = a[y0:int(yt + .06 * h), max(0, xa - int(.02 * L)):xb + 1].copy()
    sub[..., 3] = np.where(m[y0:int(yt + .06 * h), max(0, xa - int(.02 * L)):xb + 1], 255, 0)
    if sub.shape[0] < 20 or sub.shape[1] < 20: return None
    return sub[:, ::-1][:, ::-1]   # already nose-left: finDesign mirrors it itself
