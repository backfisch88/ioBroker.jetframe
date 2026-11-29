#!/usr/bin/env python3
"""Specials, wave 14: everything drawn in the livery textures (BEA squares, Turkish flag, Condor turquoise, Qatar bands, TUI checker, VfB crest, Southwest flag, ANA Honu v2) + fins.
Run in the project root after addSpecials13.py."""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from addSpecials13 import tex, fin, save, scutes, D, V
from tailLib import sideA, sideB

def R(x0, x1, v0, v1, col): return f'<rect x="{x0 * 1600:.1f}" y="{V(v0):.1f}" width="{(x1 - x0) * 1600:.1f}" height="{V(v1) - V(v0):.1f}" fill="{col}"/>'
def P(pts, col, extra=''): return '<polygon points="' + ' '.join(f'{x * 1600:.1f},{V(v):.1f}' for x, v in pts) + f'" fill="{col}" {extra}/>'
def TX(txt, cx, v, size, col, w=900, tl=None, fam='Helvetica, Arial, sans-serif', style='normal'):
    t = f' textLength="{tl}" lengthAdjust="spacingAndGlyphs"' if tl else ''
    return f'<text x="{cx * 1600:.1f}" y="{V(v):.1f}" text-anchor="middle" font-family="{fam}" font-weight="{w}" font-style="{style}" font-size="{size}"{t} fill="{col}">{txt}</text>'

# ---------------------------------------------------------------- BEA retro: black window band, black nose, red squares with white BEA
def texBEA():
    s = ''.join(R(a, b, .3, .42, '#101216') for a, b in ((0.02, 0.18), (0.22, 0.8), (0.84, 0.9)))
    s += P([[1.02, .1], [.94, .14], [.9, .27], [.9, .62], [.95, .74], [1.02, .7]], '#101216')
    for cx in (.82, .2):
        s += R(cx - .02, cx + .02, .26, .47, '#E4202D')
    return s
def finBEA():
    bg = '<rect width="514" height="462" fill="#F4F4F2"/><rect x="0" y="-10" width="514" height="68" fill="#101216"/>'
    logo = ('<rect x="125" y="150" width="120" height="120" fill="#E4202D"/><text x="185" y="228" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-weight="900" font-size="64" textLength="96" lengthAdjust="spacingAndGlyphs" fill="#fff">BEA</text>'
            '<text x="190" y="40" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-weight="700" font-size="26" fill="#fff">G-EUPJ</text>')
    return fin(bg, logo, 'BEA retro fin', 185)

# ---------------------------------------------------------------- Turkish retro: stripes above and below the windows, flag at the front
def texTHY():
    s = ''.join(R(.03, .96, v, v + h, '#E30A17') for v, h in ((.245, .014), (.27, .008), (.292, .005), (.415, .016), (.445, .009), (.468, .005)))
    fx, fy = .875 * 1600, V(.27)
    s += f'<rect x="{fx}" y="{fy}" width="30" height="20" fill="#E30A17"/><circle cx="{fx + 11}" cy="{fy + 10}" r="5.5" fill="#fff"/><circle cx="{fx + 12.6}" cy="{fy + 10}" r="4.4" fill="#E30A17"/>'
    return s

# ---------------------------------------------------------------- Condor retro: turquoise cheatline, V logo at the nose
CT = '#18A3BC'
def texCFG():
    s = R(.02, .97, .335, .39, CT) + R(.02, .97, .41, .418, CT)
    s += P([[.985, .08], [.93, .08], [.9585, .2]], CT) + P([[.97, .09], [.945, .09], [.9575, .15]], '#F8F9FA')
    s += P([[.975, .02], [.915, .02], [.945, .17]], 'none', f'stroke="{CT}" stroke-width="4"')
    return s
def finCFG():
    bg = '<rect width="514" height="462" fill="#F4F6F8"/>' + ''.join(f'<rect y="{y}" width="514" height="9" fill="{CT}"/>' for y in (62, 84, 356, 378))
    logo = f'<path d="M95 170 L300 170 L205 320 Z M135 190 L255 190 L205 270Z" fill="{CT}" fill-rule="evenodd"/>'
    return fin(bg, logo, 'Condor retro fin', 200)

# ---------------------------------------------------------------- Qatar retro 2021: two maroon bands
def texQTR(): return R(.03, .96, .24, .275, '#7A1B45') + R(.03, .96, .43, .54, '#7A1B45')

# ---------------------------------------------------------------- TUI 50 years: checker row, Hapag-Lloyd stripes at the rear
def texTUI():
    s = ''
    x = .43 * 1600
    k = 0
    while x < .8 * 1600:
        for j in range(2):
            if (k + j) % 2 == 0: s += f'<rect x="{x:.1f}" y="{V(.53) + j * 6:.1f}" width="9" height="6" fill="#111"/>'
        x += 9; k += 1
    s += R(.03, .21, .36, .41, '#1E5BB8') + R(.03, .3, .44, .53, '#F28C1B')
    return s

