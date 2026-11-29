#!/usr/bin/env python3
"""Wave 21: hand-constructed own motifs (no traced outlines) for airlines whose generic replacement lost too much recognisability,
plus clean geometric redesigns of fins that still showed busy structures taken from the references.
Run after redrawLogos.py, in the project root:  SRC=<pristine auto fins> python3 tools/handMotifs.py LIST.tsv"""
import os, sys, json, math
from pathlib import Path
sys.path.insert(0, 'tools')
import redrawLogos as R

# ---------- own motifs, +-50 box ----------
def face(c, bg):      # Alaska / Horizon: stylised face in a fur hood
    hood = ''.join(f'<circle cx="{40 * math.cos(math.radians(a)):.1f}" cy="{-4 + 44 * math.sin(math.radians(a)):.1f}" r="8.5" fill="{c}"/>' for a in range(150, 391, 24))
    return (hood + f'<ellipse cy="4" rx="31" ry="38" fill="{bg}"/><ellipse cy="6" rx="25" ry="32" fill="{c}"/>'
            f'<path d="M-17 -4 L-6 -2 M6 -2 L17 -4" stroke="{bg}" stroke-width="4" stroke-linecap="round"/><path d="M0 2 L-3 14 L3 14" fill="none" stroke="{bg}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-10 24 L10 24" stroke="{bg}" stroke-width="3.4" stroke-linecap="round"/><path d="M-30 30 Q0 54 30 30" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>')
def harp(c, bg):      # Ryanair: Celtic harp, right pillar, curved neck, left sound box, strings of falling length
    P = [(32, -42), (8, -58), (-22, -34), (-36, 8)]                 # neck: cubic bezier
    def neck(x):
        lo, hi = 0.0, 1.0
        for _ in range(30):
            t = (lo + hi) / 2; bx = (1 - t) ** 3 * P[0][0] + 3 * (1 - t) ** 2 * t * P[1][0] + 3 * (1 - t) * t * t * P[2][0] + t ** 3 * P[3][0]
            if bx > x: lo = t
            else: hi = t
        t = (lo + hi) / 2; return (1 - t) ** 3 * P[0][1] + 3 * (1 - t) ** 2 * t * P[1][1] + 3 * (1 - t) * t * t * P[2][1] + t ** 3 * P[3][1]
    strings = ''.join(f'<path d="M{x} {neck(x) + 4:.1f} L{x} 38" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>' for x in (-21, -15, -9, -3, 3, 9, 15, 21))
    return (f'<path d="M30 48 C36 16 28 -18 32 -42" fill="none" stroke="{c}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M32 -42 C8 -58 -22 -34 -36 8" fill="none" stroke="{c}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M-39 6 Q-30 -2 -26 8 Q-20 30 -14 48 L-30 48 Q-42 30 -39 6Z" fill="{c}"/>' + strings)
def hibiscus(c, bg, flower='#E5357F'):      # Hawaiian: frontal face with dark hair and a hibiscus
    pet = ''.join(f'<ellipse cx="0" cy="-12" rx="7.5" ry="13" fill="{flower}" transform="rotate({a})"/>' for a in range(0, 360, 72))
    return (f'<path d="M-34 40 Q-40 -30 0 -44 Q40 -30 34 40 Q22 10 0 10 Q-22 10 -34 40Z" fill="#241048"/><ellipse cy="2" rx="22" ry="29" fill="{c}"/>'
            f'<path d="M-14 -4 Q-9 -8 -4 -4 M4 -4 Q9 -8 14 -4" fill="none" stroke="#241048" stroke-width="3" stroke-linecap="round"/><path d="M-7 14 Q0 20 7 14 Q0 12 -7 14Z" fill="{flower}"/>'
            f'<g transform="translate(-22 -28) scale(.95)">{pet}<circle r="6" fill="#F6C900"/></g>')
def mosaic(c, bg):      # Azul: coloured geometric mosaic
    P = ['#0090D0', '#1F9A57', '#F6C900', '#E5357F', '#7BC043']; out = []
    for i in range(4):
        for j in range(4):
            x, y, col = -44 + i * 22, -44 + j * 22, P[(i * 2 + j) % 5]; k = (i + j * 2) % 3
            if k == 0: out.append(f'<rect x="{x}" y="{y}" width="19" height="19" fill="{col}"/>')
            elif k == 1: out.append(f'<path d="M{x} {y + 19} L{x + 19} {y + 19} L{x + 9.5} {y}Z" fill="{col}"/>')
            else: out.append(f'<circle cx="{x + 9.5}" cy="{y + 9.5}" r="9.5" fill="{col}"/>')
    return ''.join(out)
