#!/usr/bin/env python3
"""Specials, wave 13: ANA Honu textures (turtle with head + scute shell), Southwest Freedom One flag texture, fins and paint for the retro / football specials.
Run in the project root after addWave13.py (needs cairosvg, PIL)."""
import json, math, io, copy
from pathlib import Path
import cairosvg
from PIL import Image
from tailLib import sideA, sideB
import sys
D = Path('admin/aircraft/tails')
V = lambda v: (v + 0.1) * 160            # v (0 roof .. 1 belly) -> y in the 1600x192 drawing canvas (stretched to 1600x380 afterwards)

def tex(svg, name):
    png = cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="192" viewBox="0 0 1600 192"><rect width="1600" height="192" fill="#fff"/>{svg}</svg>'.encode())
    Image.open(io.BytesIO(png)).convert('RGB').resize((1600, 380), Image.LANCZOS).save(D / name, optimize=True)

def scutes(clip_id, x0, x1, y0, y1, pal, seam, cw=74, ch=62):
    out = f'<g clip-path="url(#{clip_id})">'
    r = 0
    y = y0
    while y < y1:
        x = x0 - (cw / 2 if r % 2 else 0)
        while x < x1:
            h = (int(x) * 7 + int(y) * 13 + r * 5) % 97
            cx, cy = x + cw / 2 + (h % 9 - 4), y + ch / 2 + (h % 7 - 3)
            pts = ' '.join(f'{cx + cw * .56 * math.cos(math.radians(60 * k + 30)):.1f},{cy + ch * .58 * math.sin(math.radians(60 * k + 30)):.1f}' for k in range(6))
            out += f'<polygon points="{pts}" fill="{pal[h % len(pal)]}" stroke="{seam}" stroke-width="3.2" stroke-linejoin="round"/>'
            x += cw
        y += ch * .78; r += 1
    return out + '</g>'

def honu(pal, seam, face, dark):
    # turtle swimming towards the nose: head on the nose section, shell over the upper fuselage, front flipper below the wing, hind flipper at the tail
    shell = 'M215 72 C300 0 1000 -14 1215 30 C1270 62 1240 124 1050 116 C830 124 430 118 215 72Z'
    head = 'M1180 38 C1290 6 1500 10 1600 52 L1600 92 C1540 124 1330 132 1210 108 C1170 92 1160 58 1180 38Z'
    ffl = 'M960 108 C1010 128 1040 156 1000 184 C950 176 870 160 780 178 C830 150 900 118 960 108Z'
    hfl = 'M380 104 C330 112 280 130 230 158 C300 166 360 150 430 112Z'
    s = f'<defs><clipPath id="sh"><path d="{shell}"/></clipPath><clipPath id="hd"><path d="{head}"/></clipPath><clipPath id="ff"><path d="{ffl}"/></clipPath><clipPath id="hf"><path d="{hfl}"/></clipPath></defs>'
    s += f'<path d="{hfl}" fill="{dark}"/>' + scutes('hf', 220, 440, 100, 170, pal, seam, 40, 36)
    s += f'<path d="{ffl}" fill="{dark}"/>' + scutes('ff', 770, 1060, 100, 190, pal, seam, 44, 38)
    s += f'<path d="{shell}" fill="{dark}"/>' + scutes('sh', 200, 1290, -20, 140, pal, seam)
    s += f'<path d="{shell}" fill="none" stroke="{seam}" stroke-width="4"/>'
    s += f'<path d="{head}" fill="{face}"/>' + scutes('hd', 1160, 1600, 0, 140, [face, face, pal[-1]], seam, 34, 30)
    s += f'<path d="{head}" fill="none" stroke="{dark}" stroke-width="3"/>'
    s += f'<circle cx="1420" cy="58" r="21" fill="#fff"/><circle cx="1424" cy="59" r="13" fill="#10151f"/><circle cx="1429" cy="54" r="4.5" fill="#fff"/>'    # eye
    s += f'<path d="M1330 98 C1420 112 1520 108 1590 82" fill="none" stroke="{dark}" stroke-width="5" stroke-linecap="round"/>'                               # mouth line
    return s

PAL = {'Blue': (['#0B4FB5', '#0B3F9A', '#2F72D3', '#0A56C8'], '#D4E6FB', '#7FA9E3', '#06307A'),
       'Turquoise': (['#12A6B8', '#0E8798', '#3DBFCB', '#18B5C4'], '#DDF4F6', '#8EDCE3', '#0A6572'),
       'Orange': (['#F26A00', '#E05A00', '#FF8A1F', '#FF7A0A'], '#FFE3C8', '#FFB661', '#B83F00')}