# ---------------------------------------------------------------- VfB: dark red rear with big letters and crest, blue belly
def texVFB():
    s = P([[.4, -.1], [.36, .1], [.38, .9], [.4, 1.1], [-.1, 1.1], [-.1, -.1]], '#7C1022')
    s += P([[0, .8], [.5, .83], [.8, .8], [1.02, .74], [1.02, 1.1], [0, 1.1]], '#2A4EA6')
    s += TX('VfB', .13, .62, 130, '#B01530', 900, 280, style='italic')
    cx, cy = .27 * 1600, V(.38)
    s += f'<path d="M{cx - 52} {cy - 48} L{cx + 52} {cy - 48} L{cx + 52} {cy + 14} C{cx + 52} {cy + 46} {cx + 20} {cy + 58} {cx} {cy + 64} C{cx - 20} {cy + 58} {cx - 52} {cy + 46} {cx - 52} {cy + 14}Z" fill="#E6C84A" stroke="#7a5f10" stroke-width="3"/>'
    s += f'<path d="M{cx - 52} {cy - 48} L{cx + 52} {cy - 48} L{cx + 52} {cy - 14} L{cx - 52} {cy - 14}Z" fill="#D3142B"/>'
    s += f'<text x="{cx}" y="{cy - 20}" text-anchor="middle" font-family="Georgia, serif" font-weight="700" font-size="26" textLength="80" lengthAdjust="spacingAndGlyphs" fill="#333">VfB</text>'
    s += f'<path d="M{cx - 30} {cy + 30} L{cx - 18} {cy} L{cx - 6} {cy + 22} L{cx + 6} {cy - 4} L{cx + 18} {cy + 24} L{cx + 30} {cy + 4}" fill="none" stroke="#222" stroke-width="5"/>'
    return s
def finSXS():
    bg = '<rect width="514" height="462" fill="#7C1022"/>'
    logo = ('<path d="M150 60 C240 30 320 90 330 170 C310 200 330 250 290 290 C260 320 230 300 215 330 C200 360 150 350 140 310 C120 270 150 240 135 200 C115 160 130 100 150 60Z" fill="#C4122E"/>'
            '<path d="M210 120 C240 110 270 130 270 160 C250 150 230 150 215 170Z" fill="#2A0610"/><circle cx="232" cy="136" r="6" fill="#F6D9DE"/>')
    return fin(bg, logo, 'VfB special fin', 230)

# ---------------------------------------------------------------- Southwest Freedom One: big stars on the forward fuselage, waving stripes behind
def texSWA():
    def wave(y0, h, amp, ph, col):
        pts = [(x, y0 + amp * math.sin(x / 120 + ph)) for x in range(-20, 1621, 20)]
        top = ' '.join(f'{x},{y:.1f}' for x, y in pts); bot = ' '.join(f'{x},{y + h:.1f}' for x, y in reversed(pts))
        return f'<polygon points="{top} {bot}" fill="{col}"/>'
    s = ''
    ys = [20, 52, 80, 108, 136, 160]
    for i, (y, h, c) in enumerate(zip(ys, [30, 26, 26, 26, 26, 24], ['#C8102E', '#F1F1F1', '#C8102E', '#F1F1F1', '#C8102E', '#F1F1F1'])):
        s += wave(y, h, 8, 0.8 * i, c)
    s += '<path d="M650 -20 L1620 -20 L1620 176 C1500 186 1380 160 1250 170 C1060 184 900 150 760 150 C700 150 660 120 650 80Z" fill="#0A1F4F"/>'
    for r, n in enumerate((6, 5, 6, 5)):
        for k in range(n):
            x = 790 + k * 128 + (0 if n == 6 else 64); y = 40 + r * 34
            pts = ' '.join(f'{x + 17 * math.cos(math.radians(-90 + 36 * j)) * (1 if j % 2 == 0 else .42):.1f},{y + 17 * math.sin(math.radians(-90 + 36 * j)) * (1 if j % 2 == 0 else .42):.1f}' for j in range(10))
            s += f'<polygon points="{pts}" fill="#fff"/>'
    return s