def crane(c, bg, ring=False):      # Lufthansa family: own crane in flight
    g = (f'<g fill="{c}"><path d="M-8 2 Q-30 -22 -46 -42 Q-12 -38 10 -6Z"/><path d="M2 6 Q-16 -12 -32 -26 Q-2 -26 18 2Z"/>'
         f'<ellipse cx="2" cy="8" rx="30" ry="7" transform="rotate(-16 2 8)"/><circle cx="37" cy="-30" r="5"/><path d="M40 -31 L52 -28 L40 -26Z"/></g>'
         f'<path d="M24 -2 Q36 -12 36 -28" fill="none" stroke="{c}" stroke-width="5.5" stroke-linecap="round"/>'
         f'<path d="M-24 14 L-50 28 M-18 18 L-46 38" stroke="{c}" stroke-width="3" stroke-linecap="round"/>')
    return (f'<circle r="47" fill="none" stroke="{c}" stroke-width="6"/><g transform="scale(.8) translate(0 4)">{g}</g>') if ring else g
def swift(c, bg, ring=True):      # LOT: long slender bird (own construction)
    g = (f'<path d="M-46 36 L38 -32" stroke="{c}" stroke-width="8" stroke-linecap="round"/><circle cx="40" cy="-36" r="6" fill="{c}"/><path d="M44 -38 L54 -42 L46 -32Z" fill="{c}"/>'
         f'<path d="M14 -16 Q-6 -44 -38 -44 Q-20 -22 2 -4Z" fill="{c}"/><path d="M-8 6 Q-34 8 -52 -6 Q-36 22 -22 24Z" fill="{c}"/><path d="M-46 36 L-56 26 L-44 28Z M-46 36 L-38 46 L-36 34Z" fill="{c}"/>')
    return (f'<circle r="47" fill="none" stroke="{c}" stroke-width="6"/><g transform="scale(.72)">{g}</g>') if ring else g
def wingfan(c, bg):      # TAROM: three rising wing stripes
    return ''.join(f'<path d="M{-44 + k * 4} {34 - k * 22} Q{-26 + k * 8} {-6 - k * 20} {10 + k * 8} {-26 - k * 17}" fill="none" stroke="{c}" stroke-width="{11 - k * 1.5}" stroke-linecap="round"/>' for k in range(3))
def falcon(c, bg):      # Gulf Air: falcon with raised wings, hooked beak, fanned tail
    wing = lambda m: (f'<path d="M0 6 Q{-16 * m} -6 {-30 * m} -26 Q{-38 * m} -38 {-52 * m} -42 Q{-44 * m} -26 {-46 * m} -12 Q{-34 * m} 6 0 22Z" fill="{c}"/>'
                      f'<path d="M{-30 * m} -26 L{-40 * m} -30 M{-22 * m} -14 L{-34 * m} -14" stroke="{bg}" stroke-width="2.2" stroke-linecap="round"/>')
    return (wing(1) + wing(-1) + f'<path d="M-9 14 Q0 -6 9 14 L6 36 L0 30 L-6 36Z" fill="{c}"/><path d="M-9 34 L0 50 L9 34Z" fill="{c}"/>'
            f'<circle cx="0" cy="-8" r="7" fill="{c}"/><path d="M3 -10 Q13 -9 11 0 Q8 -4 3 -5Z" fill="{c}"/><circle cx="1.5" cy="-9" r="1.6" fill="{bg}"/>')
def discs(c, bg):      # Olympic Air: five coloured discs in own arrangement
    P = ['#1E90D6', '#F4C300', '#2FA84F', '#E4002B', '#FFFFFF']
    return ''.join(f'<circle cx="{26 * math.cos(math.radians(-90 + k * 72)):.1f}" cy="{26 * math.sin(math.radians(-90 + k * 72)):.1f}" r="17" fill="{P[k]}" fill-opacity=".95"/>' for k in range(5))
def nokbird(c, bg, c2='#F6C900'):      # Nok Air: bird with yellow accents
    return (f'<path d="M-46 18 Q-20 -30 30 -24 Q16 -14 4 2 Q-14 20 -46 18Z" fill="{c}"/><path d="M-20 -2 Q0 -26 34 -20 Q10 -10 -4 6Z" fill="{c2}"/>'
            f'<circle cx="32" cy="-26" r="7" fill="{c}"/><path d="M38 -28 L52 -22 L38 -20Z" fill="{c2}"/><path d="M-46 18 L-52 30 L-34 24Z" fill="{c}"/>')
