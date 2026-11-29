#!/usr/bin/env python3
"""Lufthansa fin: ring + own stylised gull (same own symbol as CityLine) instead of a crane drawing. Run in the project root."""
import re
import sys
from pathlib import Path
sys.path.insert(0, 'tools')
from handMotifs import crane
D = Path('admin/aircraft/tails')
def main():
    a = (D / 'lufthansa-1.svg').read_text()
    head = a.split('<g clip-path="url(#tailClip)">', 1)[0]
    head = re.sub(r'aria-label="[^"]*"', 'aria-label="JetFrame own stylised fin: Lufthansa"', head, count=1)
    body = ('<rect width="514" height="462" fill="#05164D"/><circle cx="205" cy="272" r="104" fill="none" stroke="#fff" stroke-width="7"/>'
            '<g transform="translate(200 280) scale(1.75)">' + crane('#fff', '#05164D') + '</g>')
    (D / 'lufthansa-1.svg').write_text(head + '<g clip-path="url(#tailClip)">' + body + '</g></svg>')
    hb = re.sub(r'aria-label="([^"]*)"', r'aria-label="\1 (port side)"', head, count=1)
    (D / 'lufthansa-1-b.svg').write_text(hb + '<g transform="translate(514 0) scale(-1 1)"><g clip-path="url(#tailClip)">' + body + '</g></g></svg>')
    for side, f in (('', 'auto-lhx.svg'), (' (port side)', 'auto-lhx-b.svg')):      # Lufthansa City Airlines: same own fin on its dark navy
        o = (D / f).read_text(); bgc = re.search(r'<rect[^>]*fill="(#[0-9A-Fa-f]{6})"', o).group(1)
        h2 = re.sub(r'aria-label="[^"]*"', f'aria-label="JetFrame own stylised fin: Lufthansa City Airlines{side}"', o.split('<g ')[0], count=1) if False else head.replace('Lufthansa"', f'Lufthansa City Airlines{side}"')
        b2 = body.replace('#05164D', bgc)
        out = h2 + ('<g transform="translate(514 0) scale(-1 1)"><g clip-path="url(#tailClip)">' + b2 + '</g></g></svg>' if side else '<g clip-path="url(#tailClip)">' + b2 + '</g></svg>')
        (D / f).write_text(out)
    print('lufthansa fin written')
if __name__ == '__main__': main()