# ---------------------------------------------------------------- ANA Flying Honu v2
def turtleSmall(cx, cy, k, pal, seam, dark):
    sh = f'M{cx - 46 * k} {cy} C{cx - 40 * k} {cy - 34 * k} {cx + 40 * k} {cy - 34 * k} {cx + 46 * k} {cy} C{cx + 30 * k} {cy + 22 * k} {cx - 30 * k} {cy + 22 * k} {cx - 46 * k} {cy}Z'
    s = f'<ellipse cx="{cx + 56 * k}" cy="{cy - 4 * k}" rx="{15 * k}" ry="{11 * k}" fill="{dark}"/>'
    s += f'<path d="M{cx - 20 * k} {cy + 10 * k} C{cx - 36 * k} {cy + 34 * k} {cx - 50 * k} {cy + 34 * k} {cx - 54 * k} {cy + 20 * k}Z M{cx + 20 * k} {cy + 10 * k} C{cx + 36 * k} {cy + 34 * k} {cx + 50 * k} {cy + 34 * k} {cx + 54 * k} {cy + 20 * k}Z" fill="{dark}"/>'
    s += f'<path d="{sh}" fill="{pal[0]}" stroke="{dark}" stroke-width="{3 * k}"/>'
    s += ''.join(f'<path d="M{cx + i * 20 * k} {cy - 22 * k} L{cx + i * 20 * k} {cy + 14 * k}" stroke="{seam}" stroke-width="{2.5 * k}"/>' for i in (-1, 0, 1))
    return s
def honu2(pal, seam, face, dark):
    shell = 'M620 96 C650 18 900 -22 1160 -14 C1320 -8 1390 30 1380 84 C1370 126 1220 128 1080 120 C900 128 700 140 620 96Z'
    head = 'M1330 60 C1400 26 1540 28 1600 70 L1600 108 C1560 140 1420 150 1350 126 C1310 108 1300 80 1330 60Z'
    ffl = 'M1150 112 C1200 120 1230 150 1190 186 C1110 190 940 186 780 192 C860 176 900 140 960 122 C1030 108 1100 104 1150 112Z'
    hfl = 'M760 118 C700 126 640 150 600 176 C680 184 760 168 800 130Z'
    s = f'<defs><clipPath id="sh"><path d="{shell}"/></clipPath><clipPath id="hd"><path d="{head}"/></clipPath><clipPath id="ff"><path d="{ffl}"/></clipPath></defs>'
    s += f'<path d="{hfl}" fill="{pal[1]}" stroke="{dark}" stroke-width="3"/>'
    s += f'<path d="{ffl}" fill="{pal[1]}" stroke="{dark}" stroke-width="3"/>' + scutes('ff', 760, 1240, 100, 200, pal, seam, 50, 40)
    s += f'<path d="{shell}" fill="{dark}"/>' + scutes('sh', 600, 1400, -30, 140, pal, seam, 112, 84)
    s += f'<path d="M640 100 C700 132 900 134 1080 126 C1220 130 1360 126 1378 90" fill="none" stroke="{seam}" stroke-width="7"/><path d="{shell}" fill="none" stroke="{dark}" stroke-width="4"/>'
    s += f'<path d="{head}" fill="{face}" stroke="{dark}" stroke-width="3"/>' + scutes('hd', 1300, 1600, 20, 160, [face, face, pal[-1]], seam, 40, 34)
    s += f'<circle cx="1470" cy="72" r="20" fill="#fff"/><circle cx="1474" cy="73" r="12" fill="#10151f"/><circle cx="1479" cy="68" r="4" fill="#fff"/><path d="M1370 112 C1450 126 1540 122 1596 100" fill="none" stroke="{dark}" stroke-width="5" stroke-linecap="round"/>'
    s += turtleSmall(330, 108, 1.15, pal, seam, dark) + turtleSmall(520, 128, .75, pal, seam, dark)
    return s
def finANA():
    t = lambda x, a: f'<text transform="translate({x} 215) rotate({a})" x="0" y="52" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-weight="900" font-style="italic" font-size="150" textLength="330" lengthAdjust="spacingAndGlyphs" fill="#1E3D9C">ANA</text>'
    bg = '<rect width="514" height="462" fill="#FFFFFF"/>'
    return sideA(bg, t(190, 40), 'ANA fin'), sideB(bg, t(324, -40), 'ANA fin', 257, keep=True)