def globe(c, bg):      # EVA: stylised globe inside an own orange ring
    return (f'<circle r="48" fill="none" stroke="#F06625" stroke-width="7"/><g transform="scale(.72)"><circle r="40" fill="none" stroke="{c}" stroke-width="6"/><ellipse rx="17" ry="40" fill="none" stroke="{c}" stroke-width="4.5"/>'
            f'<path d="M-40 0 L40 0 M-34 -20 L34 -20 M-34 20 L34 20" stroke="{c}" stroke-width="4.5"/></g>')
def sunrise(c, bg):      # RwandAir: rising sun
    rays = ''.join(f'<path d="M-4.5 -34 L0 -50 L4.5 -34Z" fill="{c}" transform="rotate({a})"/>' for a in range(-80, 81, 32))
    return f'<g transform="translate(0 16)"><path d="M-28 0 A28 28 0 0 1 28 0Z" fill="{c}"/>{rays}</g><path d="M-48 24 L48 24" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
def blossom(c, bg, edge='#FFFFFF'):      # China Southern: red kapok blossom
    pet = ''.join(f'<ellipse cx="0" cy="-21" rx="13" ry="22" fill="{c}" stroke="{edge}" stroke-width="3.5" transform="rotate({a})"/>' for a in range(0, 360, 72))
    return pet + f'<circle r="10" fill="{edge}"/>'
def masi(c, bg):      # Fiji: geometric South Sea ornament
    return (f'<path d="M0 -46 L38 0 L0 46 L-38 0Z" fill="none" stroke="{c}" stroke-width="6"/><path d="M0 -22 L18 0 L0 22 L-18 0Z" fill="{c}"/>'
            + ''.join(f'<path d="M-8 -4 L0 -14 L8 -4Z" fill="{c}" transform="translate({x} {y}) rotate({r})"/>' for x, y, r in ((0, -52, 0), (0, 52, 180), (-50, 0, -90), (50, 0, 90))))

# code -> (motif, size, colour args, ring-free?)
SPEC = {
    'ASA': (face, 180, dict(c='#F2F2F2')), 'QXE': (face, 180, dict(c='#F2F2F2')),
    'RYR': (harp, 192, dict(c='#F1C40F')), 'RUK': (harp, 192, dict(c='#F1C40F')),
    'HAL': (hibiscus, 250, dict(c='#F5F5F5')),
    'AZU': (mosaic, 168, dict(c='#fff')), 'ACN': (mosaic, 168, dict(c='#fff')),
    'CLH': (lambda c, bg: crane(c, bg, True), 185, dict(c='#FFFFFF')),
    'LOT': (lambda c, bg: swift(c, bg, True), 185, dict(c='#FFFFFF')),
    'ROT': (wingfan, 180, dict(c='#FFFFFF')),
    'GFA': (falcon, 192, dict(c='#FFFFFF')),
    'OAL': (discs, 210, dict(c='#fff')),
    'NOK': (nokbird, 215, dict(c='#1B5E86')),
    'EVA': (globe, 180, dict(c='#FFFFFF')),
    'RWD': (sunrise, 200, dict(c='#F1C40F')),
    'BBC': (lambda c, bg: crane(c, bg, False), 150, dict(c='#E21B1B')),
    'CSN': (blossom, 168, dict(c='#D6001C')), 'CSG': (blossom, 168, dict(c='#D6001C')),
    'FJI': (masi, 180, dict(c='#E8D9B8')),
}

