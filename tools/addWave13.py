#!/usr/bin/env python3
"""Wave 13: easyJet fin + wording, hand-made fins restored where they beat the generated ones (handTails.json), FedEx retro special (N884FD).
Run in the project root after addWave11.py."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tailLib import sideA, sideB

D = Path('admin/aircraft/tails')
OR, WH = '#FF6500', '#FFFFFF'

def ezText(cx, cy, ang):
    return (f'<text transform="translate({cx} {cy}) rotate({ang})" x="0" y="36" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" '
            f'font-weight="700" font-size="100" textLength="372" lengthAdjust="spacingAndGlyphs" fill="{WH}">easyJet</text>')
def easyFin():
    bg = f'<rect width="514" height="462" fill="{OR}"/>'
    lab = 'JetFrame own tail artwork: easyJet fin'
    return sideA(bg, ezText(250, 214, 49), lab), sideB(bg, ezText(264, 214, -49), lab, 257, keep=True)

def fedexFin():                                                   # purple leading part, orange pin stripe, white trailing part
    bg = '<rect width="514" height="462" fill="#FFFFFF"/>'
    bg += '<path d="M12 20 L354 426 L520 426 L520 -10 L12 -10Z" fill="#4B1E8C"/>'
    bg += '<path d="M3 20 L345 426 L359 426 L17 20Z" fill="#F26B21"/>'
    lab = 'JetFrame own tail artwork: FedEx retro fin'
    return sideA(bg, '', lab), sideB(bg, '', lab, 257)

FDX_RETRO = {
    'name': 'FedEx Retro', 'base': 'FDX', 'confirmed': True,
    'paint': {'zones': [
        {'mode': 'upper', 'color': '#4B1E8C', 'pts': [[0, 0.30], [0.12, 0.40], [0.16, 0.62], [0.2, 0.62], [0.43, 0.62], [0.5, 0.53], [1, 0.50]]},
        {'mode': 'line', 'color': '#F26B21', 'pts': [[0, 0.30], [0.12, 0.40], [0.16, 0.62], [0.2, 0.62], [0.43, 0.62], [0.5, 0.53], [1, 0.50]], 'w': 0.016, 'off': 0.0, 'x': [0.14, 1.0]},
        {'mode': 'line', 'color': '#D8312C', 'pts': [[0, 0.30], [0.12, 0.40], [0.16, 0.62], [0.2, 0.62], [0.43, 0.62], [0.5, 0.53], [1, 0.50]], 'w': 0.012, 'off': 0.02, 'x': [0.14, 1.0]},
        {'mode': 'text', 'color': '#FFFFFF', 'text': 'FEDERAL', 'weight': 900, 'italic': True, 'keepWin': True, 'exact': True, 'cx': 0.79, 'tw': 0.176, 'capH': 0.245, 'base': 0.46},
        {'mode': 'text', 'color': '#E8412C', 'text': 'EXPRESS', 'weight': 900, 'italic': True, 'keepWin': True, 'exact': True, 'cx': 0.78, 'tw': 0.2, 'capH': 0.27, 'base': 0.75},
    ]},
    'tail': {'file': 'fedex-retro.svg', 'color': '#FFFFFF'},
}

def main():
    idx = json.loads((D / 'index.json').read_text()); liv = json.loads((D / 'liveries.json').read_text())
    a, b = easyFin(); (D / 'easyjet-own.svg').write_text(a); (D / 'easyjet-own-b.svg').write_text(b)
    for c in ('EZY', 'U2', 'EZS', 'DS', 'EJU', 'EC'):
        if c in idx['airlines']: idx['airlines'][c].update(file='easyjet-own.svg', color=OR)
    for c in ('EZY', 'U2'): idx['airlines'][c]['name'] = 'easyJet'
    for c in ('EZY', 'EZS', 'DS'):
        for z in liv['liveries'].get(c, {}).get('zones', []):
            if z.get('mode') == 'text': z['text'] = 'easyJet'
    for c in ('EZY', 'EZS', 'DS', 'EJU', 'EC'):
        if c in liv['liveries']: liv['liveries'][c]['status'] = 'draft-wave13'
    hand = json.loads((Path(__file__).parent / 'handTails.json').read_text())      # generated fin was worse than the hand-made one: keep the old file
    for c, e in hand.items():
        if c in idx['airlines']: idx['airlines'][c].update(e)
    for f in ('auto-edw.svg', 'auto-edw-b.svg'):                           # stray wordmark on the Edelweiss fin
        t = (D / f).read_text(); (D / f).write_text(re.sub(r'<text.*?</text>', '', t, flags=re.S))
    idx['airlines']['EDW']['file'] = 'auto-edw.svg'
    for z in liv['liveries']['EDW']['zones']:
        if z.get('mode') == 'text': z.update(text='edelweiss', color='#1F3F93', weight=900, exact=True, cx=0.58, tw=0.4, capH=0.27, base=0.37)
    a, b = fedexFin(); (D / 'fedex-retro.svg').write_text(a); (D / 'fedex-retro-b.svg').write_text(b)
    sp = liv['specials']; sp['designs']['FDX_RETRO'] = FDX_RETRO; sp['regs']['N884FD'] = 'FDX_RETRO'
    (D / 'index.json').write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
    (D / 'liveries.json').write_text(json.dumps(liv, ensure_ascii=False, separators=(',', ':')))
    print('wave 13 done')
if __name__ == '__main__': main()
