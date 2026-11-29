#!/usr/bin/env python3
"""Wave 9: own fins for AirAsia (diagonal script lettering) and Frontier (comic wildcat on a sky/mountain fin). Run in the project root after autoLivery.py."""
import json, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tailLib import sideA, sideB, CLIP

D = Path('admin/aircraft/tails')
OUT = '#2B1D15'

# ---------------------------------------------------------------- AirAsia: red fin, white italic lettering along the leading edge
RED = '#E30B2C'
def lettering(cx, cy, ang, col='#FFFFFF'):
    return (f'<text x="{cx}" y="{cy}" text-anchor="middle" transform="rotate({ang} {cx} {cy})" font-family="\'Snell Roundhand\', \'Segoe Script\', \'Brush Script MT\', cursive, Helvetica, Arial, sans-serif" '
            f'font-style="italic" font-weight="800" font-size="140" textLength="410" lengthAdjust="spacingAndGlyphs" fill="{col}" stroke="{col}" stroke-width="3" stroke-linejoin="round">AirAsia</text>')
def airasia():
    a = sideA(f'<rect width="514" height="462" fill="{RED}"/>', lettering(205, 285, 56), 'JetFrame own tail artwork: AirAsia red fin, diagonal lettering')
    # port side = nose-left view, the lettering reads upwards along the mirrored leading edge
    b = (f'<svg xmlns="http://www.w3.org/2000/svg" width="514" height="462" viewBox="0 0 514 462" role="img" aria-label="JetFrame own tail artwork: AirAsia red fin (port side)">'
         f'<defs><clipPath id="tailClip"><path transform="translate(514 0) scale(-1 1)" d="{CLIP}"/></clipPath></defs><g clip-path="url(#tailClip)"><rect width="514" height="462" fill="{RED}"/>'
         + lettering(309, 285, -56) + '</g></svg>')
    return a, b

# ---------------------------------------------------------------- Frontier: comic wildcat head (own drawing, front view, symmetric) on a sky fin with snowy ridges
def cat(cx, cy, s):
    L = lambda d, f, w=5: f'<path d="{d}" fill="{f}" stroke="{OUT}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
    g = f'<g transform="translate({cx} {cy}) scale({s})">'
    g += L('M-80 -56 L-104 -134 L-34 -92Z', '#B98557') + '<path d="M-96 -112 L-104 -134 L-82 -122Z" fill="#2B1D15"/>' + L('M-70 -64 L-88 -112 L-46 -88Z', '#7A4B34', 0)     # ears
    g += L('M80 -56 L104 -134 L34 -92Z', '#B98557') + '<path d="M96 -112 L104 -134 L82 -122Z" fill="#2B1D15"/>' + L('M70 -64 L88 -112 L46 -88Z', '#7A4B34', 0)
    g += L('M0 -100 C62 -100 106 -62 108 -6 C110 52 72 98 0 108 C-72 98 -110 52 -108 -6 C-106 -62 -62 -100 0 -100Z', '#C99A6A')   # head
    g += '<g fill="#8A5A37"><path d="M-8 -96 L0 -66 L8 -96Z"/></g>'                                                                    # forehead mark
    g += '<g fill="#3A2A22"><path d="M-44 30 C-60 38 -62 60 -48 70 C-46 56 -40 44 -34 36Z"/><path d="M44 30 C60 38 62 60 48 70 C46 56 40 44 34 36Z"/></g>'   # dark lip patches
    g += L('M-52 6 C-50 -16 50 -16 52 6 C70 44 38 90 0 92 C-38 90 -70 44 -52 6Z', '#F3E5C9', 4)                                    # muzzle
    for sx in (-1, 1):
        g += f'<g transform="scale({sx} 1)">'
        g += L('M16 -28 C34 -44 62 -40 76 -22 C58 -10 32 -8 16 -28Z', '#F2B632', 4)                                                # eye
        g += f'<ellipse cx="46" cy="-26" rx="4.2" ry="11" fill="{OUT}"/><circle cx="52" cy="-32" r="3" fill="#fff"/>'
        g += f'<path d="M78 -22 C92 -12 100 6 98 22" fill="none" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>'         # tear line
        g += f'<path d="M0 46 C-8 66 -30 66 -40 52" fill="none" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round" transform="scale(-1 1)"/>'
        g += f'<path d="M30 40 L62 34 M30 50 L64 52" stroke="{OUT}" stroke-width="2.5" stroke-linecap="round" opacity=".55"/>'     # whisker lines
        g += '<circle cx="24" cy="54" r="2.4" fill="#5B3A26"/><circle cx="36" cy="58" r="2.4" fill="#5B3A26"/><circle cx="24" cy="66" r="2.4" fill="#5B3A26"/>'
        g += '</g>'
    g += L('M-14 20 L14 20 L0 38Z', '#C46A6A', 4) + f'<path d="M0 38 L0 48" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round"/>'
    g += '<path d="M-92 -42 C-96 -60 -80 -84 -60 -92" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".55"/>'   # comic highlight
    return g + '</g>'