NOBASE = {'FJI': '#4A1B1B', 'ROT': '#00304A', 'EVA': '#017D44', 'NOK': '#FFFFFF', 'CSG': '#0282BA'}      # fields were only logo remnants: plain colour
# clean geometric redesigns: bg, stripes (b-interval along the trailing edge, colour), extra svg, text (name, colour, cx, cy)
def band(b1, b2, col): return f'<path d="M-60 {1.145 * -60 + b1:.1f} L620 {1.145 * 620 + b1:.1f} L620 {1.145 * 620 + b2:.1f} L-60 {1.145 * -60 + b2:.1f}Z" fill="{col}"/>'
WAVE = lambda y, col: f'<path d="M0 {y} Q130 {y - 22} 257 {y + 4} T514 {y - 6} L514 470 L0 470Z" fill="{col}"/>'
PEAKS = lambda col: f'<path d="M-10 470 L-10 392 L70 330 L120 380 L190 296 L260 372 L310 336 L420 470Z" fill="{col}"/>'
CLEAN = {
    'GTR': ('#315932', band(-105, -72, '#96CD37') + band(-58, -44, '#609078'), ('Galistair', '#E8F5D6', 200, 300)),
    'JAT': ('#E8E0D0', band(-105, -62, '#C07848') + band(-50, -36, '#C0A890'), ('JetSmart', '#3A2A20', 200, 305)),
    'SWU': ('#90C060', PEAKS('#0B3D1E') + PEAKS('#003018').replace('M-10 470', 'M120 470').replace('L420 470', 'L520 470'), ('Sky Alps', '#FFFFFF', 215, 215)),
    'JMA': ('#C00048', band(-105, -78, '#FFFFFF') + band(-62, -52, '#FFFFFF'), ('Jambojet', '#FFFFFF', 200, 305)),
    'FJW': ('#F4F4F4', band(-105, -60, '#D86030') + band(-46, -30, '#6090A8'), ('Fastjet', '#3A3F46', 200, 305)),
    'LJM': ('#001830', WAVE(410, '#D80018'), ('Air Link', '#F0B040', 215, 270)),
    'MAA': ('#90A860', band(-105, -55, '#186048') + band(-40, -26, '#186048'), ('Mas Air', '#0F3B2A', 200, 305)),
    'SET': ('#F4F4F4', band(-105, -64, '#0090C0') + band(-52, -40, '#C0C0C0'), ('Solenta', '#0A4A6E', 200, 305)),
    'VLG': ('#606060', band(-105, -78, '#F6C900') + band(-64, -52, '#D8D8D8'), ('Vueling', '#FFFFFF', 200, 305)),
    'TON': ('#F4F4F4', WAVE(405, '#D86060') + WAVE(432, '#C00018'), ('Lulutai', '#C00018', 215, 280)),
    'AXV': ('#C30610', band(-105, -62, '#434750') + band(-48, -36, '#434750'), ('AVA', '#FFFFFF', 200, 305)),
}

def main():
    rows = [l.rstrip('\r\n').split('\t') for l in open(sys.argv[1], encoding='utf-8-sig')][1:]
    rows = [r for r in rows if len(r) >= 5]; only = set(sys.argv[2:])
    have = {r[0] for r in rows}
    for code in CLEAN:      # clean redesigns missing in the list
        if code not in have: rows.append([code, f'auto-{code.lower()}.svg', '', 'BEREINIGEN', ''])
    idx = json.loads((R.D / 'index.json').read_text())['airlines']
    for code, fname, _, rec, _m in rows:
        if code not in SPEC and code not in CLEAN: continue
        if only and code not in only: continue
        names = sorted({v['name'] for k, v in idx.items() if v.get('file') == fname}, key=len); name = names[0] if names else code
        head, rectXml, base, kids, nd, ncl = R.build(code, name, fname, rec)
        fin = R.finMask(head)
        if code in CLEAN:
            bg, shapes, (txt, tc, tx, ty) = CLEAN[code]
            rectXml = f'<rect width="514" height="462" fill="{bg}"/>'; base = shapes
            m100 = R.raster(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {R.W} {R.H}"><g transform="translate(257 231)">{R.textSvg(txt, 100, "#000")}</g></svg>')
            wn = int(R.np.ptp(R.np.nonzero(m100)[1]) + 1); fs = max(30, min(66, 165 / wn * 100))
            cx, cy, sc = R.place(R.textSvg(txt, fs, tc), tx, ty, 0, fin, scales=[1.0, .92, .84, .76, .68, .6])
            kids = [('text', cx, cy, 0.0, fs * sc, tc, txt)]
        else:
            fn, size, kw = SPEC[code]
            if code in NOBASE:
                rectXml = f'<rect width="514" height="462" fill="{NOBASE[code]}"/>'; base = ''
            c = kw['c']; bgc = R.hexc(R.np.array([int(rectXml.split('fill="#')[1][i:i + 2], 16) for i in (0, 2, 4)]))
            anchor = (200, 255)
            inner_svg = fn(c, bgc)
            cx, cy, sc = R.place(f'<g transform="scale({size / 100:.3f})">{inner_svg}</g>', anchor[0], anchor[1], 0, fin, margin=10, scales=[1.0, .92, .84, .76, .68, .6])
            kids = [('sym', cx, cy, 0, size / 100 * sc, c, inner_svg, code)]
        R.write(code, name, fname, (head, rectXml, base, kids, nd, ncl))
        print(code, 'written', flush=True)

if __name__ == '__main__':
    main()