def stars_flag():
    s = '<defs><clipPath id="wv"><rect x="0" y="0" width="1600" height="192"/></clipPath></defs>'
    # navy field on the upper fuselage towards the nose, wavy red/white stripes behind and below
    def wave(y0, h, amp, ph, col):
        pts = [(x, y0 + amp * math.sin(x / 150 + ph)) for x in range(0, 1601, 20)]
        top = ' '.join(f'{x},{y:.1f}' for x, y in pts); bot = ' '.join(f'{x},{y + h:.1f}' for x, y in reversed(pts))
        return f'<polygon points="{top} {bot}" fill="{col}"/>'
    for i, (y, h, c) in enumerate([(60, 18, '#C8102E'), (82, 14, '#FFFFFF'), (98, 20, '#C8102E'), (122, 14, '#FFFFFF'), (140, 22, '#C8102E'), (166, 12, '#FFFFFF')]):
        s += wave(y, h, 7, 0.9 * i, c)
    s += '<path d="M0 -10 L1600 -10 L1600 70 C1400 84 1200 62 1000 78 C800 92 600 70 400 84 C250 94 120 76 0 70Z" fill="#0A1F4F"/>'
    for r in range(4):
        for k in range(30):
            x = 40 + k * 54 + (27 if r % 2 else 0); y = 14 + r * 15
            if y > 70 - 6 or x > 1590: continue
            pts = ' '.join(f'{x + 6 * math.cos(math.radians(-90 + 36 * j)) * (1 if j % 2 == 0 else .42):.1f},{y + 6 * math.sin(math.radians(-90 + 36 * j)) * (1 if j % 2 == 0 else .42):.1f}' for j in range(10))
            s += f'<polygon points="{pts}" fill="#fff"/>'
    return s

def fin(bg, logo, label, cx=257):
    lb = f'<g transform="translate({514 - 2 * cx} 0)">{logo}</g>' if logo else ''      # port side: logo stays upright, its centre moves to the mirrored fin position
    return sideA(bg, logo, label), sideB(bg, lb, label, 257, keep=True)
def save(name, ab): (D / (name + '.svg')).write_text(ab[0]); (D / (name + '-b.svg')).write_text(ab[1])

def finBVB():
    logo = ('<circle cx="215" cy="236" r="80" fill="#FDE100"/><circle cx="215" cy="236" r="68" fill="none" stroke="#111" stroke-width="7"/>'
            '<text x="215" y="244" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-weight="900" font-size="52" textLength="104" lengthAdjust="spacingAndGlyphs" fill="#111">BVB</text>'
            '<text x="215" y="286" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" font-weight="900" font-size="30" fill="#111">09</text>')
    return fin('<rect width="514" height="462" fill="#141414"/>', logo, 'BVB fin', 215)
def finBEA():
    logo = ('<rect x="125" y="150" width="120" height="120" fill="#E4202D"/><text x="185" y="228" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-weight="900" font-size="64" textLength="96" lengthAdjust="spacingAndGlyphs" fill="#fff">BEA</text>')
    return fin('<rect width="514" height="462" fill="#F4F4F2"/>', logo, 'BEA retro fin', 185)
def finAUA():
    bg = '<rect width="514" height="462" fill="#FFFFFF"/><rect y="0" width="514" height="125" fill="#D81E32"/><rect y="250" width="514" height="212" fill="#D81E32"/>'
    return fin(bg, '', 'Austrian retro fin')
def finTHY():
    bg = '<rect width="514" height="462" fill="#F6F6F4"/>' + ''.join(f'<rect y="{y}" width="514" height="22" fill="#E30A17"/>' for y in (40, 92, 144, 280, 332, 384))
    logo = '<circle cx="225" cy="225" r="62" fill="#F6F6F4"/><circle cx="225" cy="225" r="46" fill="#E30A17"/><circle cx="238" cy="225" r="37" fill="#F6F6F4"/>'
    return fin(bg, logo, 'Turkish retro fin', 225)
def finQTR():
    logo = ('<circle cx="225" cy="245" r="88" fill="none" stroke="#fff" stroke-width="10"/>'
            '<path d="M120 150 C170 180 215 215 260 262" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M140 140 C190 175 235 215 275 270" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
            '<path d="M245 262 C275 262 305 275 318 300 C290 296 270 302 255 318 C250 298 238 280 245 262Z" fill="#fff"/>')
    return fin('<rect width="514" height="462" fill="#5C0632"/>', logo, 'Qatar retro fin', 225)