def frontier():
    sky = ('<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1673D6"/><stop offset=".6" stop-color="#4BA3F0"/><stop offset="1" stop-color="#9CD2FA"/></linearGradient></defs>'
           '<rect width="514" height="462" fill="url(#sk)"/>')
    ridge = ('<path d="M0 462 L0 352 L70 300 L128 346 L200 276 L270 338 L340 292 L420 352 L514 316 L514 462Z" fill="#EAF4FF" stroke="#2B1D15" stroke-width="4" stroke-linejoin="round"/>'
             '<path d="M200 276 L226 316 L206 322 L186 312Z M70 300 L94 332 L72 338 L54 326Z M340 292 L366 330 L344 336 L326 326Z" fill="#B8D6F2"/>'
             '<path d="M0 462 L0 410 L120 392 L240 420 L370 396 L514 418 L514 462Z" fill="#D7E9FA" stroke="#2B1D15" stroke-width="4" stroke-linejoin="round"/>')
    bg = sky + ridge
    logo = cat(204, 296, 1.0).replace('<g transform="translate(204 296) scale(1.0)">', '<g transform="translate(204 296) rotate(-10) scale(1.0)">')
    return sideA(bg, logo, 'JetFrame own tail artwork: Frontier wildcat (comic)'), sideB(bg, logo, 'JetFrame own tail artwork: Frontier wildcat (comic)', 204)

def main():
    idx = json.loads((D / 'index.json').read_text()); liv = json.loads((D / 'liveries.json').read_text())
    a, b = airasia(); (D / 'airasia-1.svg').write_text(a); (D / 'airasia-1-b.svg').write_text(b)
    a, b = frontier(); (D / 'frontier-cat.svg').write_text(a); (D / 'frontier-cat-b.svg').write_text(b)
    for codes, f, col in ((('AXM', 'AK', 'AWQ', 'QZ', 'AIQ', 'FD', 'IAD', 'I5'), 'airasia-1.svg', RED), (('FFT', 'F9'), 'frontier-cat.svg', '#1E7FE0')):
        for c in codes:
            if c in idx['airlines']: idx['airlines'][c]['file'] = f; idx['airlines'][c]['color'] = col
            if c in liv['liveries'] and liv['liveries'][c].get('status') == 'draft-auto': liv['liveries'][c]['status'] = 'draft-wave9'
            if f == 'airasia-1.svg' and c in liv['liveries']:
                for z in liv['liveries'][c]['zones']:
                    if z['mode'] == 'text': z.update(script=True, w=.4, color='#FFFFFF', weight=700, text='AirAsia')
    for c in ('WZZ', 'W6', 'WMT', 'WUK', 'WAZ'):                 # Wizz Air: big slanted wordmark in magenta (own lettering), body from the measured magenta/navy rear
        if c in liv['liveries']:
            for z in liv['liveries'][c]['zones']:
                if z['mode'] == 'text': z.update(text='Wizz', color='#C71C79', w=.21, weight=800, italic=True)
            liv['liveries'][c]['status'] = 'draft-wave9'
    (D / 'index.json').write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
    (D / 'liveries.json').write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
    print('wave 9 done')
if __name__ == '__main__': main()
