#!/usr/bin/env python3
"""Wave 10: SunExpress space-themed special (TC-SPO): white nose, blue-to-dark fuselage gradient with stars, dark nebula fin. Own artwork, no third-party logos or wordmarks. Run in the project root after addWave9.py."""
import json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tailLib import sideA, sideB

D = Path('admin/aircraft/tails')

def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def hexc(c): return '#%02X%02X%02X' % c
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

# ---------------------------------------------------------------- fin: night sky with nebula clouds, ringed planet, comet and stars
def fin():
    rnd = random.Random(7)
    defs = ('<defs><linearGradient id="nb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1B1030"/><stop offset=".55" stop-color="#0E0B24"/><stop offset="1" stop-color="#090818"/></linearGradient>'
            '<radialGradient id="g1"><stop offset="0" stop-color="#C2488F" stop-opacity=".95"/><stop offset="1" stop-color="#C2488F" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="g2"><stop offset="0" stop-color="#6A3FCB" stop-opacity=".95"/><stop offset="1" stop-color="#6A3FCB" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="g3"><stop offset="0" stop-color="#F0A648" stop-opacity=".9"/><stop offset="1" stop-color="#F0A648" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="g4"><stop offset="0" stop-color="#2F7BE0" stop-opacity=".9"/><stop offset="1" stop-color="#2F7BE0" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="pl" cx=".35" cy=".3"><stop offset="0" stop-color="#F6D9A8"/><stop offset=".6" stop-color="#C9824A"/><stop offset="1" stop-color="#5A2F2A"/></radialGradient></defs>')
    bg = defs + '<rect width="514" height="462" fill="url(#nb)"/>'
    for cx, cy, r, g in ((120, 80, 170, 'g3'), (150, 330, 190, 'g2'), (340, 300, 160, 'g1'), (260, 150, 120, 'g4'), (90, 420, 120, 'g1')):
        bg += f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r*.7:.0f}" fill="url(#{g})" transform="rotate({rnd.randint(-30,30)} {cx} {cy})"/>'
    st = ''
    for i in range(70):
        x, y = rnd.uniform(0, 514), rnd.uniform(0, 462); r = rnd.choice((.9, 1.1, 1.4, 1.8, 2.4)); o = rnd.uniform(.55, 1)
        st += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{o:.2f}"/>'
    for cx, cy, s in ((60, 120, 9), (120, 250, 7), (230, 60, 8), (300, 190, 6), (190, 380, 7), (330, 380, 9)):                 # twinkling four-point stars
        st += f'<path d="M{cx} {cy-s*1.9} L{cx+s*.28} {cy-s*.28} L{cx+s*1.9} {cy} L{cx+s*.28} {cy+s*.28} L{cx} {cy+s*1.9} L{cx-s*.28} {cy+s*.28} L{cx-s*1.9} {cy} L{cx-s*.28} {cy-s*.28}Z" fill="#fff" opacity=".95"/>'
    # ringed planet
    px, py = 215, 250
    pl = (f'<g transform="rotate(-24 {px} {py})"><ellipse cx="{px}" cy="{py}" rx="86" ry="20" fill="none" stroke="#E7C9A0" stroke-width="7" opacity=".55"/>'
          f'<circle cx="{px}" cy="{py}" r="40" fill="url(#pl)"/>'
          f'<path d="M{px-86} {py} A86 20 0 0 0 {px+86} {py}" fill="none" stroke="#F3DDB8" stroke-width="7" opacity=".95"/></g>')
    # comet with tail
    cm = ('<path d="M330 90 C270 120 230 140 160 176" fill="none" stroke="#9CD0FF" stroke-width="6" stroke-linecap="round" opacity=".35"/>'
          '<path d="M330 90 C280 112 240 130 190 152" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".7"/>'
          '<circle cx="332" cy="89" r="8" fill="#fff"/><circle cx="332" cy="89" r="16" fill="#9CD0FF" opacity=".35"/>')
    logo = st + pl + cm
    return sideA(bg, logo, 'JetFrame own tail artwork: SunExpress space special (nebula fin)'), sideB(bg, logo, 'JetFrame own tail artwork: SunExpress space special (nebula fin)', 250)

# ---------------------------------------------------------------- fuselage zones
def star4(cx, cy, s):          # xn is fuselage length, v is fuselage height: the star is drawn 7.5x taller in v to look square
    k = 7.5
    return [[cx, cy - s * k], [cx + s * .22, cy - s * k * .22], [cx + s, cy], [cx + s * .22, cy + s * k * .22], [cx, cy + s * k], [cx - s * .22, cy + s * k * .22], [cx - s, cy], [cx - s * .22, cy - s * k * .22]]

def zones():
    rnd = random.Random(11)
    A, B, C, Dk = rgb('#2A63D6'), rgb('#1A3FA0'), rgb('#141F5E'), rgb('#190F36')
    def col(x):                                    # colour along the fuselage, 0.60 (front of the blue) .. 0 (tail)
        t = max(0, min(1, x / .60))
        if t > .55: return lerp(B, A, (t - .55) / .45)
        if t > .22: return lerp(C, B, (t - .22) / .33)
        return lerp(Dk, C, t / .22)
    def edge(v, x0=.585):                          # wavy front edge of the blue, slanted: further forward at the belly
        return x0 + .05 * v + .012 * math.sin(v * 9.0)
    stars = []
    for _ in range(46):
        x = rnd.uniform(.02, .60); v = rnd.uniform(.08, .9)
        if x > edge(v) - .015: continue
        stars.append(star4(round(x, 3), round(v, 3), rnd.choice((.0034, .0046, .006, .008, .011))))
    for x, v in ((.56, .30), (.545, .62), (.575, .82), (.52, .12)):                     # stars crossing into the white part
        stars.append(star4(x + .035, v, .007))
    swoosh = [[.40, 1.0], [.31, .76], [.22, .66], [.14, .66], [.07, .72], [.08, .80], [.15, .76], [.23, .78], [.31, .88], [.38, 1.04]]    # light arc low on the rear fuselage
    out = []
    VS = (-.2, 0, .2, .4, .6, .8, 1.0, 1.2)
    right = [[edge(v), v] for v in VS]; left = [[-.08, v] for v in reversed(VS)]
    z = dict(mode='poly', color=hexc(B), grad=[[0, hexc(Dk)], [.14, hexc(rgb('#141F5E'))], [.30, hexc(B)], [.5, hexc(A)], [.7, hexc(A)]],
             pts=[[round(u, 4), round(w, 4)] for u, w in right + left], **{'except': [[[round(u, 4), round(w, 4)] for u, w in q] for q in stars + [swoosh]]})
    out.append(z)
    out.append(dict(mode='poly', color='#78B8F6', pts=[[round(a, 4), round(b, 4)] for a, b in swoosh]))
    out.append(dict(mode='disc', color='#F9B000', nx=.93, v=.6, r=.14, sp=.5, n=12, hole=.09))
    out.append(dict(mode='disc', color='#EE7410', nx=.93, v=.6, r=.07))
    out.append(dict(mode='text', text='SunExpress', color='#123A86', cx=.76, w=.2, weight=700))
    return out


# ---------------------------------------------------------------- helicopter operators (own simple designs, approximate): only these are painted on helicopter types
def hfin(name, bg, logo, lx=205):
    return sideA(bg, logo, 'JetFrame own tail artwork: ' + name), sideB(bg, logo, 'JetFrame own tail artwork: ' + name, lx)

def heliDesigns():
    W = '#FFFFFF'
    rect = lambda c: f'<rect width="514" height="462" fill="{c}"/>'
    D = {}
    # ADAC Luftrettung: yellow, dark lettering
    D['HELI_ADAC'] = dict(name='ADAC Luftrettung', file='heli-adac.svg', color='#FFCC00', heli=True,
        paint=dict(zones=[dict(mode='fill', color='#FFCC00'), dict(mode='text', text='ADAC Luftrettung', color='#1A1A1A', cx=.3, w=.22, weight=700, fixed=True, boom=True)], engine='#FFCC00', stab='#FFCC00'),
        art=hfin('ADAC Luftrettung heli fin', rect('#FFCC00'), ''))
    # DRF Luftrettung: red, white belly, white lettering
    D['HELI_DRF'] = dict(name='DRF Luftrettung', file='heli-drf.svg', color='#D6001C', heli=True,
        paint=dict(zones=[dict(mode='fill', color='#D6001C', **{'except': [[[-.2, .76], [1.2, .76], [1.2, 1.3], [-.2, 1.3]]]}), dict(mode='text', text='DRF Luftrettung', color=W, cx=.3, w=.22, weight=700, fixed=True, boom=True)], engine='#D6001C', stab='#D6001C'),
        art=hfin('DRF Luftrettung heli fin', rect('#D6001C'), ''))
    # Rega: red with the white cross patch on the cabin and a white cross on the fin
    cross = '<rect x="176" y="190" width="50" height="130" fill="#fff"/><rect x="136" y="230" width="130" height="50" fill="#fff"/>'
    D['HELI_REGA'] = dict(name='Rega', file='heli-rega.svg', color='#E30613', heli=True,
        paint=dict(zones=[dict(mode='fill', color='#E30613', **{'except': [[[.63, -.2], [.76, -.2], [.64, 1.05], [.5, 1.05]], [[-.2, .93], [1.2, .93], [1.2, 1.3], [-.2, 1.3]]]}), dict(mode='text', text='rega', color=W, cx=.3, w=.12, weight=800, fixed=True, boom=True)], engine='#E30613', stab='#E30613'),
        art=hfin('Rega heli fin', rect('#E30613'), cross, 201))
    return D

HELI_CODES = {'RGA': 'HELI_REGA', 'SAZ': 'HELI_REGA', 'AMB': 'HELI_DRF'}
HELI_OWNERS = [{'match': 'adac', 'design': 'HELI_ADAC'}, {'match': 'drf', 'design': 'HELI_DRF'}, {'match': 'deutsche rettungsflugwacht', 'design': 'HELI_DRF'}, {'match': 'rega', 'design': 'HELI_REGA'}]

def main_heli(liv):
    D = heliDesigns(); out = {}
    for k, d in D.items():
        a, b = d.pop('art'); (Path(D_DIR) / d['file']).write_text(a); (Path(D_DIR) / d['file'].replace('.svg', '-b.svg')).write_text(b)
        out[k] = d
    liv['heli'] = {'source': 'JetFrame own simple helicopter operator designs (approximate)', 'designs': out, 'codes': HELI_CODES, 'owners': HELI_OWNERS}

D_DIR = str(D)

def main():
    idx = json.loads((D / 'index.json').read_text()); liv = json.loads((D / 'liveries.json').read_text())
    a, b = fin(); (D / 'sunexpress-space.svg').write_text(a); (D / 'sunexpress-space-b.svg').write_text(b)
    d = liv['specials']['designs']['SXS_STREK']
    d['name'] = 'SunExpress space special'; d['confirmed'] = True
    d['paint'] = {'zones': zones()}
    d['tail'] = {'file': 'sunexpress-space.svg', 'color': '#150F2E'}
    main_heli(liv)
    for c in ('FFT', 'F9'):                                      # Frontier: the aircraft carries just FRONTIER
        for z in liv['liveries'].get(c, {}).get('zones', []):
            if z['mode'] == 'text': z['text'] = 'FRONTIER'
    (D / 'liveries.json').write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
    print('wave 10 done', len(d['paint']['zones']), 'zones')
if __name__ == '__main__': main()