def main():
    liv = json.loads((D / 'liveries.json').read_text()); sp = liv['specials']['designs']
    T = lambda text, color, cx, tw, capH, base, **k: dict(mode='text', text=text, color=color, exact=True, cx=cx, tw=tw, capH=capH, base=base, **k)
    from addSpecials13 import PAL
    for nm, k in (('Blue', 'ANA_HONU_BLUE'), ('Turquoise', 'ANA_HONU_TURQUOISE'), ('Orange', 'ANA_HONU_ORANGE')):
        pal, seam, face, dark = PAL[nm]; tex(honu2(pal, seam, face, dark), f'honu{nm}.png'); sp[k]['tail'] = {'file': 'anaFin.svg', 'color': '#FFFFFF'}
    save('anaFin', finANA())
    tex(texSWA(), 'swaFreedom.png')
    tex(texBEA(), 'beaRetro.png'); save('beaRetro', finBEA())
    tex(texTHY(), 'thyRetro.png'); tex(texCFG(), 'cfgRetro.png'); save('cfgRetro', finCFG())
    tex(texQTR(), 'qtrRetro.png'); tex(texTUI(), 'tuiFifty.png'); tex(texVFB(), 'vfbSpecial.png'); save('vfbSpecial', finSXS())

    sp['BA_BEA_RETRO']['paint'] = {'zones': [{'mode': 'tex'}, T('BEA', '#FFFFFF', 0.82, 0.032, 0.1, 0.4, weight=900), T('BEA', '#FFFFFF', 0.2, 0.032, 0.1, 0.4, weight=900)], 'tex': 'beaRetro.png'}
    sp['THY_RETRO']['paint'] = {'zones': [{'mode': 'tex'}, T('TÜRK HAVA YOLLARI - TURKISH AIRLINES THY', '#14161A', 0.6, 0.44, 0.08, 0.25, weight=800)], 'tex': 'thyRetro.png'}
    sp['CFG_RETRO']['paint'] = {'zones': [{'mode': 'tex'}, T('Condor - Flugdienst', CT, 0.6, 0.3, 0.13, 0.27, script=True, italic=True, weight=500)], 'tex': 'cfgRetro.png'}
    sp['QTR_RETRO']['paint'] = {'zones': [{'mode': 'tex'}, T('QATAR AIRWAYS', '#FFFFFF', 0.8, 0.14, 0.07, 0.5, weight=800)], 'tex': 'qtrRetro.png', 'engine': '#F4F4F2'}
    sp['QTR_RETRO97'] = {'name': 'Qatar Airways 1997 Retro', 'base': 'QTR', 'confirmed': True, 'tail': {'file': 'qatar-airways-1.svg', 'color': '#FFFFFF'},
                         'paint': {'zones': [T('QATAR AIRWAYS', '#7A1B45', 0.82, 0.16, 0.08, 0.26, weight=700), T('قطر', '#7A1B45', 0.7, 0.07, 0.1, 0.26, weight=700)]}}
    liv['specials']['regs']['A7-BOC'] = 'QTR_RETRO97'
    sp['TUI_50']['paint']['zones'] = [z for z in sp['TUI_50']['paint']['zones'] if z.get('mode') != 'winBand'] + [{'mode': 'tex'}]; sp['TUI_50']['paint']['tex'] = 'tuiFifty.png'
    sp['SXS_VFB']['paint'] = {'zones': [{'mode': 'tex'}, T('STUTTGART KOMMT', '#A5172E', 0.64, 0.4, 0.14, 0.26, weight=700, serif=True), T('VfBExpress', '#1E4BA0', 0.74, 0.11, 0.1, 0.5, weight=700)], 'tex': 'vfbSpecial.png', 'engine': '#2A4EA6'}
    sp['SWA_FREEDOM']['paint'] = {'zones': [{'mode': 'tex'}], 'tex': 'swaFreedom.png', 'engine': '#1A2F6B'}
    # Dortmund: current livery (since 2025), logo altered to ABC 09
    bvb = '<rect width="514" height="462" fill="#FDE100"/>' + ''.join(f'<path d="M{x} -10 L{x + 62} -10 L{x + 62 + 380} 460 L{x + 380} 460Z" fill="#111"/>' for x in (-120, -360))
    roundel = ('<circle cx="215" cy="236" r="84" fill="#FDE100" stroke="#111" stroke-width="5"/><circle cx="215" cy="236" r="70" fill="none" stroke="#111" stroke-width="8"/>'
               '<text x="215" y="244" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-weight="900" font-size="50" textLength="102" lengthAdjust="spacingAndGlyphs" fill="#111">ABC</text>'
               '<text x="215" y="288" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-weight="900" font-size="30" fill="#111">09</text>')
    save('bvbSpecial', fin(bvb, roundel, 'ABC 09 fin', 215))
    sp['EW_BVB']['paint'] = {'zones': [
        {'mode': 'upper', 'color': '#171717', 'pts': [[0, 0.78], [0.1, 0.82], [0.3, 0.84], [0.7, 0.84], [0.9, 0.8], [1, 0.76]]},
        T('ABC09', '#2C2C2C', 0.5, 0.8, 0.62, 0.66, weight=900, solid=True, keepWin=True),
        T('BORUSSIA', '#FDE100', 0.29, 0.235, 0.13, 0.28, weight=900, italic=True, solid=True), T('DORTMUND', '#FDE100', 0.29, 0.235, 0.14, 0.45, weight=900, italic=True, solid=True),
        T('Eurowings', '#FFFFFF', 0.71, 0.176, 0.15, 0.31, weight=800), T('MANNSCHAFTSAIRBUS', '#FDE100', 0.7, 0.175, 0.09, 0.57, weight=800, solid=True)]}
    (D / 'liveries.json').write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
    print('specials wave 14 done')
if __name__ == '__main__': main()