def finCFG():
    bg = '<rect width="514" height="462" fill="#F4F6F8"/>' + ''.join(f'<rect y="{y}" width="514" height="9" fill="#1F5FA8"/>' for y in (62, 84, 356, 378))
    logo = '<path d="M95 170 L300 170 L205 320 Z M135 190 L255 190 L205 270Z" fill="#1F5FA8" fill-rule="evenodd"/>'
    return fin(bg, logo, 'Condor retro fin', 200)
def finTUI():
    logo = '<path d="M120 150 L180 150 L180 215 L245 215 L245 150 L305 150 L305 330 L245 330 L245 262 L180 262 L180 330 L120 330Z" fill="#1E5BB8"/>'
    return fin('<rect width="514" height="462" fill="#F7A116"/>', logo, 'TUIfly 50 fin', 212)
def finSXS():
    bg = '<rect width="514" height="462" fill="#7C1022"/>'
    return fin(bg, '', 'VfB special fin')

def main():
    liv = json.loads((D / 'liveries.json').read_text()); sp = liv['specials']['designs']
    for nm, k in (('Blue', 'ANA_HONU_BLUE'), ('Turquoise', 'ANA_HONU_TURQUOISE'), ('Orange', 'ANA_HONU_ORANGE')):
        pal, seam, face, dark = PAL[nm]; tex(honu(pal, seam, face, dark), f'honu{nm}.png'); sp[k]['confirmed'] = True
    tex(stars_flag(), 'swaFreedom.png')
    save('bvbSpecial', finBVB()); save('beaRetro', finBEA()); save('auaRetro', finAUA()); save('thyRetro', finTHY()); save('qtrRetro', finQTR()); save('cfgRetro', finCFG()); save('tuiFifty', finTUI()); save('vfbSpecial', finSXS())

    T = lambda text, color, cx, tw, capH, base, **k: dict(mode='text', text=text, color=color, exact=True, cx=cx, tw=tw, capH=capH, base=base, **k)
    sp['EW_BVB'].update(confirmed=True, paint={'zones': [
        {'mode': 'upper', 'color': '#171717', 'pts': [[0, 0.7], [0.1, 0.76], [0.3, 0.78], [0.7, 0.78], [0.9, 0.74], [1, 0.7]]},
        {'mode': 'line', 'color': '#FDE100', 'pts': [[0, 0.7], [0.1, 0.76], [0.3, 0.78], [0.7, 0.78], [0.9, 0.74], [1, 0.7]], 'w': 0.035, 'off': 0.03, 'x': [0.05, 0.97]},
        T('Eurowings', '#FFFFFF', 0.78, 0.17, 0.14, 0.27, weight=800), T('FANAIRBUS', '#FDE100', 0.60, 0.09, 0.1, 0.27, weight=800, italic=True, solid=True)]},
        tail={'file': 'bvbSpecial.svg', 'color': '#141414'})
    sp['LH_RETRO_747']['paint']['zones'] = [z for z in sp['LH_RETRO_747']['paint']['zones'] if z.get('text') != 'Lufthansa']
    sp['LH_RETRO_747']['paint']['zones'].append(T('Lufthansa', '#10161F', 0.55, 0.2, 0.13, 0.26, weight=700))
    sp['LH_RETRO_747']['confirmed'] = True
    dlh = copy.deepcopy(liv['liveries']['DLH']); dlh.pop('status', None)
    sp['LH_MOUSE'].update(confirmed=True, paint=dlh)
    sp['LH_MOUSE'].pop('tail', None)
    sp['BA_BEA_RETRO'].update(confirmed=True, paint={'zones': [
        {'mode': 'band', 'color': '#101216', 'top': [[0, 0.3], [1, 0.3]], 'bottom': [[0, 0.42], [1, 0.42]], 'x': [0.02, 0.9]},
        {'mode': 'poly', 'color': '#101216', 'pts': [[1.02, 0.1], [0.94, 0.14], [0.9, 0.27], [0.9, 0.62], [0.95, 0.74], [1.02, 0.7]]},
        T('BEA', '#E4202D', 0.82, 0.035, 0.11, 0.41, weight=900, solid=True), T('BEA', '#E4202D', 0.2, 0.035, 0.11, 0.41, weight=900, solid=True)]},
        tail={'file': 'beaRetro.svg', 'color': '#F4F4F2'})
    sp['CFG_RETRO'].update(confirmed=True, paint={'zones': [
        {'mode': 'winBand', 'color': '#1F5FA8', 'half': 0.035, 'off': 0.0, 'x': [0.02, 0.96]},
        {'mode': 'winBand', 'color': '#1F5FA8', 'half': 0.01, 'off': 0.06, 'x': [0.02, 0.96]},
        {'mode': 'poly', 'color': '#0F1114', 'pts': [[1.02, 0.18], [0.985, 0.2], [0.975, 0.5], [1.02, 0.62]]},
        T('Condor - FLUGDIENST', '#1F5FA8', 0.6, 0.3, 0.11, 0.26, weight=600, italic=True)]},
        tail={'file': 'cfgRetro.svg', 'color': '#F4F6F8'})
    sp['AUA_RETRO'].update(confirmed=True, paint={'zones': [
        {'mode': 'poly', 'color': '#D81E32', 'pts': [[0.915, 0.2], [0.87, 0.2], [0.93, 0.52], [0.87, 0.84], [0.915, 0.84], [0.98, 0.52]]},
        T('AUSTRIAN', '#D81E32', 0.68, 0.17, 0.11, 0.26, weight=800, italic=True)]},
        tail={'file': 'auaRetro.svg', 'color': '#FFFFFF'})
    sp['THY_RETRO'].update(confirmed=True, paint={'zones': [
        {'mode': 'line', 'color': '#E30A17', 'pts': [[0, 0.5], [1, 0.46]], 'w': 0.03, 'off': 0.0, 'x': [0.03, 0.96]},
        {'mode': 'line', 'color': '#E30A17', 'pts': [[0, 0.56], [1, 0.52]], 'w': 0.014, 'off': 0.0, 'x': [0.03, 0.96]},
        {'mode': 'line', 'color': '#E30A17', 'pts': [[0, 0.6], [1, 0.56]], 'w': 0.01, 'off': 0.0, 'x': [0.03, 0.96]},
        T('TÜRK HAVA YOLLARI - TURKISH AIRLINES THY', '#14161A', 0.6, 0.44, 0.08, 0.25, weight=800)]},
        tail={'file': 'thyRetro.svg', 'color': '#F6F6F4'})
    sp['QTR_RETRO'].update(confirmed=True, paint={'zones': [
        {'mode': 'winBand', 'color': '#5C0632', 'half': 0.07, 'off': 0.0, 'x': [0.03, 0.96]}]},
        tail={'file': 'qtrRetro.svg', 'color': '#5C0632'})
    sp['TUI_50'].update(confirmed=True, paint={'zones': [
        {'mode': 'poly', 'color': '#4DB1EA', 'pts': [[1.02, -0.2], [0.55, -0.2], [0.62, 0.45], [0.7, 0.66], [1.02, 0.7]]},
        {'mode': 'poly', 'color': '#FFD500', 'pts': [[0.55, -0.2], [0.2, -0.2], [0.19, 0.3], [0.3, 0.5], [0.45, 0.64], [0.62, 0.45]]},
        {'mode': 'winBand', 'color': '#1E5BB8', 'half': 0.012, 'off': 0.0, 'x': [0.02, 0.3]},
        T('TUI', '#E2001A', 0.78, 0.09, 0.35, 0.58, weight=900)]},
        tail={'file': 'tuiFifty.svg', 'color': '#F7A116'})
    sp['SXS_VFB'].update(confirmed=True, paint={'zones': [
        {'mode': 'poly', 'color': '#7C1022', 'pts': [[0.4, -0.2], [0.36, 0.1], [0.38, 0.9], [0.4, 1.2], [-0.1, 1.2], [-0.1, -0.2]]},
        {'mode': 'lower', 'color': '#2A4EA6', 'pts': [[0, 0.8], [0.5, 0.82], [0.8, 0.8], [1, 0.74]]},
        T('STUTTGART KOMMT', '#A5172E', 0.64, 0.4, 0.14, 0.26, weight=700, serif=True),
        T('VfBExpress', '#1E4BA0', 0.74, 0.11, 0.1, 0.5, weight=700)]},
        tail={'file': 'vfbSpecial.svg', 'color': '#7C1022'})
    sp['SWA_FREEDOM'].update(confirmed=True, paint={'zones': [{'mode': 'tex'}], 'tex': 'swaFreedom.png'}, tail={'file': 'southwest-1.svg', 'color': '#FFFFFF'})
    (D / 'liveries.json').write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
    print('specials wave 13 done')
if __name__ == '__main__': main()
