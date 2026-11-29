#!/usr/bin/env python3
"""Targeted fin corrections: Air Montenegro, LATAM (LAP/LPE), USAF (RCH), Avelo, WestJet, Virgin Australia, AirAsia X.
Run in the project root after addWave13.py / addSpecials14.py / fixMirroredFins.py."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from addSpecials13 import fin, save, D
from tailLib import sideA, sideB

def txt(x, y, rot, s, size, fill, fam='Helvetica, Arial, sans-serif', w=700, tl=None, style='normal'):
    t = f' textLength="{tl}" lengthAdjust="spacingAndGlyphs"' if tl else ''
    return f'<text transform="translate({x} {y}) rotate({rot})" x="0" y="{size * .36:.0f}" text-anchor="middle" font-family="{fam}" font-weight="{w}" font-style="{style}" font-size="{size}"{t} fill="{fill}">{s}</text>'

def finRot(bg, mk, label):          # rotated wordmark: the port side gets the mirrored reading line, upright glyphs
    return sideA(bg, mk(250, 214, 49), label), sideB(bg, mk(264, 214, -49), label, 257, keep=True)

def mne():
    bird = ('<path d="M95 285 C135 205 245 165 345 188 C305 198 275 214 258 240 C292 236 322 242 348 262 C302 266 262 286 238 322 C228 288 196 268 150 268 C132 272 112 278 95 285Z" fill="#fff"/>'
            '<circle cx="262" cy="212" r="5" fill="#0B2D6B"/>')
    return fin('<rect width="514" height="462" fill="#0B2D6B"/>', bird, 'Air Montenegro fin', 220)
def rch():
    W = '#1B4A93'
    wing = lambda m: ''.join(f'<path d="M{m(165)} {y0} L{m(70 + dx)} {y1} L{m(80 + dx)} {y1 - 20} L{m(168)} {y0 - 22}Z" fill="{W}"/>' for y0, y1, dx in ((292, 238, 0), (312, 266, 18), (330, 296, 40)))
    star = ''.join(f'<polygon points="{" ".join(f"{215 + (22 if j % 2 == 0 else 9) * __import__("math").cos(__import__("math").radians(-90 + 36 * j)):.1f},{296 + (22 if j % 2 == 0 else 9) * __import__("math").sin(__import__("math").radians(-90 + 36 * j)):.1f}" for j in range(10))}" fill="#fff"/>' for _ in (0,))
    logo = wing(lambda x: x) + wing(lambda x: 430 - x) + f'<circle cx="215" cy="296" r="36" fill="{W}"/><circle cx="215" cy="296" r="30" fill="none" stroke="#fff" stroke-width="3"/>' + star
    return fin('<rect width="514" height="462" fill="#818D96"/>', logo, 'USAF fin', 215)
def xax():
    bg = '<rect width="514" height="462" fill="#FFFFFF"/><path d="M-10 -10 L170 -10 L-10 150Z" fill="#EE2B25"/><path d="M300 462 L520 462 L520 400Z" fill="#EE2B25"/>'
    return finRot(bg, lambda x, y, r: txt(x, y, r, 'AirAsia', 88, '#EE2B25', w=800, tl=330, style='italic'), 'AirAsia X fin')
def voz():
    return finRot('<rect width="514" height="462" fill="#FFFFFF"/>', lambda x, y, r: txt(x, y, r, 'Virgin', 130, '#E10A1D', fam="'Snell Roundhand', 'Brush Script MT', 'Segoe Script', cursive", w=700, tl=280, style='italic'), 'Virgin Australia fin')

def strip(files, fills):
    for f in files:
        s = (D / f).read_text()
        for fl in fills: s = re.sub(r'<path d="[^"]*" fill="' + fl + r'"[^>]*/>', '', s)
        (D / f).write_text(s)

def main():
    idx = json.loads((D / 'index.json').read_text())['airlines'] if False else None
    ix = json.loads((D / 'index.json').read_text()); a = ix['airlines']
    save('mneOwn', mne()); save('rchOwn', rch()); save('xaxOwn', xax()); save('vozOwn', voz())
    a['MNE'].update(file='mneOwn.svg', color='#0B2D6B'); a['RCH'].update(file='rchOwn.svg'); a['XAX'].update(file='xaxOwn.svg'); a['VOZ'].update(file='vozOwn.svg')
    for c in ('LAP', 'LPE'): a[c].update(file='auto-lan.svg', color=a['LAN']['color'])
    for f in ('auto-vxp.svg', 'auto-vxp-b.svg'):
        s = (D / f).read_text(); (D / f).write_text(re.sub(r'<text[^>]*>[^<]*</text>', '', s))
    strip(['auto-wja.svg', 'auto-wja-b.svg'], ['#2F99A6', '#79BDC5', '#CAE5E8'])
    (D / 'index.json').write_text(json.dumps(ix, ensure_ascii=False, separators=(',', ':')))
    print('fins fixed')
if __name__ == '__main__': main()
