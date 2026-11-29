#!/usr/bin/env python3
"""KLM / KLM Cityhopper fin: own pointed crown + neutral bold lettering 'KML' (no traced letter shapes). Run in the project root."""
import re
from pathlib import Path
D = Path('admin/aircraft/tails')
COL = '#019FD1'
def inner():
    fs = 84
    crown = (f'<g transform="translate(0 -64)"><path d="M-38 8 L-38 -22 L-19 -5 L0 -32 L19 -5 L38 -22 L38 8Z" fill="{COL}"/>'
             f'<rect x="-38" y="12" width="76" height="9" fill="{COL}"/><circle cx="-38" cy="-26" r="5" fill="{COL}"/><circle cx="0" cy="-37" r="5" fill="{COL}"/><circle cx="38" cy="-26" r="5" fill="{COL}"/></g>')
    text = f'<text x="0" y="{fs * .36:.1f}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-weight="700" font-size="{fs}" fill="{COL}">KML</text>'
    return crown + text
def main():
    for c in ('klm', 'klc'):
        a = (D / f'auto-{c}.svg').read_text()
        head, body = a.split('<g clip-path="url(#tailClip)">', 1)
        rect = re.match(r'<rect[^>]*/>', body).group(0)
        head = re.sub(r'aria-label="[^"]*"', f'aria-label="JetFrame own stylised fin: {"KLM" if c == "klm" else "KLM Cityhopper"}"', head, count=1)
        cx, cy, ang = 228.2, 292.2, -22.6
        A = head + '<g clip-path="url(#tailClip)">' + rect + f'<g transform="translate({cx} {cy}) rotate({ang})">{inner()}</g></g></svg>'
        hb = re.sub(r'aria-label="([^"]*)"', r'aria-label="\1 (port side)"', head, count=1)
        B = hb + '<g transform="translate(514 0) scale(-1 1)"><g clip-path="url(#tailClip)">' + rect + f'<g transform="translate({cx} {cy}) scale(-1 1) rotate({-ang})">{inner()}</g></g></g></svg>'
        (D / f'auto-{c}.svg').write_text(A); (D / f'auto-{c}-b.svg').write_text(B)
        print(c, 'crown + KML written')
if __name__ == '__main__': main()
